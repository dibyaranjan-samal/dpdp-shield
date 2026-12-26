import argparse
import csv
import re
from collections import Counter
from pathlib import Path

from masker import mask_text


def fully_hidden(message, secret, kind, masked):
    if kind == "NONE":
        return masked == message
    if not secret or secret not in message:
        return False
    # Each complete secret must become one label, with surrounding text intact.
    label = rf"\[{re.escape(kind)}_[1-9][0-9]*\]"
    expected = label.join(re.escape(part) for part in message.split(secret))
    return re.fullmatch(expected, masked) is not None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "csv_file", nargs="?", type=Path, default=Path(__file__).with_name("messages.csv"),
        help="CSV file to evaluate (default: messages.csv next to this script)",
    )
    args = parser.parse_args()

    totals, passed = Counter(), Counter()
    with args.csv_file.open(encoding="utf-8-sig", newline="") as file:
        for number, row in enumerate(csv.DictReader(file), start=2):
            message, secret, kind = row["message"], row["secret"], row["type"]
            masked = mask_text(message)
            totals[kind] += 1
            if fully_hidden(message, secret, kind, masked):
                passed[kind] += 1
            else:
                print(f"FAIL row {number} ({kind}) {message!r} -> {masked!r} (secret={secret!r})")

    for kind, total in totals.items():
        if kind == "NONE":
            print(f"NONE: {total - passed[kind]}/{total} false alarms")
        else:
            print(f"{kind}: {passed[kind]}/{total} fully hidden")


if __name__ == "__main__":
    main()
