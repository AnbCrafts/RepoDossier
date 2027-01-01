"""Zero-execution AST extraction (symbols, routes, imports) using tree-sitter."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path, PurePosixPath

from tree_sitter import Node, Parser
from tree_sitter_language_pack import get_language

from core.ingestion.file_filter import FilteredFile
from core.schemas.inventory import ImportEdge, SymbolInfo

_PY_ROUTE_DECORATOR = re.compile(r"@\w+\.(get|post|put|patch|delete|route)\s*\(")


@dataclass(frozen=True)
class ASTExtractionResult:
    """Extracted symbols and imports for one source file."""

    symbols: list[SymbolInfo]
    imports: list[ImportEdge]


@lru_cache(maxsize=8)
def _get_parser(ts_lang: str) -> Parser:
    """Cache compiled tree-sitter parsers (rebuilding per file is wasteful)."""
    return Parser(get_language(ts_lang))


def _ts_language_for(file: FilteredFile) -> str | None:
    if file.language == "python":
        return "python"
    if file.language == "javascript":
        return "javascript"
    if file.language == "typescript":
        return "tsx" if Path(file.path).suffix.lower() == ".tsx" else "typescript"
    return None


def _node_text(source_bytes: bytes, node: Node | None) -> str:
    if node is None:
        return ""
    return source_bytes[node.start_byte : node.end_byte].decode("utf-8", errors="replace")


def _first_line(text: str, limit: int = 120) -> str:
    line = text.splitlines()[0].strip() if text else ""
    return line[:limit]


def _resolve_internal_import(
    source_path: str,
    target: str,
    known_paths: set[str],
) -> tuple[str, bool]:
    """Try resolving a relative or Python dotted import to a real repo file path."""
    if not target:
        return target, False

    src_dir = PurePosixPath(source_path).parent

    # JS/TS relative imports: "./foo", "../services/auth"
    if target.startswith(("./", "../")):
        base = src_dir.joinpath(target)
        # Normalize any ".." segments safely.
        norm_parts: list[str] = []
        for part in base.parts:
            if part in ("", "."):
                continue
            if part == "..":
                if norm_parts:
                    norm_parts.pop()
            else:
                norm_parts.append(part)
        stem = "/".join(norm_parts)
        candidates = [
            stem,
            *(f"{stem}{ext}" for ext in (".ts", ".tsx", ".js", ".jsx", ".mjs")),
            *(f"{stem}/index{ext}" for ext in (".ts", ".tsx", ".js", ".jsx")),
        ]
        for cand in candidates:
            if cand in known_paths:
                return cand, True
        return target, False

    # Python dotted imports: "core.schemas.inventory" -> "core/schemas/inventory.py"
    dotted = target.lstrip(".").replace(".", "/")
    if dotted:
        for cand in (
            f"{dotted}.py",
            f"{dotted}/__init__.py",
            f"ai/{dotted}.py",
            f"src/{dotted}.py",
        ):
            if cand in known_paths:
                return cand, True
        # Relative Python import inside same package
        rel_stem = str(src_dir.joinpath(dotted)).replace("\\", "/")
        for cand in (f"{rel_stem}.py", f"{rel_stem}/__init__.py"):
            if cand in known_paths:
                return cand, True

    return target, False


def _extract_python(
    source_path: str,
    source_bytes: bytes,
    root: Node,
    known_paths: set[str],
) -> ASTExtractionResult:
    symbols: list[SymbolInfo] = []
    imports: list[ImportEdge] = []

    def _visit(node: Node, inside_class: bool = False) -> None:
        ntype = node.type

        if ntype == "decorated_definition":
            decorator_text = "\n".join(
                _node_text(source_bytes, c) for c in node.children if c.type == "decorator"
            )
            inner = node.child_by_field_name("definition")
            if inner and _PY_ROUTE_DECORATOR.search(decorator_text):
                name_node = inner.child_by_field_name("name")
                symbols.append(
                    SymbolInfo(
                        name=_node_text(source_bytes, name_node) or "route",
                        kind="route",
                        start_line=node.start_point.row + 1,
                        end_line=node.end_point.row + 1,
                        signature=_first_line(decorator_text),
                    )
                )
            if inner:
                _visit(inner, inside_class=inside_class)
            return

        if ntype == "function_definition":
            name_node = node.child_by_field_name("name")
            name = _node_text(source_bytes, name_node)
            if name:
                symbols.append(
                    SymbolInfo(
                        name=name,
                        kind="method" if inside_class else "function",
                        start_line=node.start_point.row + 1,
                        end_line=node.end_point.row + 1,
                        signature=_first_line(_node_text(source_bytes, node)),
                    )
                )
            return

        if ntype == "class_definition":
            name_node = node.child_by_field_name("name")
            name = _node_text(source_bytes, name_node)
            if name:
                symbols.append(
                    SymbolInfo(
                        name=name,
                        kind="class",
                        start_line=node.start_point.row + 1,
                        end_line=node.end_point.row + 1,
                        signature=_first_line(_node_text(source_bytes, node)),
                    )
                )
            body = node.child_by_field_name("body")
            if body:
                for child in body.children:
                    _visit(child, inside_class=True)
            return

        if ntype == "import_statement":
            for child in node.children:
                if child.type == "dotted_name":
                    raw_target = _node_text(source_bytes, child).strip()
                    resolved, is_internal = _resolve_internal_import(
                        source_path, raw_target, known_paths
                    )
                    imports.append(
                        ImportEdge(
                            source_path=source_path,
                            target=resolved,
                            is_internal=is_internal,
                            line=node.start_point.row + 1,
                        )
                    )
            return

        if ntype == "import_from_statement":
            module_node = node.child_by_field_name("module_name")
            raw_target = _node_text(source_bytes, module_node).strip()
            if raw_target:
                resolved, is_internal = _resolve_internal_import(
                    source_path, raw_target, known_paths
                )
                imports.append(
                    ImportEdge(
                        source_path=source_path,
                        target=resolved,
                        is_internal=is_internal,
                        line=node.start_point.row + 1,
                    )
                )
            return

        for child in node.children:
            _visit(child, inside_class=inside_class)

    _visit(root)
    return ASTExtractionResult(symbols=symbols, imports=imports)


def _extract_js_ts(
    source_path: str,
    source_bytes: bytes,
    root: Node,
    known_paths: set[str],
) -> ASTExtractionResult:
    symbols: list[SymbolInfo] = []
    imports: list[ImportEdge] = []

    def _add_import(raw_target: str, line: int) -> None:
        cleaned = raw_target.strip().strip("'\"")
        if not cleaned:
            return
        resolved, is_internal = _resolve_internal_import(source_path, cleaned, known_paths)
        imports.append(
            ImportEdge(
                source_path=source_path,
                target=resolved,
                is_internal=is_internal,
                line=line,
            )
        )

    def _visit(node: Node, inside_class: bool = False) -> None:
        ntype = node.type

        if ntype == "import_statement":
            source_node = node.child_by_field_name("source")
            _add_import(_node_text(source_bytes, source_node), node.start_point.row + 1)
            return

        if ntype == "call_expression":
            fn_node = node.child_by_field_name("function")
            if _node_text(source_bytes, fn_node) == "require":
                args = node.child_by_field_name("arguments")
                if args and args.named_children:
                    first = args.named_children[0]
                    if first.type == "string":
                        _add_import(_node_text(source_bytes, first), node.start_point.row + 1)

        if ntype in ("function_declaration", "generator_function_declaration"):
            name = _node_text(source_bytes, node.child_by_field_name("name"))
            if name:
                symbols.append(
                    SymbolInfo(
                        name=name,
                        kind="function",
                        start_line=node.start_point.row + 1,
                        end_line=node.end_point.row + 1,
                        signature=_first_line(_node_text(source_bytes, node)),
                    )
                )
            return

        if ntype == "method_definition" and inside_class:
            name = _node_text(source_bytes, node.child_by_field_name("name"))
            if name:
                symbols.append(
                    SymbolInfo(
                        name=name,
                        kind="method",
                        start_line=node.start_point.row + 1,
                        end_line=node.end_point.row + 1,
                        signature=_first_line(_node_text(source_bytes, node)),
                    )
                )
            return

        if ntype == "class_declaration":
            name = _node_text(source_bytes, node.child_by_field_name("name"))
            if name:
                symbols.append(
                    SymbolInfo(
                        name=name,
                        kind="class",
                        start_line=node.start_point.row + 1,
                        end_line=node.end_point.row + 1,
                        signature=_first_line(_node_text(source_bytes, node)),
                    )
                )
            body = node.child_by_field_name("body")
            if body:
                for child in body.children:
                    _visit(child, inside_class=True)
            return

        if ntype == "lexical_declaration":
            # Catch arrow functions like: export const handler = async () => { ... }
            for child in node.named_children:
                if child.type == "variable_declarator":
                    val = child.child_by_field_name("value")
                    if val and val.type == "arrow_function":
                        name = _node_text(source_bytes, child.child_by_field_name("name"))
                        if name:
                            symbols.append(
                                SymbolInfo(
                                    name=name,
                                    kind="function",
                                    start_line=child.start_point.row + 1,
                                    end_line=child.end_point.row + 1,
                                    signature=_first_line(_node_text(source_bytes, child)),
                                )
                            )

        for child in node.children:
            _visit(child, inside_class=inside_class)

    _visit(root)
    return ASTExtractionResult(symbols=symbols, imports=imports)


def extract_ast(file: FilteredFile, known_paths: set[str]) -> ASTExtractionResult:
    """Extract symbols & imports from one file safely (graceful fallback on other langs)."""
    ts_lang = _ts_language_for(file)
    if ts_lang is None:
        return ASTExtractionResult(symbols=[], imports=[])

    source_bytes = file.content.encode("utf-8", errors="replace")
    parser = _get_parser(ts_lang)
    tree = parser.parse(source_bytes)

    if ts_lang == "python":
        return _extract_python(file.path, source_bytes, tree.root_node, known_paths)
    return _extract_js_ts(file.path, source_bytes, tree.root_node, known_paths)