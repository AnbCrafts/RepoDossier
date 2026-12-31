"""Detect and redact accidental secrets before source snippets reach any LLM."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

REDACTED = "[REDACTED_SECRET]"

# Files that should NEVER be read or sent to an LLM (even if committed by mistake).
BLOCKED_FILENAMES = frozenset(
    {
        ".env",
        ".env.local",
        ".env.development",
        ".env.production",
        ".env.staging",
        ".env.test",
        "id_rsa",
        "id_ed25519",
        "credentials.json",
        "service-account.json",
    }
)
BLOCKED_EXTENSIONS = frozenset({".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"})


# High-confidence provider key / private key patterns.
_SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    # PEM private keys (multi-line)
    re.compile(
        r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----.*?-----END [A-Z0-9 ]*PRIVATE KEY-----",
        re.DOTALL,
    ),
    # AWS access key IDs
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    # GitHub tokens (classic & fine-grained)
    re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    # OpenAI / Anthropic / Groq / Google API keys
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\bgsk_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    # Slack tokens
    re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b"),
    # JWTs (3 dot-separated base64url parts)
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
)

# Assignment lines like `SECRET_KEY = "randomHighEntropyValue..."`
_ASSIGNMENT_PATTERN = re.compile(
    r"""(?i)\b([A-Za-z0-9_]*(?:api[_-]?key|secret|token|password|passwd|private[_-]?key)[A-Za-z0-9_]*)\b(\s*[:=]\s*)(["']?)([^\s"']{16,})\3"""
)

@dataclass(frozen=True)
class RedactionResult:
    """Cleaned text plus count of redacted secrets for RepoInventory metrics."""

    text: str
    redacted_count: int


def is_sensitive_filename(path: str) -> bool:
    """Return True if a file path should be skipped completely as a secret container."""
    normalized = path.replace("\\", "/").lower()
    name = normalized.rsplit("/", maxsplit=1)[-1]

    if name in BLOCKED_FILENAMES or name.startswith(".env."):
        return name != ".env.example"

    return any(name.endswith(ext) for ext in BLOCKED_EXTENSIONS)


def _shannon_entropy(value: str) -> float:
    """Measure randomness (bits/char) — real secrets usually score > 3.5."""
    if not value:
        return 0.0
    counts = Counter(value)
    length = len(value)
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


def redact_secrets(text: str) -> RedactionResult:
    """Replace known key formats and high-entropy assigned secrets with [REDACTED_SECRET]."""
    redacted_count = 0
    cleaned = text

    for pattern in _SECRET_PATTERNS:
        cleaned, hits = pattern.subn(REDACTED, cleaned)
        redacted_count += hits

    def _replace_assignment(match: re.Match[str]) -> str:
        nonlocal redacted_count
        key_name, sep, quote, value = match.groups()
        # Avoid falsely masking placeholders like "change-me-in-production" or already-redacted values.
        if value == REDACTED or value.startswith(("${", "process.env")):
            return match.group(0)
        if _shannon_entropy(value) >= 3.5:
            redacted_count += 1
            return f"{key_name}{sep}{quote}{REDACTED}{quote}"
        return match.group(0)

    cleaned = _ASSIGNMENT_PATTERN.sub(_replace_assignment, cleaned)
    return RedactionResult(text=cleaned, redacted_count=redacted_count)