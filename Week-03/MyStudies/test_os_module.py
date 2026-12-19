"""
Comprehensive walkthrough of the most commonly used Python `os` module
functions and `os.path` submodule utilities.

All operations run inside a temporary sandbox directory (`tempfile.TemporaryDirectory`)
so the script is safe to execute repeatedly without leaving artifacts behind.
"""

from __future__ import annotations

import os
import tempfile
from typing import Any


def section(title: str) -> None:
    """Print a visual divider for readability."""
    print(f"\n{'=' * 72}")
    print(title)
    print(f"{'=' * 72}")


def demo_platform_and_process_info() -> None:
    """Inspect OS metadata, PID, and CPU count."""
    section("1. Platform, Process, and Hardware Info")

    # Name of the OS-dependent module ('posix', 'nt', etc.)
    print("os.name:", os.name)

    # Current process ID (PID)
    print("os.getpid():", os.getpid())

    # Number of CPUs available to the current process (may be None on some platforms)
    print("os.cpu_count():", os.cpu_count())

    # Detailed uname-style info (available on Unix/POSIX; not on Windows)
    if hasattr(os, "uname"):
        uname = os.uname()
        print("os.uname():", uname.sysname, uname.release, uname.machine)
    else:
        print("os.uname(): not available on this platform")


def demo_working_directory_and_listing(sandbox: str) -> None:
    """Demonstrate getcwd, chdir, listdir, and scandir."""
    section("2. Working Directory and Listing")

    original_cwd = os.getcwd()
    print("Original CWD:", original_cwd)

    try:
        # Change current working directory into the sandbox
        os.chdir(sandbox)
        print("Changed CWD:", os.getcwd())

        # Create sample entries
        os.makedirs("sub_a", exist_ok=True)
        os.makedirs("sub_b/nested", exist_ok=True)
        for name in ("notes.txt", "data.csv", "script.py"):
            with open(os.path.join("sub_a", name), "w", encoding="utf-8") as fh:
                fh.write(f"Sample content for {name}\n")

        # os.listdir returns entry names (strings) without full paths
        print("os.listdir('.'):", sorted(os.listdir(".")))

        # os.scandir yields DirEntry objects with cached stat/type info (faster & cleaner)
        print("os.scandir('sub_a'):")
        with os.scandir("sub_a") as entries:
            for entry in sorted(entries, key=lambda e: e.name):
                kind = "DIR " if entry.is_dir() else "FILE"
                size = entry.stat().st_size
                print(f"  [{kind}] {entry.name} ({size} bytes)")
    finally:
        # Always restore the original working directory
        os.chdir(original_cwd)
        print("Restored CWD:", os.getcwd())


def demo_os_path_submodule(sandbox: str) -> None:
    """Demonstrate the most frequently used os.path functions."""
    section("3. os.path Submodule (Path Manipulation & Queries)")

    # Join path segments using the platform's separator
    sample_file = os.path.join(sandbox, "reports", "2026", "q4_summary.txt")
    os.makedirs(os.path.dirname(sample_file), exist_ok=True)
    with open(sample_file, "w", encoding="utf-8") as fh:
        fh.write("Quarterly summary\n" * 10)

    print("Joined path:      ", sample_file)
    print("abspath:          ", os.path.abspath("relative/./path/../file.txt"))
    print("normpath:         ", os.path.normpath("a//b/./c/../d.txt"))
    print("basename:         ", os.path.basename(sample_file))
    print("dirname:          ", os.path.dirname(sample_file))
    print("split:            ", os.path.split(sample_file))
    print("splitext:         ", os.path.splitext(sample_file))
    print("commonpath:       ", os.path.commonpath([sandbox, sample_file]))
    print("relpath:          ", os.path.relpath(sample_file, start=sandbox))

    # Existence and type checks
    print("exists (file):    ", os.path.exists(sample_file))
    print("isfile:           ", os.path.isfile(sample_file))
    print("isdir (parent):   ", os.path.isdir(os.path.dirname(sample_file)))
    print("isabs:            ", os.path.isabs(sample_file))
    print("getsize (bytes):  ", os.path.getsize(sample_file))
    print("getmtime (epoch): ", os.path.getmtime(sample_file))


def demo_directory_creation_rename_remove(sandbox: str) -> None:
    """Demonstrate mkdir, makedirs, rename, replace, remove, and rmdir."""
    section("4. Creating, Renaming, Inspecting, and Removing")

    # Single directory creation
    single_dir = os.path.join(sandbox, "single_dir")
    os.mkdir(single_dir)
    print("Created with mkdir:", os.path.isdir(single_dir))

    # Nested directory creation (exist_ok=True avoids FileExistsError)
    nested_dir = os.path.join(sandbox, "a", "b", "c")
    os.makedirs(nested_dir, exist_ok=True)
    print("Created with makedirs:", os.path.isdir(nested_dir))

    # File lifecycle: create -> stat -> rename -> replace -> remove
    src_file = os.path.join(sandbox, "draft.txt")
    dst_file = os.path.join(sandbox, "final.txt")
    with open(src_file, "w", encoding="utf-8") as fh:
        fh.write("draft version")

    st = os.stat(src_file)
    print(f"os.stat('draft.txt'): mode={oct(st.st_mode)}, size={st.st_size}")

    os.rename(src_file, dst_file)
    print("Renamed draft.txt -> final.txt; exists(final)?", os.path.exists(dst_file))

    replacement_file = os.path.join(sandbox, "replacement.txt")
    with open(replacement_file, "w", encoding="utf-8") as fh:
        fh.write("new version")
    # os.replace atomically overwrites dst_file on POSIX and Windows
    os.replace(replacement_file, dst_file)
    with open(dst_file, "r", encoding="utf-8") as fh:
        print("Content after os.replace:", fh.read())

    # Remove a file
    os.remove(dst_file)
    print("Removed final.txt; exists(final)?", os.path.exists(dst_file))

    # Remove an empty directory
    os.rmdir(single_dir)
    print("Removed empty single_dir; exists?", os.path.exists(single_dir))


def demo_walking_and_file_discovery(sandbox: str) -> None:
    """Demonstrate os.walk for recursive directory traversal."""
    section("5. Recursive Traversal with os.walk")

    tree_root = os.path.join(sandbox, "project")
    for rel_path, content in [
        ("README.md", "# Project"),
        ("src/app.py", "print('hi')"),
        ("src/utils/helpers.py", "def helper(): pass"),
        ("tests/test_app.py", "def test_ok(): pass"),
    ]:
        full = os.path.join(tree_root, rel_path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(content)

    py_files: list[str] = []
    for root, dirnames, filenames in os.walk(tree_root):
        # Sort in-place to make traversal deterministic
        dirnames.sort()
        filenames.sort()
        depth = os.path.relpath(root, tree_root)
        indent = "" if depth == "." else "  " * (depth.count(os.sep) + 1)
        print(f"{indent}[DIR] {os.path.basename(root)} (subdirs={dirnames}, files={filenames})")
        for fname in filenames:
            if fname.endswith(".py"):
                py_files.append(os.path.join(root, fname))

    print("Discovered Python files:", py_files)


def demo_environment_variables() -> None:
    """Demonstrate reading, setting, defaulting, and deleting env vars."""
    section("6. Environment Variables (os.environ, getenv, putenv/unsetenv)")

    key = "DEMO_OS_MODULE_VAR"
    default_val = os.getenv(key, "fallback_value")
    print(f"Before setting -> os.getenv('{key}'): {default_val}")

    # Setting via os.environ updates the process environment immediately
    os.environ[key] = "sandbox_mode"
    print(f"After setting  -> key in os.environ: {key in os.environ}, value: {os.environ[key]}")

    # Check a standard variable safely
    print("PATH present in os.environ:", "PATH" in os.environ)

    # Clean up the test variable so we don't leak state
    os.environ.pop(key, None)
    print(f"After cleanup  -> os.getenv('{key}'): {os.getenv(key)}")


def demo_permissions_and_descriptors(sandbox: str) -> None:
    """Demonstrate low-level file descriptors (open/read/write/close) and access checks."""
    section("7. File Descriptors & Access Checks")

    fd_path = os.path.join(sandbox, "raw_fd.txt")

    # Low-level POSIX-style descriptor open/write/close
    fd = os.open(fd_path, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o644)
    try:
        written = os.write(fd, b"Hello via low-level os.write!\n")
        print(f"Wrote {written} bytes using file descriptor {fd}")
    finally:
        os.close(fd)

    # Read back using descriptor
    fd_read = os.open(fd_path, os.O_RDONLY)
    try:
        data = os.read(fd_read, 1024)
        print("Read via os.read():", data.decode("utf-8").strip())
    finally:
        os.close(fd_read)

    # Check access permissions (read, write, execute)
    print("os.access(R_OK):", os.access(fd_path, os.R_OK))
    print("os.access(W_OK):", os.access(fd_path, os.W_OK))
    print("os.access(X_OK):", os.access(fd_path, os.X_OK))

    # Adjust permissions (e.g., read/write for owner)
    os.chmod(fd_path, 0o600)
    print("Updated permissions with os.chmod(0o600); mode:", oct(os.stat(fd_path).st_mode))


def demo_urandom_and_misc() -> None:
    """Demonstrate cryptographic random bytes and minor helpers."""
    section("8. Random Bytes & Miscellaneous Helpers")

    token = os.urandom(16)
    print("os.urandom(16) hex:", token.hex())
    print("os.pathsep:", repr(os.pathsep), "| os.sep:", repr(os.sep), "| os.linesep:", repr(os.linesep))


def main() -> None:
    """Run all `os` demonstrations inside a temporary directory."""
    with tempfile.TemporaryDirectory(prefix="os_demo_") as sandbox:
        print("Sandbox directory:", sandbox)
        demo_platform_and_process_info()
        demo_working_directory_and_listing(sandbox)
        demo_os_path_submodule(sandbox)
        demo_directory_creation_rename_remove(sandbox)
        demo_walking_and_file_discovery(sandbox)
        demo_environment_variables()
        demo_permissions_and_descriptors(sandbox)
        demo_urandom_and_misc()

    section("Done")
    print("Temporary sandbox has been automatically cleaned up.")


if __name__ == "__main__":
    main()