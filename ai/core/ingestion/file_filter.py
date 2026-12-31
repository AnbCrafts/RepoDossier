"""Filter cloned repos safely, redact secrets, detect languages, and add line numbers."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import pathspec

from core.ingestion.secret_redactor import is_sensitive_filename, redact_secrets

DEFAULT_MAX_FILE_KB = 200
DEFAULT_MAX_FILES = 250

IGNORED_DIRS = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        "node_modules",
        ".next",
        ".nuxt",
        "dist",
        "build",
        "out",
        "coverage",
        ".venv",
        "venv",
        "env",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        ".mypy_cache",
        "target",
        "vendor",
        ".idea",
        ".vscode",
    }
)

IGNORED_FILENAMES = frozenset(
    {
        "package-lock.json",
        "pnpm-lock.yaml",
        "yarn.lock",
        "poetry.lock",
        "uv.lock",
        "cargo.lock",
        "composer.lock",
        "gemfile.lock",
        "go.sum",
        ".ds_store",
        "thumbs.db",
    }
)

IGNORED_SUFFIXES = (
    ".min.js",
    ".min.css",
    ".map",
    ".pb.go",
    ".generated.ts",
    ".generated.js",
    ".pyc",
    ".pyo",
    ".so",
    ".dll",
    ".exe",
    ".bin",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".pdf",
    ".zip",
    ".tar",
    ".gz",
    ".mp4",
    ".mp3",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".db",
    ".sqlite",
    ".sqlite3",
)

EXTENSION_LANGUAGE_MAP: dict[str, str] = {
    ".py": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".kt": "kotlin",
    ".cs": "csharp",
    ".php": "php",
    ".rb": "ruby",
    ".sql": "sql",
    ".html": "html",
    ".css": "css",
    ".scss": "scss",
    ".json": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".xml": "xml",
    ".md": "markdown",
    ".sh": "shell",
    ".ps1": "powershell",
}


@dataclass(frozen=True)
class FilteredFile:
    """One safe, readable, secret-redacted source file ready for static analysis."""

    path: str  # forward-slash relative path
    language: str
    size_bytes: int
    line_count: int
    content: str
    redacted_secret_count: int


@dataclass(frozen=True)
class FilterResult:
    """Output of scanning a repository directory."""

    files: list[FilteredFile]
    total_scanned: int
    skipped_count: int
    skipped_reasons: dict[str, int]
    truncated_by_file_cap: bool


def detect_language(rel_path: str) -> str:
    """Map a relative file path to a normalized language name."""
    lower = rel_path.lower()
    name = lower.rsplit("/", maxsplit=1)[-1]
    if name == "dockerfile" or name.startswith("dockerfile."):
        return "dockerfile"
    if name == "makefile":
        return "makefile"
    ext = Path(name).suffix
    return EXTENSION_LANGUAGE_MAP.get(ext, "other")


def add_line_numbers(text: str) -> str:
    """Prefix every line with 1-based line numbers so LLMs can cite exact Lstart-Lend."""
    lines = text.splitlines()
    width = max(3, len(str(len(lines))))
    return "\n".join(f"{idx:0{width}d} | {line}" for idx, line in enumerate(lines, start=1))


def _load_gitignore_spec(repo_root: Path) -> pathspec.PathSpec | None:
    gitignore = repo_root / ".gitignore"
    if not gitignore.is_file():
        return None
    try:
        patterns = gitignore.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return None
    return pathspec.PathSpec.from_lines("gitignore", patterns)


def _is_binary_bytes(sample: bytes) -> bool:
    """Quick binary check: null bytes almost never appear in source code."""
    return b"\x00" in sample


def _bump(reasons: dict[str, int], reason: str) -> None:
    reasons[reason] = reasons.get(reason, 0) + 1


def filter_repo_files(
    repo_root: Path,
    *,
    max_files: int = DEFAULT_MAX_FILES,
    max_file_kb: int = DEFAULT_MAX_FILE_KB,
) -> FilterResult:
    """Walk repo_root safely, honoring .gitignore, skipping noise/binaries, redacting secrets."""
    spec = _load_gitignore_spec(repo_root)
    max_bytes = max_file_kb * 1024

    accepted: list[FilteredFile] = []
    skipped_reasons: dict[str, int] = {}
    total_scanned = 0
    skipped_count = 0
    truncated_by_file_cap = False

    for dirpath, dirnames, filenames in os.walk(repo_root, followlinks=False):
        # Prune ignored directories in-place so os.walk doesn't even descend into node_modules/.
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)

        for filename in sorted(filenames):
            total_scanned += 1
            full_path = Path(dirpath) / filename

            if full_path.is_symlink():
                skipped_count += 1
                _bump(skipped_reasons, "symlink")
                continue

            rel_path = full_path.relative_to(repo_root).as_posix()
            lower_name = filename.lower()

            if is_sensitive_filename(rel_path):
                skipped_count += 1
                _bump(skipped_reasons, "sensitive_file")
                continue

            if lower_name in IGNORED_FILENAMES or lower_name.endswith(IGNORED_SUFFIXES):
                skipped_count += 1
                _bump(skipped_reasons, "noise_or_asset")
                continue

            if spec and spec.match_file(rel_path):
                skipped_count += 1
                _bump(skipped_reasons, "gitignore")
                continue

            try:
                size_bytes = full_path.stat().st_size
            except OSError:
                skipped_count += 1
                _bump(skipped_reasons, "unreadable")
                continue

            if size_bytes > max_bytes:
                skipped_count += 1
                _bump(skipped_reasons, "too_large")
                continue

            if len(accepted) >= max_files:
                truncated_by_file_cap = True
                skipped_count += 1
                _bump(skipped_reasons, "max_files_cap")
                continue

            try:
                raw_bytes = full_path.read_bytes()
            except OSError:
                skipped_count += 1
                _bump(skipped_reasons, "unreadable")
                continue

            if _is_binary_bytes(raw_bytes[:4096]):
                skipped_count += 1
                _bump(skipped_reasons, "binary")
                continue

            raw_text = raw_bytes.decode("utf-8", errors="replace")
            redacted = redact_secrets(raw_text)
            line_count = len(redacted.text.splitlines())

            accepted.append(
                FilteredFile(
                    path=rel_path,
                    language=detect_language(rel_path),
                    size_bytes=size_bytes,
                    line_count=line_count,
                    content=redacted.text,
                    redacted_secret_count=redacted.redacted_count,
                )
            )

    return FilterResult(
        files=accepted,
        total_scanned=total_scanned,
        skipped_count=skipped_count,
        skipped_reasons=skipped_reasons,
        truncated_by_file_cap=truncated_by_file_cap,
    )