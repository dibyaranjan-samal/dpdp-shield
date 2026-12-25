"""Mask Indian mobile numbers and UPI IDs in free text."""

import re


_MOBILE = (
    r"(?<!\w)(?<!\d-)"          # Avoid starting inside an ID.
    r"(?:\+91[ \t-]*)?"         # Optional country code.
    r"[6-9](?:[ \t-]*[0-9]){9}"  # Ten local digits.
    r"(?!\w|-\d)"               # Avoid taking the start of a longer ID.
)


_EMAIL = r"[\w.+%-]+@[\w-]+(?:\.[\w-]+)+"
_UPI = r"(?<![\w.+@-])[a-zA-Z0-9][a-zA-Z0-9._-]*@[a-zA-Z][a-zA-Z0-9-]*(?![\w@-]|\.\w)"

# Match whole addresses before looking for phone numbers inside them.
_TOKEN = re.compile(rf"(?P<EMAIL>{_EMAIL})|(?P<UPI>{_UPI})|(?P<PHONE>{_MOBILE})")


def mask_text(text: str) -> str:
    """Number phone and UPI matches separately in each message."""
    counts = {"PHONE": 0, "UPI": 0}

    def replacement(match: re.Match) -> str:
        kind = match.lastgroup
        if kind == "EMAIL":
            return match.group()
        counts[kind] += 1
        return f"[{kind}_{counts[kind]}]"

    return _TOKEN.sub(replacement, text)


# Keep existing callers working.
mask_phones = mask_text
