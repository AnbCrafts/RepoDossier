"""Unit tests for core.ingestion.secret_redactor."""

from __future__ import annotations

import pytest

from core.ingestion.secret_redactor import (
    REDACTED,
    is_sensitive_filename,
    redact_secrets,
)


@pytest.mark.parametrize(
    "path,expected",
    [
        (".env", True),
        ("server/.env.local", True),
        ("config/.env.production", True),
        (".env.example", False),
        ("server/.env.example", False),
        ("keys/server.pem", True),
        ("certs/private.key", True),
        ("secrets/id_rsa", True),
        ("service-account.json", True),
        ("src/auth/jwt.ts", False),
        ("README.md", False),
    ],
)
def test_is_sensitive_filename(path: str, expected: bool) -> None:
    assert is_sensitive_filename(path) is expected


def test_redacts_known_provider_key_patterns() -> None:
    # Build synthetic tokens dynamically so GitHub secret scanning doesn't false-alarm.
    aws_key = "AKIA" + "1234567890ABCDEF"
    gh_token = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2"
    sk_key = "sk-" + "testKey1234567890abcdefgh"
    jwt_fake = "eyJhbGciOiJIUzI1NiJ9" + "." + "eyJzdWIiOiIxMjM0NTY3OCJ9" + "." + "abcDEF123456_-xyz"

    sample = "\n".join(
        [
            f"AWS={aws_key}",
            f"GH={gh_token}",
            f"OPENAI={sk_key}",
            f"AUTH=Bearer {jwt_fake}",
        ]
    )
    result = redact_secrets(sample)

    assert result.redacted_count == 4
    for secret in (aws_key, gh_token, sk_key, jwt_fake):
        assert secret not in result.text
    assert result.text.count(REDACTED) == 4


def test_redacts_pem_private_key_block() -> None:
    pem = "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA\n-----END RSA PRIVATE KEY-----"
    result = redact_secrets(f"cert = '''{pem}'''")
    assert result.redacted_count == 1
    assert "MIIEowIBAAKCAQEA" not in result.text
    assert REDACTED in result.text


def test_redacts_high_entropy_assignment_but_keeps_env_refs() -> None:
    random_secret = "9xK2pL7mQ4vR8tW1zN5b"
    code = f"""
const SECRET_KEY = "{random_secret}";
const API_KEY = process.env.MY_API_KEY_VALUE;
const TOKEN = "${{SOME_LONG_ENV_VARIABLE}}";
const PASSWORD = "aaaaaaaaaaaaaaaaaaaa";
"""
    result = redact_secrets(code)
    assert result.redacted_count == 1
    assert random_secret not in result.text
    assert "process.env.MY_API_KEY_VALUE" in result.text
    assert "${SOME_LONG_ENV_VARIABLE}" in result.text
    assert "aaaaaaaaaaaaaaaaaaaa" in result.text


def test_keeps_normal_code_untouched() -> None:
    code = "def add(a: int, b: int) -> int:\n    return a + b\n"
    result = redact_secrets(code)
    assert result.redacted_count == 0
    assert result.text == code
