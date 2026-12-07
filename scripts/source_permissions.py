"""Apply local source permissions to the primary checkout."""

import argparse
import os
from pathlib import Path
import stat
import subprocess


def git_path(root, option):
    value = subprocess.check_output(
        ["git", "rev-parse", option], cwd=root, text=True
    ).strip()
    return (root / value).resolve()


def set_mode(path, writable):
    if path.is_symlink():
        return
    mode = stat.S_IMODE(path.stat().st_mode)
    updated = mode | stat.S_IWUSR if writable else mode & ~0o222
    if updated != mode:
        path.chmod(updated)


def set_tree_mode(directory, writable):
    def fail(error):
        raise error

    for parent, folders, files in os.walk(directory, onerror=fail):
        folders[:] = [name for name in folders if name != ".git"]
        for name in folders + [name for name in files if name != ".git"]:
            set_mode(Path(parent) / name, writable)
        set_mode(Path(parent), writable)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("lock", "unlock"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]

    if git_path(root, "--absolute-git-dir") != git_path(root, "--git-common-dir"):
        parser.error("run this command from the primary checkout")
    if git_path(root, "--show-toplevel") != root:
        parser.error("run this command inside the research repository")

    directories = [root / name for name in ("ref", "dev")]
    for directory in directories:
        if directory.is_symlink() or not directory.is_dir():
            parser.error(f"{directory} must be a directory in the primary checkout")

    for directory in directories:
        set_tree_mode(directory, writable=args.action == "unlock")
        print(f"{args.action}: {directory}")


if __name__ == "__main__":
    main()
