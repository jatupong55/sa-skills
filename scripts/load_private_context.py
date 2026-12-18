#!/usr/bin/env python3
"""Print one configured private reference file for the active Claude Code skill.

The content is written only to stdout so Claude Code can use it as context.
Claude Code may include that output in the session transcript and send it to
the configured model provider. This helper does not make network requests or
write the source content to disk.
"""

import os
import sys
from pathlib import Path


PATH_ENV = "SA_CLAUDE_DOCS_PATH"
CONSENT_ENV = "SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT"
SUPPORTED_SUFFIXES = {".md", ".txt"}
MAX_BYTES = 1024 * 1024


class LoadError(Exception):
    """An expected configuration or input error safe to show to the user."""


def private_file() -> Path:
    if os.environ.get(CONSENT_ENV, "") != "1":
        raise LoadError(
            "not loaded. Set SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1 only after "
            "confirming that the configured model provider is approved for this content."
        )

    raw_path = os.environ.get(PATH_ENV, "").strip()
    if not raw_path:
        raise LoadError(
            "not loaded. Set SA_CLAUDE_DOCS_PATH to the private reference file on this machine."
        )

    configured = Path(raw_path).expanduser()
    if not configured.is_absolute():
        raise LoadError("not loaded. SA_CLAUDE_DOCS_PATH must be an absolute path.")

    try:
        if configured.is_symlink():
            raise LoadError("not loaded. The configured private reference cannot be a symbolic link.")
        resolved = configured.resolve(strict=True)
    except (OSError, RuntimeError):
        raise LoadError("not loaded. The configured private reference is unavailable or inaccessible.")

    if not resolved.is_file():
        if resolved.is_dir():
            raise LoadError("not loaded. Set SA_CLAUDE_DOCS_PATH to the ClaudeDocs file, not its containing directory.")
        raise LoadError("not loaded. The configured private reference must be a readable text file.")

    if resolved.suffix and resolved.suffix.casefold() not in SUPPORTED_SUFFIXES:
        raise LoadError("not loaded. The private reference must be Markdown, plain text, or extensionless text.")
    return resolved


def load_document() -> str:
    path = private_file()
    try:
        with path.open("rb") as source:
            raw = source.read(MAX_BYTES + 1)
    except OSError:
        raise LoadError("not loaded. The configured private reference file could not be read.")

    if len(raw) > MAX_BYTES:
        raise LoadError("not loaded. The private reference exceeds the 1 MiB limit.")

    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise LoadError("not loaded. The private reference must use UTF-8 text encoding.")


def main() -> int:
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="strict")
        document = load_document()
    except LoadError as error:
        print(f"Private context {error}", file=sys.stderr)
        return 2

    print("--- Private ClaudeDocs reference ---")
    print(document, end="" if document.endswith("\n") else "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
