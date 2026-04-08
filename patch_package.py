#!/usr/bin/env python3
"""
Patch the makarius.isabelle VSCode extension's package.json to register
the Isabelle language and grammar for syntax highlighting.

Usage:
    python3 patch_package.py [--ext-dir <path>]

Default ext-dir: ~/.vscode-server/extensions/makarius.isabelle-2.0.1
"""

import json
import shutil
import argparse
import os
from pathlib import Path

DEFAULT_EXT_DIR = Path.home() / ".vscode-server/extensions/makarius.isabelle-2.0.1"
GRAMMAR_SRC = Path(__file__).parent / "isabelle-grammar.json"


def find_ext_dir() -> Path:
    """Auto-detect the extension directory if multiple versions exist."""
    base = Path.home() / ".vscode-server/extensions"
    candidates = sorted(base.glob("makarius.isabelle-*"), reverse=True)
    if candidates:
        return candidates[0]
    return DEFAULT_EXT_DIR


def patch(ext_dir: Path):
    pkg_path = ext_dir / "package.json"

    if not pkg_path.exists():
        raise FileNotFoundError(f"package.json not found at {pkg_path}")

    # Backup
    backup = pkg_path.with_suffix(".json.bak")
    if not backup.exists():
        shutil.copy(pkg_path, backup)
        print(f"Backup saved: {backup}")
    else:
        print(f"Backup already exists, skipping: {backup}")

    # Read
    with open(pkg_path) as f:
        pkg = json.load(f)

    # Patch contributes
    contributes = pkg.setdefault("contributes", {})

    contributes["languages"] = [
        {
            "id": "isabelle",
            "aliases": ["Isabelle", "isabelle"],
            "extensions": [".thy"]
        }
    ]

    contributes["grammars"] = [
        {
            "language": "isabelle",
            "scopeName": "source.isabelle",
            "path": "./isabelle-grammar.json"
        }
    ]

    # Write
    with open(pkg_path, "w") as f:
        json.dump(pkg, f, indent=2)
    print(f"Patched: {pkg_path}")

    # Copy grammar file
    grammar_dst = ext_dir / "isabelle-grammar.json"
    shutil.copy(GRAMMAR_SRC, grammar_dst)
    print(f"Copied grammar: {grammar_dst}")

    print("\nDone! In VSCode, run:")
    print("  Ctrl+Shift+P -> Developer: Restart Extension Host")
    print("Then open any .thy file — the language should show as 'Isabelle'.")


def main():
    parser = argparse.ArgumentParser(description="Patch makarius.isabelle VSCode extension")
    parser.add_argument(
        "--ext-dir",
        type=Path,
        default=None,
        help="Path to the extension directory (auto-detected if omitted)"
    )
    args = parser.parse_args()

    ext_dir = args.ext_dir or find_ext_dir()
    print(f"Extension directory: {ext_dir}")

    if not ext_dir.exists():
        print(f"ERROR: Directory not found: {ext_dir}")
        print("Make sure the makarius.isabelle extension is installed in WSL.")
        raise SystemExit(1)

    patch(ext_dir)


if __name__ == "__main__":
    main()
