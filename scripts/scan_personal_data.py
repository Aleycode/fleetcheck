"""Fail when a tracked file looks like it holds a Turkish number plate.

Run in continuous integration, so that an export or an output that slipped
past .gitignore blocks the merge. The tests are skipped: their plates are
invented.
"""
from __future__ import annotations

import re
import subprocess
import sys

# Not preceded by a digit or dash and not followed by a colon, so that the
# "17T19:14" of an ISO timestamp is not read as a plate.
PLATE = re.compile(r"(?<![\d\-\w])(0[1-9]|[1-7][0-9]|8[01])\s?[A-ZÇĞİÖŞÜ]{1,3}\s?\d{2,4}(?![\d:\w])")
SKIP = ("tests/", "scripts/scan_personal_data.py")
BINARY = (".xlsx", ".png", ".jpg", ".zip", ".pdf")


def main() -> int:
    tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n")
    hits = []
    for name in filter(None, tracked):
        if name.startswith(SKIP):
            continue
        if name.endswith(BINARY):
            hits.append(f"{name}: binary data file is tracked")
            continue
        with open(name, encoding="utf-8", errors="ignore") as handle:
            for number, line in enumerate(handle, start=1):
                if PLATE.search(line):
                    hits.append(f"{name}:{number}: looks like a plate")
    print("\n".join(hits) or "no plate-like text in tracked files")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
