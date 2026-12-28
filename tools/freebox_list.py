#!/usr/bin/env python3
"""Affiche les baux DHCP statiques de la Freebox, en YAML.

Usage:
    python tools/freebox_list.py [simple|full]

- simple (par défaut) : sans les champs « host » et « options » ;
- full : tous les champs.

Les baux sont triés par adresse IP. Lecture seule. Le jeton vient de la variable
« freebox_app_token » de l'inventaire (chiffrée avec Ansible Vault).
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugins/modules"))

from freebox_dhcp_leases import LEASES, Freebox, FreeboxError  # noqa: E402


# Champs masqués en mode simple.
HIDDEN_FIELDS = ("host", "options", "id")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Affiche les baux DHCP statiques de la Freebox, en YAML."
    )
    parser.add_argument(
        "mode",
        nargs="?",
        choices=("simple", "full"),
        default="simple",
        help="simple : champs utiles (par défaut) ; full : tous les champs",
    )
    args = parser.parse_args()

    result = subprocess.run(
        ["ansible-inventory", "--list"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return result.returncode

    # Variable du groupe all : identique pour tous les hôtes.
    hostvars = json.loads(result.stdout)["_meta"]["hostvars"]
    token = next(iter(hostvars.values()), {}).get("freebox_app_token")
    if not token:
        print("Jeton absent, lancer « make freebox-authorize ».", file=sys.stderr)
        return 1

    play = yaml.safe_load((ROOT / "freebox.yml").read_text(encoding="utf-8"))[0]
    try:
        box = Freebox(
            "https://mafreebox.freebox.fr", str(ROOT / "files/freebox-ca.pem")
        )
        box.login(play["vars"]["freebox_app_id"], token)
        try:
            leases = box.call("GET", LEASES) or []
        finally:
            box.logout()
    except FreeboxError as error:
        print(f"Freebox : {error}", file=sys.stderr)
        return 1

    if args.mode == "simple":
        for lease in leases:
            for field in HIDDEN_FIELDS:
                lease.pop(field, None)

    leases.sort(key=lambda lease: (ipaddress.ip_address(lease["ip"]), lease["mac"]))
    print(yaml.safe_dump(leases, allow_unicode=True, sort_keys=False), end="")
    print(f"{len(leases)} baux", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
