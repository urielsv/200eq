"""Stable identifiers for headphone models."""

import re
import unicodedata

# Letters that Unicode normalization does not decompose into ASCII.
_TRANSLITERATE = str.maketrans(
    {"ø": "o", "Ø": "o", "æ": "ae", "Æ": "ae", "ß": "ss", "ł": "l", "Ł": "l"}
)


def model_slug(name: str) -> str:
    """Return a stable, URL-safe slug for a headphone model name."""
    normalized = unicodedata.normalize("NFKD", name.translate(_TRANSLITERATE))
    ascii_name = normalized.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")
