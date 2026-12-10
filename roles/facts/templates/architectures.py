#!/usr/bin/env python3
# {{ansible_managed }}

"""
Script used as an Ansible fact provider in order to have information on
installed DPKG architectures.
"""

import json
import sys
from subprocess import run
from typing import List


def run_command(*args) -> List[str]:
    """
    Lance une commande et récupère le résultat en tant que tableau de lignes
    (sans les fins de lignes ni les espaces de debut/fin de ligne).
    """
    return [
        x.strip()
        for x in run(
            args, capture_output=True, check=True, encoding="utf-8"
        ).stdout.splitlines()
    ]


def get_architectures() -> List[str]:
    """
    Récupère les architectures étrangères
    """
    return run_command("dpkg", "--print-foreign-architectures")


def get_packages(arch: str) -> List[str]:
    """
    Récupère les architectures étrangères
    """
    return run_command(
        "dpkg-query",
        "--show",
        "--showformat",
        "${package}:${architecture}\n",
        "*:" + arch,
    )


def main():
    result = dict(
        foreign_architectures=[],
        foreign_packages={},
    )
    try:
        result["foreign_architectures"] = get_architectures()
        for arch in result["foreign_architectures"]:
            result["foreign_packages"][arch] = []
            result["foreign_packages"][arch] = get_packages(arch)
    except Exception as e:
        print("Error getting architectures/packages: {}".format(e), file=sys.stderr)
        print("Returns only what was found.", file=sys.stderr)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
