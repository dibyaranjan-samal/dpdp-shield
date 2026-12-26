"""Mask bank accounts, Indian mobile numbers, UPI IDs, emails, PANs and Aadhaar numbers."""

import re


_MOBILE = (
    r"(?<!\w)(?<!\d-)"          # Avoid starting inside an ID.
    r"(?:\+?91[ \t-]*)?"        # Optional +91 or 91.
    r"[6-9](?:[ \t-]*[0-9]){9}"  # Ten local digits.
    r"(?!\w|-\d)"               # Avoid taking the start of a longer ID.
)


_EMAIL = r"[\w.+%-]+@[\w-]+(?:\.[\w-]+)+"
_UPI = r"(?<![\w.+@-])[a-zA-Z0-9][a-zA-Z0-9._-]*@[a-zA-Z][a-zA-Z0-9-]*(?![\w@-]|\.\w)"

_PAN = (
    r"(?:(?<![\w-])|(?<=(?i:\bPAN-)))"
    r"[A-Za-z]{5} *[0-9]{4} *[A-Za-z](?![\w-])"
)

# Skip checksum validation so a mistyped Aadhaar is still masked.
_AADHAAR = (
    r"(?<!\w)(?<!\d-)"
    r"[2-9][0-9]{3}(?:[0-9]{8}|[ -][0-9]{4}[ -][0-9]{4})"
    # Accept common Hinglish words without consuming them or allowing arbitrary ID suffixes.
    r"(?:(?!\w|-\d)|(?=(?i:hai|hain|ka|ki|ke|ko|se|pe|par|mein)\b))"
)

# Keep the label close to its number so it cannot carry over to another field.
_LABEL_END = (
    r"[ \t]*(?:(?:no|number|num|id)\b\.?[ \t]*)?"
    r"(?:(?:is|hai)\b[ \t]*)?[:=#-]?[ \t]*"
)
_ACCOUNT_WORD = r"\b(?:account|a/c|acc|khata)\b"
_ACCOUNT_LABEL = rf"(?i:{_ACCOUNT_WORD}{_LABEL_END})"
_ID_LABEL = rf"(?i:\b(?:order|tracking)\b{_LABEL_END})"
_DIGITS = r"[0-9]{9,18}(?![\w@]|-\d)"
# Allow a short connecting phrase, but don't search across unrelated words.
_ACCOUNT_AFTER = (
    rf"(?<![\w+-])(?={_DIGITS}[ \t]+"
    rf"(?i:(?:(?:ye|yeh|is|my|mera|meri|bank)[ \t]+){{0,3}}{_ACCOUNT_WORD}))"
)

# Explicit labels take priority over ambiguous phone and Aadhaar matches.
_TOKEN = re.compile(
    rf"(?P<EMAIL>{_EMAIL})|(?P<UPI>{_UPI})"
    rf"|(?P<IGNORE_ID>{_ID_LABEL}{_DIGITS})"
    rf"|(?:{_ACCOUNT_LABEL}|{_ACCOUNT_AFTER})(?P<ACCOUNT>{_DIGITS})"
    rf"|(?P<PHONE>{_MOBILE})"
    rf"|(?P<PAN>{_PAN})|(?P<AADHAAR>{_AADHAAR})"
)


def mask_text(text: str) -> str:
    """Number each type of match separately in each message."""
    counts = dict.fromkeys(_TOKEN.groupindex, 0)

    def replacement(match: re.Match) -> str:
        kind = match.lastgroup
        if kind == "IGNORE_ID":
            return match.group()
        # For accounts, only the digits belong to the named group.
        prefix = text[match.start():match.start(kind)]
        counts[kind] += 1
        return f"{prefix}[{kind}_{counts[kind]}]"

    return _TOKEN.sub(replacement, text)


# Keep existing callers working.
mask_phones = mask_text
