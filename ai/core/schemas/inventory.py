"""Canonical Pydantic models for Stage 3-4 deterministic repo inventory."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class SymbolInfo(BaseModel):
    """A function, class, method, or route extracted via AST (zero execution)."""

    name: str
    kind: Literal["function", "class", "method", "route", "export"]
    start_line: int = Field(ge=1)
    end_line: int = Field(ge=1)
    signature: str | None = None


class ImportEdge(BaseModel):
    """Directed import relationship between source files or external packages."""

    source_path: str
    target: str
    is_internal: bool = False
    line: int | None = Field(default=None, ge=1)


class Dependency(BaseModel):
    """A declared dependency verified from a manifest file (not guessed by an LLM)."""

    name: str
    ecosystem: Literal["npm", "python", "go", "rust", "java", "docker", "other"]
    version_spec: str | None = None
    manifest_path: str
    is_dev: bool = False


class FileEntry(BaseModel):
    """Metadata for a single filtered, secret-redacted source file."""

    path: str  # Normalized forward-slash relative path inside the repo
    language: str
    size_bytes: int = Field(ge=0)
    line_count: int = Field(ge=0)
    is_entry_point: bool = False
    is_truncated: bool = False
    redacted_secret_count: int = Field(default=0, ge=0)
    centrality_score: float = Field(default=0.0, ge=0.0)
    symbols: list[SymbolInfo] = Field(default_factory=list)


class MarkdownSection(BaseModel):
    """One parsed section from a user-uploaded project .md document."""

    heading: str
    level: int = Field(ge=0, le=6)
    content: str
    start_line: int = Field(ge=1)
    end_line: int = Field(ge=1)


class RepoInventory(BaseModel):
    """Ground-truth ledger produced before ANY LLM runs (used by Stage 8 Verifier)."""

    schema_version: Literal["1.0"] = "1.0"
    source_type: Literal["github", "zip", "markdown"]
    source_fidelity: Literal["repo", "markdown_only"]
    repo_url: str | None = None
    commit_sha: str | None = None
    branch: str | None = None

    total_files_scanned: int = Field(default=0, ge=0)
    skipped_files_count: int = Field(default=0, ge=0)
    skipped_reasons: dict[str, int] = Field(default_factory=dict)
    languages: dict[str, int] = Field(default_factory=dict)  # language -> file count
    warnings: list[str] = Field(default_factory=list)

    files: list[FileEntry] = Field(default_factory=list)
    dependencies: list[Dependency] = Field(default_factory=list)
    imports: list[ImportEdge] = Field(default_factory=list)
    reading_order_hint: list[str] = Field(default_factory=list)
    entry_points: list[str] = Field(default_factory=list)
    sections: list[MarkdownSection] = Field(default_factory=list)

    def has_path(self, relative_path: str) -> bool:
        normalized = relative_path.replace("\\", "/").lstrip("./")
        return any(f.path == normalized for f in self.files)

    def get_file(self, relative_path: str) -> FileEntry | None:
        normalized = relative_path.replace("\\", "/").lstrip("./")
        return next((f for f in self.files if f.path == normalized), None)
