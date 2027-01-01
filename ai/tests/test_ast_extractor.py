"""Unit tests for core.static_analysis.ast_extractor (tree-sitter)."""

from __future__ import annotations

from core.ingestion.file_filter import FilteredFile
from core.static_analysis.ast_extractor import extract_ast


def _file(path: str, content: str, language: str) -> FilteredFile:
    return FilteredFile(
        path=path,
        language=language,
        size_bytes=len(content.encode("utf-8")),
        line_count=len(content.splitlines()),
        content=content,
        redacted_secret_count=0,
    )


def test_extract_python_symbols_routes_and_imports() -> None:
    code = """import os
from core.schemas.inventory import RepoInventory

@app.get("/health")
def health_check():
    return {"ok": True}

class AuthService:
    def login(self, user: str) -> bool:
        return True
"""
    known = {"ai/core/schemas/inventory.py", "ai/app/main.py"}
    result = extract_ast(_file("ai/app/main.py", code, "python"), known)

    sym_map = {(s.name, s.kind) for s in result.symbols}
    assert ("health_check", "route") in sym_map
    assert ("health_check", "function") in sym_map
    assert ("AuthService", "class") in sym_map
    assert ("login", "method") in sym_map

    imp_map = {(i.target, i.is_internal) for i in result.imports}
    assert ("os", False) in imp_map
    assert ("ai/core/schemas/inventory.py", True) in imp_map


def test_extract_typescript_symbols_and_relative_imports() -> None:
    code = """import { AuthService } from "../services/auth";
import express from "express";

export function startServer() {
  return express();
}

export const handler = async (req: Request) => {
  return req;
};

export class UserController {
  getProfile() {
    return {};
  }
}
"""
    known = {"src/services/auth.ts", "src/controllers/user.ts"}
    result = extract_ast(_file("src/controllers/user.ts", code, "typescript"), known)

    sym_map = {(s.name, s.kind) for s in result.symbols}
    assert ("startServer", "function") in sym_map
    assert ("handler", "function") in sym_map
    assert ("UserController", "class") in sym_map
    assert ("getProfile", "method") in sym_map

    imp_map = {(i.target, i.is_internal) for i in result.imports}
    assert ("src/services/auth.ts", True) in imp_map
    assert ("express", False) in imp_map


def test_extract_tsx_and_syntax_error_resilience() -> None:
    broken_tsx = """export function BrokenCard() {
  return (<div><span>unclosed
}
"""
    result = extract_ast(_file("src/Card.tsx", broken_tsx, "typescript"), {"src/Card.tsx"})
    assert any(s.name == "BrokenCard" for s in result.symbols)


def test_unsupported_language_returns_empty() -> None:
    result = extract_ast(_file("schema.sql", "SELECT * FROM users;", "sql"), set())
    assert result.symbols == []
    assert result.imports == []
