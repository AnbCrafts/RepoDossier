"""Safe, static-only Git repository fetcher (anti-SSRF, anti-injection, cleanup)."""

from __future__ import annotations

import base64
import ipaddress
import os
import shutil
import socket
import stat
import subprocess
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_ALLOWED_HOSTS = frozenset({"github.com", "gitlab.com", "bitbucket.org"})
DEFAULT_TIMEOUT_SEC = 60
DEFAULT_MAX_SIZE_MB = 100


class RepoFetchError(Exception):
    """Typed failure raised when a repository cannot be safely validated or cloned."""
    def __init__(self,code:str,message:str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message

def _scrub_secret(text: str, secret: str | None) -> str:
    """Ensure private clone tokens never leak into error messages."""
    if not secret:
        return text
    return text.replace(secret, "[REDACTED]")  

def _remove_readonly(func, path: str, exc: BaseException) -> None:
    """Windows fix: .git/objects files are read-only and block shutil.rmtree."""
    os.chmod(path, stat.S_IWRITE)
    func(path)          

def _dir_size_bytes(root: Path) -> int:
    """Calculate total size of cloned files safely (ignores symlinks)."""
    total = 0
    for dirpath, _dirnames, filenames in os.walk(root, followlinks=False):
        for name in filenames:
            fp = Path(dirpath) / name
            if not fp.is_symlink():
                try:
                    total += fp.stat().st_size
                except OSError:
                    continue
    return total 

def validate_repo_url(
    url: str,
    *,
    allowed_hosts: frozenset[str] = DEFAULT_ALLOWED_HOSTS,
    check_dns: bool = True,
) -> str:
    """Validate a repo URL against command injection and SSRF attacks."""
    cleaned = url.strip()
    if not cleaned:
        raise RepoFetchError("INVALID_URL", "Repository URL cannot be empty.")
    if cleaned.startswith("-"):
        raise RepoFetchError("INVALID_URL", "Repository URL cannot start with '-'.")

    parsed = urlparse(cleaned)
    if parsed.scheme != "https":
        raise RepoFetchError("INVALID_URL", "Only https:// repository URLs are allowed.")
    if parsed.username or parsed.password:
        raise RepoFetchError("INVALID_URL", "Embedded credentials in URL are not allowed.")

    host = (parsed.hostname or "").lower()
    if not host or host not in allowed_hosts:
        raise RepoFetchError(
            "HOST_NOT_ALLOWED",
            f"Host '{host or 'unknown'}' is not in the allowed Git hosts list.",
        )

    # Require at least /owner/repo in the path.
    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) < 2:
        raise RepoFetchError("INVALID_URL", "URL must point to a repository (e.g. /owner/repo).")

    # Anti-SSRF: block loopback, private RFC-1918, link-local, and metadata IPs.
    if check_dns:
        try:
            addr_infos = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        except socket.gaierror as exc:
            raise RepoFetchError("DNS_FAILED", f"Could not resolve host '{host}'.") from exc

        for info in addr_infos:
            ip = ipaddress.ip_address(info[4][0])
            if not ip.is_global:
                raise RepoFetchError("SSRF_BLOCKED", f"Host '{host}' resolved to a non-public IP.")

    return cleaned        

def clone_repo_safely(
    url: str,
    dest_dir: Path,
    *,
    timeout_sec: int = DEFAULT_TIMEOUT_SEC,
    max_size_mb: int = DEFAULT_MAX_SIZE_MB,
    branch: str | None = None,
    clone_token: str | None = None,
    allowed_hosts: frozenset[str] = DEFAULT_ALLOWED_HOSTS,
) -> str:
    """Shallow-clone a repo safely (no hooks, no submodules) and return commit SHA."""
    safe_url = validate_repo_url(url, allowed_hosts=allowed_hosts)
    if branch and branch.startswith("-"):
        raise RepoFetchError("INVALID_BRANCH", "Branch name cannot start with '-'.")

    cmd = [
        "git",
        "-c",
        "core.hooksPath=/dev/null",
        "-c",
        "protocol.file.allow=never",
    ]

    # Pass private token via HTTP header instead of embedding it inside the URL.
    if clone_token:
        encoded = base64.b64encode(f"x-access-token:{clone_token}".encode()).decode("ascii")
        cmd.extend(["-c", f"http.extraheader=AUTHORIZATION: basic {encoded}"])

    cmd.extend(
        [
            "clone",
            "--depth",
            "1",
            "--single-branch",
            "--no-recurse-submodules",
        ]
    )
    if branch:
        cmd.extend(["--branch", branch])
    cmd.extend(["--", safe_url, str(dest_dir)])

    # Prevent git from hanging waiting for username/password on private/deleted repos.
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}

    try:
        proc = subprocess.run(
            cmd,
            shell=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RepoFetchError("CLONE_TIMEOUT", f"Cloning exceeded {timeout_sec}s limit.") from exc
    except FileNotFoundError as exc:
        raise RepoFetchError("GIT_MISSING", "Git binary is not installed on this machine.") from exc

    if proc.returncode != 0:
        err = _scrub_secret(proc.stderr.strip(), clone_token)
        raise RepoFetchError(
            "CLONE_FAILED",
            f"Could not clone repository (check URL, branch, or access). {err[:300]}".strip(),
        )

    size_bytes = _dir_size_bytes(dest_dir)
    max_bytes = max_size_mb * 1024 * 1024
    if size_bytes > max_bytes:
        raise RepoFetchError(
            "REPO_TOO_LARGE",
            f"Repository size ({size_bytes / (1024 * 1024):.1f} MB) exceeds {max_size_mb} MB limit.",
        )

    sha_proc = subprocess.run(
        ["git", "-C", str(dest_dir), "rev-parse", "HEAD"],
        shell=False,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    if sha_proc.returncode != 0 or not sha_proc.stdout.strip():
        raise RepoFetchError("SHA_FAILED", "Cloned repo, but could not resolve HEAD commit SHA.")

    return sha_proc.stdout.strip()

@contextmanager
def temporary_clone(
    url: str,
    *,
    temp_root: Path | None = None,
    timeout_sec: int = DEFAULT_TIMEOUT_SEC,
    max_size_mb: int = DEFAULT_MAX_SIZE_MB,
    branch: str | None = None,
    clone_token: str | None = None,
) -> Iterator[tuple[Path, str]]:
    """Context manager yielding (cloned_path, commit_sha) and always deleting temp files."""
    if temp_root is not None:
        temp_root.mkdir(parents=True, exist_ok=True)
    work_dir = Path(tempfile.mkdtemp(prefix="repodossier_", dir=temp_root))
    repo_dir = work_dir / "repo"

    try:
        commit_sha = clone_repo_safely(
            url,
            repo_dir,
            timeout_sec=timeout_sec,
            max_size_mb=max_size_mb,
            branch=branch,
            clone_token=clone_token,
        )
        yield repo_dir, commit_sha
    finally:
        if work_dir.exists():
            shutil.rmtree(work_dir, onexc=_remove_readonly)    