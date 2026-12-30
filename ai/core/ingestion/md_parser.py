"""AST-safe Markdown splitter for project .md inputs (uses mistune AST).

Avoids naive regex splitting on '#', so Python/shell comments inside fenced
code blocks never get mistaken for document headings.
"""

from __future__ import annotations

import mistune

from core.schemas.inventory import MarkdownSection

_md_ast = mistune.create_markdown(renderer="ast")


def _flatten_inline_text(children: list[dict]) -> str:
    parts: list[str] = []
    for node in children:
        node_type = node.get("type")
        if node_type == "text" or node_type == "codespan":
            parts.append(node.get("raw", ""))
        elif "children" in node and isinstance(node["children"], list):
            parts.append(_flatten_inline_text(node["children"]))
    return "".join(parts).strip()


def _extract_heading_positions(markdown_text: str) -> list[tuple[int, int, str]]:
    """Return [(line_number_1based, level, heading_text), ...] ignoring code fences."""
    lines = markdown_text.splitlines()
    tokens = _md_ast(markdown_text)

    # First collect true headings in order from the mistune AST.
    ast_headings: list[tuple[int, str]] = []
    for token in tokens:
        if token.get("type") == "heading":
            level = int(token.get("attrs", {}).get("level", 1))
            title = _flatten_inline_text(token.get("children", []))
            ast_headings.append((level, title))

    if not ast_headings:
        return []

    # Map each AST heading to its real source line while skipping fenced blocks.
    positions: list[tuple[int, int, str]] = []
    heading_idx = 0
    in_fence = False
    fence_marker = ""

    for line_no, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        if not in_fence and stripped.startswith(("```", "~~~")):
            in_fence = True
            fence_marker = stripped[:3]
            continue
        if in_fence:
            if stripped.startswith(fence_marker):
                in_fence = False
            continue

        if heading_idx >= len(ast_headings):
            break

        expected_level, expected_title = ast_headings[heading_idx]
        prefix = "#" * expected_level + " "
        if stripped.startswith(prefix):
            positions.append((line_no, expected_level, expected_title))
            heading_idx += 1

    return positions


def parse_markdown_sections(markdown_text: str) -> list[MarkdownSection]:
    """Split a project Markdown file into ordered sections with accurate line bounds."""
    normalized = markdown_text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.splitlines()
    if not lines:
        return []

    positions = _extract_heading_positions(normalized)
    if not positions:
        return [
            MarkdownSection(
                heading="Overview",
                level=0,
                content=normalized.strip(),
                start_line=1,
                end_line=len(lines),
            )
        ]

    sections: list[MarkdownSection] = []

    # Preserve any intro text before the first heading.
    first_line = positions[0][0]
    if first_line > 1:
        intro = "\n".join(lines[: first_line - 1]).strip()
        if intro:
            sections.append(
                MarkdownSection(
                    heading="Introduction",
                    level=0,
                    content=intro,
                    start_line=1,
                    end_line=first_line - 1,
                )
            )

    for i, (start_line, level, heading) in enumerate(positions):
        end_line = positions[i + 1][0] - 1 if i + 1 < len(positions) else len(lines)
        body = "\n".join(lines[start_line:end_line]).strip()
        sections.append(
            MarkdownSection(
                heading=heading,
                level=level,
                content=body,
                start_line=start_line,
                end_line=end_line,
            )
        )

    return sections
