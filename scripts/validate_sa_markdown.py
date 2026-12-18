#!/usr/bin/env python3
"""Check required Markdown headings for a supported SA document type."""

import argparse
import re
import sys
from pathlib import Path


REQUIRED_HEADINGS = {
    "requirements": [
        "Purpose",
        "Scope",
        "Stakeholders",
        "Functional Requirements",
        "Non-functional Requirements",
        "Acceptance Criteria",
        "Assumptions and Constraints",
        "Open Questions",
    ],
    "api-spec": [
        "Overview",
        "Authentication",
        "Endpoints",
        "Request",
        "Response",
        "Errors",
        "Examples",
        "Open Questions",
    ],
    "adr": [
        "Context",
        "Decision",
        "Options Considered",
        "Consequences",
    ],
    "test-plan": [
        "Purpose",
        "Scope",
        "Test Strategy",
        "Test Environment",
        "Test Cases",
        "Entry and Exit Criteria",
        "Risks",
        "Open Questions",
    ],
}

HEADING_PATTERN = re.compile(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$")
CODE_FENCE_PATTERN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
NUMBER_PREFIX_PATTERN = re.compile(r"^\d+(?:\.\d+)*[.)]?\s+")
SEPARATOR_PATTERN = re.compile(r"[^\w]+", re.UNICODE)


def normalize_heading(value: str) -> str:
    value = NUMBER_PREFIX_PATTERN.sub("", value.strip())
    value = SEPARATOR_PATTERN.sub(" ", value.casefold())
    return " ".join(value.split())


def read_headings(path: Path) -> set[str]:
    try:
        text = path.read_bytes().decode("utf-8-sig")
    except OSError as error:
        raise ValueError("The Markdown file could not be read.") from error
    except UnicodeDecodeError as error:
        raise ValueError("The Markdown file must use UTF-8 encoding.") from error

    headings = set()
    fence_character = None
    fence_length = 0
    for line in text.splitlines():
        if fence_character:
            closing = re.match(r"^ {0,3}([`~]+)\s*$", line)
            if (
                closing
                and set(closing.group(1)) == {fence_character}
                and len(closing.group(1)) >= fence_length
            ):
                fence_character = None
                fence_length = 0
            continue

        opening = CODE_FENCE_PATTERN.match(line)
        if opening:
            marker = opening.group(1)
            info = opening.group(2)
            if not (marker[0] == "`" and "`" in info):
                fence_character = marker[0]
                fence_length = len(marker)
                continue

        match = HEADING_PATTERN.match(line)
        if match:
            headings.add(normalize_heading(match.group(1)))
    return headings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document_type", choices=sorted(REQUIRED_HEADINGS))
    parser.add_argument("file", type=Path, help="Markdown file to inspect")
    args = parser.parse_args()

    try:
        headings = read_headings(args.file)
    except ValueError as error:
        print(f"Cannot validate document: {error}", file=sys.stderr)
        return 2

    required = REQUIRED_HEADINGS[args.document_type]
    missing = [heading for heading in required if normalize_heading(heading) not in headings]
    if missing:
        print("Missing required headings:")
        for heading in missing:
            print(f"- {heading}")
        return 1

    print(f"OK: all required headings are present for {args.document_type}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
