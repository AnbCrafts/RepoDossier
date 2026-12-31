"""Unit tests for core.ingestion.file_filter."""

from __future__ import annotations

from pathlib import Path

from core.ingestion.file_filter import (
    add_line_numbers,
    detect_language,
    filter_repo_files,
)


def test_detect_language_special_files_and_extensions() -> None:
    assert detect_language("Dockerfile") == "dockerfile"
    assert detect_language("apps/api/Dockerfile.prod") == "dockerfile"
    assert detect_language("Makefile") == "makefile"
    assert detect_language("src/main.py") == "python"
    assert detect_language("src/App.tsx") == "typescript"
    assert detect_language("notes.xyz") == "other"


def test_add_line_numbers_formats_1_based() -> None:
    numbered = add_line_numbers("line one\nline two\nline three")
    assert numbered == "001 | line one\n002 | line two\n003 | line three"


def test_filter_repo_files_skips_noise_secrets_gitignore_binaries_and_redacts(
    tmp_path: Path,
) -> None:
    # Allowed source files
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")
    aws_key = "AKIA" + "ABCDEF1234567890"
    (tmp_path / "src" / "config.py").write_text(f"KEY = '{aws_key}'\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("REDIS_URL=\n", encoding="utf-8")

    # Ignored dir
    (tmp_path / "node_modules" / "pkg").mkdir(parents=True)
    (tmp_path / "node_modules" / "pkg" / "index.js").write_text("module.exports = {}", encoding="utf-8")

    # Sensitive file
    (tmp_path / ".env").write_text("SECRET=123", encoding="utf-8")

    # Lockfile / asset
    (tmp_path / "package-lock.json").write_text("{}", encoding="utf-8")

    # Binary disguised as .txt
    (tmp_path / "blob.txt").write_bytes(b"hello\x00world")

    # Oversized file
    (tmp_path / "huge.py").write_text("x = 1\n" * 500, encoding="utf-8")

    # .gitignore rule
    (tmp_path / ".gitignore").write_text("ignored.log\n", encoding="utf-8")
    (tmp_path / "ignored.log").write_text("debug line", encoding="utf-8")

    result = filter_repo_files(tmp_path, max_files=10, max_file_kb=1)
    paths = [f.path for f in result.files]

    assert "src/app.py" in paths
    assert "src/config.py" in paths
    assert ".env.example" in paths
    assert "node_modules/pkg/index.js" not in paths
    assert ".env" not in paths
    assert "package-lock.json" not in paths
    assert "blob.txt" not in paths
    assert "huge.py" not in paths
    assert "ignored.log" not in paths

    config_file = next(f for f in result.files if f.path == "src/config.py")
    assert aws_key not in config_file.content
    assert config_file.redacted_secret_count == 1
    assert result.skipped_reasons["sensitive_file"] == 1
    assert result.skipped_reasons["noise_or_asset"] == 1
    assert result.skipped_reasons["binary"] == 1
    assert result.skipped_reasons["too_large"] == 1
    assert result.skipped_reasons["gitignore"] == 1


def test_filter_repo_files_respects_max_files_cap(tmp_path: Path) -> None:
    for i in range(5):
        (tmp_path / f"f{i}.py").write_text(f"x = {i}\n", encoding="utf-8")

    result = filter_repo_files(tmp_path, max_files=2)
    assert len(result.files) == 2
    assert result.truncated_by_file_cap is True
    assert result.skipped_reasons["max_files_cap"] == 3
