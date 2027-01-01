"""Unit tests for core.static_analysis.manifest_parser."""

from __future__ import annotations

from core.ingestion.file_filter import FilteredFile
from core.static_analysis.manifest_parser import parse_manifests


def _file(path: str, content: str, language: str = "other") -> FilteredFile:
    return FilteredFile(
        path=path,
        language=language,
        size_bytes=len(content.encode("utf-8")),
        line_count=len(content.splitlines()),
        content=content,
        redacted_secret_count=0,
    )


def test_parse_package_json_runtime_and_dev_deps() -> None:
    pkg = """{
      "name": "demo",
      "dependencies": { "next": "16.0.0", "zod": "^3.23.0" },
      "devDependencies": { "vitest": "^5.0.0" }
    }"""
    deps = parse_manifests([_file("client/package.json", pkg, "json")])
    by_name = {d.name: d for d in deps}

    assert by_name["next"].ecosystem == "npm"
    assert by_name["next"].is_dev is False
    assert by_name["vitest"].is_dev is True
    assert by_name["zod"].manifest_path == "client/package.json"


def test_parse_requirements_txt_ignores_comments_and_flags() -> None:
    reqs = """
# core deps
--index-url https://pypi.org/simple
fastapi>=0.110.0
uvicorn[standard]==0.30.0 # server
pytest
"""
    deps = parse_manifests([_file("requirements-dev.txt", reqs)])
    names = [d.name for d in deps]
    assert names == ["fastapi", "uvicorn", "pytest"]
    assert all(d.is_dev for d in deps)
    assert deps[1].version_spec == "==0.30.0"


def test_parse_pyproject_toml_pep621_and_poetry() -> None:
    toml = """
[project]
dependencies = ["pydantic>=2.0", "redis>=5.0; python_version >= '3.11'"]

[tool.poetry.dependencies]
python = "^3.12"
httpx = "^0.27.0"
"""
    deps = parse_manifests([_file("pyproject.toml", toml, "toml")])
    names = [d.name for d in deps]
    assert "pydantic" in names
    assert "redis" in names
    assert "httpx" in names
    assert "python" not in names


def test_parse_go_mod_and_dockerfile() -> None:
    gomod = """
module example.com/app

require (
    github.com/gin-gonic/gin v1.9.1
    github.com/lib/pq v1.10.9 // indirect
)
require github.com/redis/go-redis/v9 v9.5.1
"""
    dockerfile = """
FROM python:3.12-slim AS builder
FROM scratch
FROM --platform=linux/amd64 node:22-alpine
"""
    deps = parse_manifests(
        [
            _file("go.mod", gomod),
            _file("Dockerfile", dockerfile, "dockerfile"),
        ]
    )
    go_deps = [d for d in deps if d.ecosystem == "go"]
    docker_deps = [d for d in deps if d.ecosystem == "docker"]

    assert [d.name for d in go_deps] == [
        "github.com/gin-gonic/gin",
        "github.com/lib/pq",
        "github.com/redis/go-redis/v9",
    ]
    assert [(d.name, d.version_spec) for d in docker_deps] == [
        ("python", "3.12-slim"),
        ("node", "22-alpine"),
    ]


def test_malformed_manifests_do_not_crash() -> None:
    deps = parse_manifests(
        [
            _file("package.json", "{ broken json"),
            _file("pyproject.toml", "[broken toml"),
        ]
    )
    assert deps == []
