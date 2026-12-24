#!/usr/bin/env python3
"""Affiche les nœuds de l'inventaire Ansible, par groupe.

Usage:
    python tools/show_nodes.py

Colonnes : nom, adresse IP, activation (« enabled ») et commentaire. Les données
viennent de la variable « ips » (chiffrée avec Ansible Vault) et du préfixe
« ip_prefix » du rôle networking. Un nœud absent de « ips » est affiché avec des
tirets. Aucune connexion aux nœuds.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
_PREFIX_PATH = ROOT / "roles/networking/vars/main.yml"


_HEADER = ("Nœud", "Adresse IP", "Activé", "Commentaire")


def _row(host: str, ips: dict, prefix: str) -> tuple[str, str, str, str]:
    """Cherche le nœud dans « ips » et retourne ses colonnes."""
    for last_byte, device in ips.items():
        if host in device["names"]:
            enabled = "oui" if device.get("enabled") else "non"
            return host, f"{prefix}.{last_byte}", enabled, device.get("comment") or ""
    return host, "-", "-", "-"


def main() -> int:
    result = subprocess.run(
        ["ansible-inventory", "--list"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return result.returncode

    inventory = json.loads(result.stdout)
    hostvars = inventory.pop("_meta")["hostvars"]
    prefix = yaml.safe_load(_PREFIX_PATH.read_text(encoding="utf-8"))["ip_prefix"]

    groups = {
        group: [_row(host, hostvars[host].get("ips", {}), prefix) for host in hosts]
        for group, content in inventory.items()
        if (hosts := content.get("hosts"))
    }
    rows = [_HEADER, *(row for group in groups.values() for row in group)]
    widths = [max(map(len, column)) for column in zip(*rows, strict=True)]

    def show(row: tuple[str, ...]) -> None:
        cells = (f"{cell:<{width}}" for cell, width in zip(row, widths, strict=True))
        print(f"  {'  '.join(cells)}".rstrip())

    show(_HEADER)
    for group, group_rows in groups.items():
        print(f"{group}:")
        for row in group_rows:
            show(row)
    return 0


if __name__ == "__main__":
    sys.exit(main())
