#!/usr/bin/env python3
"""Incrémente la version sémantique de PBAnsible.

Usage:
    python scripts/bump_version.py {major|minor|patch}

Met à jour la version dans :
    - pyproject.toml  (version = "...")
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_TOML_PATH = ROOT / "pyproject.toml"


def _read_version() -> tuple[int, int, int]:
    text = _TOML_PATH.read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"(\d+)\.(\d+)\.(\d+)"', text, re.MULTILINE)
    if not m:
        raise ValueError(f"Impossible de trouver 'version' dans {_TOML_PATH}")
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def _bump(major: int, minor: int, patch: int, part: str) -> tuple[int, int, int]:
    if part == "major":
        return major + 1, 0, 0
    if part == "minor":
        return major, minor + 1, 0
    if part == "patch":
        return major, minor, patch + 1
    raise ValueError(f"Composant inconnu {part!r} ; attendu major, minor ou patch.")


def _replace_version(path: Path, new_ver: str) -> None:
    text = path.read_text(encoding="utf-8")
    new_text, count = re.subn(
        r'(?P<prefix>^version\s*=\s*)"[^"]+"',
        rf'\g<prefix>"{new_ver}"',
        text,
        flags=re.MULTILINE,
    )
    if count == 0:
        raise ValueError(f"Patron de version introuvable dans {path}")
    path.write_text(new_text, encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in ("major", "minor", "patch"):
        print(f"Usage : {sys.argv[0]} {{major|minor|patch}}", file=sys.stderr)
        sys.exit(1)

    part = sys.argv[1]
    current = _read_version()
    new = _bump(*current, part)
    old_ver = ".".join(str(x) for x in current)
    new_ver = ".".join(str(x) for x in new)

    _replace_version(_TOML_PATH, new_ver)
    print(f"Version incrémentée ({part}) : {old_ver} → {new_ver}")


if __name__ == "__main__":
    main()
