#!/usr/bin/env python3
"""Fail when added lines contain an ID whose SHA-256 is listed in the hashes file.

Usage: secret_hash_check.py --repo PATH --hashes FILE -- <git log range arguments>
Only 32-character hexadecimal IDs and UUIDs are checked.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys

TOKEN = re.compile(r"(?<![0-9A-Fa-f-])([0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}|[0-9A-Fa-f]{32})(?![0-9A-Fa-f-])")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--hashes", required=True)
    parser.add_argument("range", nargs="*")
    args = parser.parse_args()
    with open(args.hashes, encoding="utf-8") as handle:
        hashes = {line.strip() for line in handle if line.strip() and not line.startswith("#")}
    log = subprocess.run(
        ["git", "-C", args.repo, "log", "-p", "-U0", "--no-color", "--no-ext-diff",
         "--format=commit %H", *(args.range or ["--all"])],
        check=True, capture_output=True, text=True, errors="replace",
    ).stdout
    commit = path = "?"
    found = 0
    for line in log.splitlines():
        if line.startswith("commit "):
            commit = line[7:19]
        elif line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else line[4:]
        elif line.startswith("+"):
            for token in TOKEN.findall(line):
                if hashlib.sha256(token.lower().encode()).hexdigest() in hashes:
                    found += 1
                    print(f"::error file={path}::private ID found in {path} (commit {commit})")
    if found:
        print(f"{found} private ID(s) found. Remove them and use a placeholder.")
        return 1
    print("No private IDs found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
