#!/usr/bin/env python3
"""Print one configured private reference file for the active Claude Code skill.

The content is written only to stdout so Claude Code can use it as context.
Claude Code may include that output in the session transcript and send it to
the configured model provider. This helper does not make network requests or
write the source content to disk.
"""

import os
import stat
import sys
from pathlib import Path


PATH_ENV = "SA_CLAUDE_DOCS_PATH"
CONSENT_ENV = "SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT"
SUPPORTED_SUFFIXES = {".md", ".txt"}
MAX_BYTES = 1024 * 1024
WINDOWS_REPARSE_POINT = 0x0400
WINDOWS_DRIVE_REMOTE = 4


class LoadError(Exception):
    """An expected configuration or input error safe to show to the user."""


def _is_link_or_reparse(info: os.stat_result) -> bool:
    attributes = getattr(info, "st_file_attributes", 0)
    return stat.S_ISLNK(info.st_mode) or bool(attributes & WINDOWS_REPARSE_POINT)


def _check_windows_drive(path: Path) -> None:
    if os.name != "nt":
        return

    drive = path.drive
    if not drive:
        raise LoadError("not loaded. Use an absolute path on a local Windows drive.")

    try:
        import ctypes

        get_drive_type = ctypes.windll.kernel32.GetDriveTypeW
        get_drive_type.argtypes = [ctypes.c_wchar_p]
        get_drive_type.restype = ctypes.c_uint
        drive_type = get_drive_type(drive + "\\")
    except (AttributeError, OSError, TypeError, ValueError):
        raise LoadError("not loaded. The local storage type could not be confirmed.")

    if drive_type == WINDOWS_DRIVE_REMOTE:
        raise LoadError("not loaded. Network-backed Windows drives are not supported.")
    if drive_type in (0, 1):
        raise LoadError("not loaded. The configured Windows drive could not be confirmed as local.")


def _check_path(path: Path) -> os.stat_result:
    if not path.is_absolute():
        raise LoadError("not loaded. SA_CLAUDE_DOCS_PATH must be an absolute path.")
    if ".." in path.parts:
        raise LoadError("not loaded. Remove parent-directory segments from SA_CLAUDE_DOCS_PATH.")

    _check_windows_drive(path)

    current = Path(path.anchor)
    components = [current]
    for part in path.parts[1:]:
        if part in ("", "."):
            continue
        current = current / part
        components.append(current)

    final_info = None
    try:
        for index, component in enumerate(components):
            info = component.lstat()
            if _is_link_or_reparse(info):
                raise LoadError("not loaded. Symbolic links and reparse points are not supported in the configured path.")
            is_final = index == len(components) - 1
            if not is_final and not stat.S_ISDIR(info.st_mode):
                raise LoadError("not loaded. The configured path contains a non-directory parent component.")
            final_info = info
    except LoadError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise LoadError("not loaded. The configured private reference is unavailable or inaccessible.")

    if final_info is None or not stat.S_ISREG(final_info.st_mode):
        raise LoadError("not loaded. Set SA_CLAUDE_DOCS_PATH to one regular text file, not a directory.")
    if path.suffix and path.suffix.casefold() not in SUPPORTED_SUFFIXES:
        raise LoadError("not loaded. The private reference must be Markdown, plain text, or extensionless text.")
    return final_info


def private_file() -> tuple[Path, os.stat_result]:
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
    normalized_path = raw_path.replace("/", "\\")
    if normalized_path.startswith("\\\\") or normalized_path.startswith("\\??\\"):
        raise LoadError("not loaded. UNC and extended network paths are not supported.")

    try:
        path = Path(raw_path).expanduser()
        initial_info = _check_path(path)
    except LoadError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise LoadError("not loaded. The configured private reference path is invalid or inaccessible.")
    return path, initial_info


def _same_file_state(left: os.stat_result, right: os.stat_result) -> bool:
    left_mtime = getattr(left, "st_mtime_ns", int(left.st_mtime * 1_000_000_000))
    right_mtime = getattr(right, "st_mtime_ns", int(right.st_mtime * 1_000_000_000))
    left_ctime = getattr(left, "st_ctime_ns", int(left.st_ctime * 1_000_000_000))
    right_ctime = getattr(right, "st_ctime_ns", int(right.st_ctime * 1_000_000_000))
    return (
        left.st_dev == right.st_dev
        and left.st_ino != 0
        and left.st_ino == right.st_ino
        and left.st_size == right.st_size
        and left_mtime == right_mtime
        and left_ctime == right_ctime
    )


def _open_private_descriptor(path: Path) -> int:
    if os.name != "nt":
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
        try:
            return os.open(str(path), flags)
        except (OSError, ValueError):
            raise LoadError("not loaded. The configured private reference file could not be opened safely.")

    handle_value = None
    close_handle = None
    try:
        import ctypes
        import msvcrt

        create_file = ctypes.windll.kernel32.CreateFileW
        close_handle = ctypes.windll.kernel32.CloseHandle
        create_file.argtypes = [
            ctypes.c_wchar_p,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_void_p,
        ]
        create_file.restype = ctypes.c_void_p
        handle = create_file(
            str(path),
            0x80000000,  # GENERIC_READ
            0x00000001,  # FILE_SHARE_READ; deny concurrent writes/deletes
            None,
            3,  # OPEN_EXISTING
            0x00000080 | 0x00200000,  # FILE_ATTRIBUTE_NORMAL | FILE_FLAG_OPEN_REPARSE_POINT
            None,
        )
        handle_value = handle
        if handle_value in (None, ctypes.c_void_p(-1).value):
            raise OSError("CreateFileW failed")

        try:
            descriptor = msvcrt.open_osfhandle(handle_value, os.O_RDONLY | os.O_BINARY)
        except Exception:
            ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(handle_value))
            handle_value = None
            raise
        handle_value = None  # The file descriptor now owns the Windows handle.
        return descriptor
    except LoadError:
        raise
    except Exception:
        if handle_value is not None and close_handle is not None:
            try:
                close_handle(ctypes.c_void_p(handle_value))
            except Exception:
                pass
        raise LoadError("not loaded. The configured private reference file could not be opened safely.")


def load_document() -> str:
    path, initial_info = private_file()
    try:
        descriptor = _open_private_descriptor(path)
    except LoadError:
        raise

    try:
        opened_info = os.fstat(descriptor)
        if not stat.S_ISREG(opened_info.st_mode) or _is_link_or_reparse(opened_info):
            raise LoadError("not loaded. The opened private reference is not a regular file.")
        if not _same_file_state(initial_info, opened_info):
            raise LoadError("not loaded. The configured private reference changed while it was being opened.")

        current_info = _check_path(path)
        if not _same_file_state(opened_info, current_info):
            raise LoadError("not loaded. The configured private reference changed while it was being opened.")

        with os.fdopen(descriptor, "rb") as source:
            descriptor = -1
            raw = source.read(MAX_BYTES + 1)
            final_info = os.fstat(source.fileno())
            if not _same_file_state(opened_info, final_info):
                raise LoadError("not loaded. The private reference changed while it was being read.")
    except LoadError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise LoadError("not loaded. The configured private reference could not be read safely.")
    finally:
        if descriptor >= 0:
            os.close(descriptor)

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
    except Exception:
        print("Private context not loaded. An unexpected file access error occurred; no path or content was logged.", file=sys.stderr)
        return 2

    print("--- Private ClaudeDocs reference ---")
    print(document, end="" if document.endswith("\n") else "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
