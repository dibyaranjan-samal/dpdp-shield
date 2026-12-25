"""Mask Indian mobile numbers in free text."""

import re


_MOBILE = re.compile(
    r"(?<!\w)(?<!\d-)"          # Avoid starting inside an ID.
    r"(?:\+91[ \t-]*)?"         # Optional country code.
    r"[6-9](?:[ \t-]*[0-9]){9}"  # Ten local digits.
    r"(?!\w|-\d)"               # Avoid taking the start of a longer ID.
)


def mask_phones(text: str) -> str:
    """Number each mobile number occurrence from left to right."""
    count = 0

    def replacement(match: re.Match) -> str:
        nonlocal count
        count += 1
        return f"[PHONE_{count}]"

    return _MOBILE.sub(replacement, text)
