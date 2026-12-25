"""Mask Indian mobile numbers, UPI IDs, emails, PANs and Aadhaar numbers."""

import re


_MOBILE = (
    r"(?<!\w)(?<!\d-)"          # Avoid starting inside an ID.
    r"(?:\+?91[ \t-]*)?"        # Optional +91 or 91.
    r"[6-9](?:[ \t-]*[0-9]){9}"  # Ten local digits.
    r"(?!\w|-\d)"               # Avoid taking the start of a longer ID.
)


_EMAIL = r"[\w.+%-]+@[\w-]+(?:\.[\w-]+)+"
_UPI = r"(?<![\w.+@-])[a-zA-Z0-9][a-zA-Z0-9._-]*@[a-zA-Z][a-zA-Z0-9-]*(?![\w@-]|\.\w)"

_PAN = r"(?<![\w-])[A-Za-z]{5}[0-9]{4}[A-Za-z](?![\w-])"

# Skip checksum validation so a mistyped Aadhaar is still masked.
_AADHAAR = (
    r"(?<!\w)(?<!\d-)"
    r"[2-9][0-9]{3}(?:[0-9]{8}|[ -][0-9]{4}[ -][0-9]{4})"
    r"(?!\w|-\d)"
)

# Match addresses first. A 91-prefixed mobile takes priority over Aadhaar.
_TOKEN = re.compile(
    rf"(?P<EMAIL>{_EMAIL})|(?P<UPI>{_UPI})|(?P<PHONE>{_MOBILE})"
    rf"|(?P<PAN>{_PAN})|(?P<AADHAAR>{_AADHAAR})"
)


def mask_text(text: str) -> str:
    """Number each type of match separately in each message."""
    counts = dict.fromkeys(_TOKEN.groupindex, 0)

    def replacement(match: re.Match) -> str:
        kind = match.lastgroup
        counts[kind] += 1
        return f"[{kind}_{counts[kind]}]"

    return _TOKEN.sub(replacement, text)


# Keep existing callers working.
mask_phones = mask_text
