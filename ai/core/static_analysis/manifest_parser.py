"""Deterministic manifest parser extracting ground-truth dependencies (zero LLM calls)."""

from __future__ import annotations

import json
import re
import tomllib

from core.ingestion.file_filter import FilteredFile
from core.schemas.inventory import Dependency

_REQ_LINE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]+\])?\s*([<>=!~]+.*)?$")
_GO_REQUIRE = re.compile(r"^\s*([^\s]+)\s+(v[0-9][^\s]*)\s*(?://.*)?$")
_DOCKER_FROM = re.compile(r"(?i)^\s*FROM\s+(?:--platform=\S+\s+)?([^\s]+)")


def _parse_package_json(path: str, content: str) -> list[Dependency]:
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        return []
    if not isinstance(data, dict):
        return []

    deps: list[Dependency] = []
    for section, is_dev in (("dependencies", False), ("devDependencies", True)):
        block = data.get(section)
        if not isinstance(block, dict):
            continue
        for name, version in block.items():
            deps.append(
                Dependency(
                    name=str(name),
                    ecosystem="npm",
                    version_spec=str(version) if version else None,
                    manifest_path=path,
                    is_dev=is_dev,
                )
            )
    return deps


def _parse_requirements_txt(path: str, content: str) -> list[Dependency]:
    deps: list[Dependency] = []
    for raw_line in content.splitlines():
        line = raw_line.split("#", maxsplit=1)[0].strip()
        if not line or line.startswith("-"):
            continue
        match = _REQ_LINE.match(line)
        if not match:
            continue
        name, version = match.groups()
        deps.append(
            Dependency(
                name=name,
                ecosystem="python",
                version_spec=version.strip() if version else None,
                manifest_path=path,
                is_dev="dev" in path.lower(),
            )
        )
    return deps


def _parse_pyproject_toml(path: str, content: str) -> list[Dependency]:
    try:
        data = tomllib.loads(content)
    except tomllib.TOMLDecodeError:
        return []

    deps: list[Dependency] = []

    # PEP 621: [project.dependencies]
    project_deps = data.get("project", {}).get("dependencies", [])
    if isinstance(project_deps, list):
        for item in project_deps:
            if isinstance(item, str):
                match = _REQ_LINE.match(item.split(";", maxsplit=1)[0].strip())
                if match:
                    name, version = match.groups()
                    deps.append(
                        Dependency(
                            name=name,
                            ecosystem="python",
                            version_spec=version.strip() if version else None,
                            manifest_path=path,
                            is_dev=False,
                        )
                    )

    # Poetry: [tool.poetry.dependencies]
    poetry_deps = data.get("tool", {}).get("poetry", {}).get("dependencies", {})
    if isinstance(poetry_deps, dict):
        for name, spec in poetry_deps.items():
            if name.lower() == "python":
                continue
            version = spec if isinstance(spec, str) else None
            deps.append(
                Dependency(
                    name=name,
                    ecosystem="python",
                    version_spec=version,
                    manifest_path=path,
                    is_dev=False,
                )
            )
    return deps


def _parse_go_mod(path: str, content: str) -> list[Dependency]:
    deps: list[Dependency] = []
    in_block = False
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if line.startswith("require ("):
            in_block = True
            continue
        if in_block and line == ")":
            in_block = False
            continue
        target = line.removeprefix("require ").strip() if line.startswith("require ") else (line if in_block else "")
        if not target:
            continue
        match = _GO_REQUIRE.match(target)
        if match:
            name, version = match.groups()
            deps.append(
                Dependency(
                    name=name,
                    ecosystem="go",
                    version_spec=version,
                    manifest_path=path,
                    is_dev=False,
                )
            )
    return deps


def _parse_dockerfile(path: str, content: str) -> list[Dependency]:
    deps: list[Dependency] = []
    for raw_line in content.splitlines():
        match = _DOCKER_FROM.match(raw_line)
        if not match:
            continue
        image = match.group(1)
        if image.lower() == "scratch":
            continue
        name, _, tag = image.partition(":")
        deps.append(
            Dependency(
                name=name,
                ecosystem="docker",
                version_spec=tag or None,
                manifest_path=path,
                is_dev=False,
            )
        )
    return deps


def parse_manifests(files: list[FilteredFile]) -> list[Dependency]:
    """Parse all supported manifest files in a filtered repo snapshot."""
    dependencies: list[Dependency] = []
    for f in files:
        name = f.path.rsplit("/", maxsplit=1)[-1].lower()
        if name == "package.json":
            dependencies.extend(_parse_package_json(f.path, f.content))
        elif name == "pyproject.toml":
            dependencies.extend(_parse_pyproject_toml(f.path, f.content))
        elif name.startswith("requirements") and name.endswith(".txt"):
            dependencies.extend(_parse_requirements_txt(f.path, f.content))
        elif name == "go.mod":
            dependencies.extend(_parse_go_mod(f.path, f.content))
        elif name == "dockerfile" or name.startswith("dockerfile."):
            dependencies.extend(_parse_dockerfile(f.path, f.content))
    return dependencies