"""Security and reliability unit tests for core.ingestion.repo_fetcher."""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from core.ingestion.repo_fetcher import (
    RepoFetchError,
    _scrub_secret,
    clone_repo_safely,
    temporary_clone,
    validate_repo_url,
)


def test_validate_accepts_clean_github_url() -> None:
    url = "https://github.com/AnbCrafts/RepoDossier.git"
    assert validate_repo_url(url, check_dns=False) == url


@pytest.mark.parametrize(
    "bad_url,expected_code",
    [
        ("", "INVALID_URL"),
        ("   ", "INVALID_URL"),
        ("--upload-pack=evil", "INVALID_URL"),
        ("file:///etc/passwd", "INVALID_URL"),
        ("http://github.com/owner/repo", "INVALID_URL"),
        ("ssh://git@github.com/owner/repo.git", "INVALID_URL"),
        ("https://user:pass@github.com/owner/repo", "INVALID_URL"),
        ("https://evil.example.com/owner/repo", "HOST_NOT_ALLOWED"),
        ("https://127.0.0.1/owner/repo", "HOST_NOT_ALLOWED"),
        ("https://github.com/only-owner", "INVALID_URL"),
    ],
)
def test_validate_rejects_unsafe_urls(bad_url: str, expected_code: str) -> None:
    with pytest.raises(RepoFetchError) as exc:
        validate_repo_url(bad_url, check_dns=False)
    assert exc.value.code == expected_code


def test_validate_blocks_ssrf_private_dns_resolution() -> None:
    fake_addr = [(2, 1, 6, "", ("169.254.169.254", 443))]
    with (
        patch("core.ingestion.repo_fetcher.socket.getaddrinfo", return_value=fake_addr),
        pytest.raises(RepoFetchError) as exc,
    ):
        validate_repo_url("https://github.com/owner/repo", check_dns=True)
    assert exc.value.code == "SSRF_BLOCKED"


def test_validate_blocks_loopback_dns_resolution() -> None:
    fake_addr = [(2, 1, 6, "", ("127.0.0.1", 443))]
    with (
        patch("core.ingestion.repo_fetcher.socket.getaddrinfo", return_value=fake_addr),
        pytest.raises(RepoFetchError) as exc,
    ):
        validate_repo_url("https://github.com/owner/repo", check_dns=True)
    assert exc.value.code == "SSRF_BLOCKED"


def test_clone_rejects_flag_branch_name() -> None:
    with (
        patch(
            "core.ingestion.repo_fetcher.socket.getaddrinfo",
            return_value=[(2, 1, 6, "", ("140.82.121.4", 443))],
        ),
        pytest.raises(RepoFetchError) as exc,
    ):
        clone_repo_safely(
            "https://github.com/owner/repo",
            Path("unused"),
            branch="--upload-pack=whoami",
        )
    assert exc.value.code == "INVALID_BRANCH"


def test_clone_scrubs_token_from_error_message() -> None:
    secret = "ghp_superSecretToken123"
    failed_proc = subprocess.CompletedProcess(
        args=["git"],
        returncode=128,
        stdout="",
        stderr=f"fatal: auth failed for token {secret}",
    )
    with (
        patch(
            "core.ingestion.repo_fetcher.socket.getaddrinfo",
            return_value=[(2, 1, 6, "", ("140.82.121.4", 443))],
        ),
        patch("core.ingestion.repo_fetcher.subprocess.run", return_value=failed_proc),
        pytest.raises(RepoFetchError) as exc,
    ):
        clone_repo_safely(
            "https://github.com/owner/repo",
            Path("unused"),
            clone_token=secret,
        )
    assert exc.value.code == "CLONE_FAILED"
    assert secret not in exc.value.message
    assert "[REDACTED]" in exc.value.message


def test_clone_handles_timeout() -> None:
    with (
        patch(
            "core.ingestion.repo_fetcher.socket.getaddrinfo",
            return_value=[(2, 1, 6, "", ("140.82.121.4", 443))],
        ),
        patch(
            "core.ingestion.repo_fetcher.subprocess.run",
            side_effect=subprocess.TimeoutExpired(cmd=["git"], timeout=1),
        ),
        pytest.raises(RepoFetchError) as exc,
    ):
        clone_repo_safely("https://github.com/owner/repo", Path("unused"), timeout_sec=1)
    assert exc.value.code == "CLONE_TIMEOUT"


def test_scrub_secret_helper() -> None:
    assert _scrub_secret("hello secret world", "secret") == "hello [REDACTED] world"
    assert _scrub_secret("hello", None) == "hello"


def test_temporary_clone_always_cleans_up_on_exception(tmp_path: Path) -> None:
    def fake_clone(url: str, dest_dir: Path, **kwargs) -> str:
        dest_dir.mkdir(parents=True, exist_ok=True)
        (dest_dir / "README.md").write_text("# hi", encoding="utf-8")
        return "abc123def456"

    captured_dir: Path | None = None
    with (
        patch("core.ingestion.repo_fetcher.clone_repo_safely", side_effect=fake_clone),
        pytest.raises(RuntimeError, match="boom"),
        temporary_clone("https://github.com/owner/repo", temp_root=tmp_path) as (repo_dir, sha),
    ):
        captured_dir = repo_dir
        assert sha == "abc123def456"
        assert repo_dir.exists()
        raise RuntimeError("boom")

    assert captured_dir is not None
    assert not captured_dir.parent.exists()
