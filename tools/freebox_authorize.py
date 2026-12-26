#!/usr/bin/env python3
"""Autorise PBAnsible sur la Freebox et affiche le jeton obtenu.

Usage:
    python tools/freebox_authorize.py

À lancer une seule fois, depuis le réseau local. La demande doit être acceptée sur
l'écran de la Freebox. Le jeton est à ranger dans les données chiffrées
(make vault-edit), jamais en clair dans le dépôt.
"""

from __future__ import annotations

import json
import socket
import ssl
import sys
import time
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
_URL = "https://mafreebox.freebox.fr"
_PLAYBOOK = ROOT / "freebox.yml"


def main() -> int:
    context = ssl.create_default_context(cafile=str(ROOT / "files/freebox-ca.pem"))

    def call(path: str, data: dict | None = None) -> dict:
        request = urllib.request.Request(
            _URL + path,
            data=None if data is None else json.dumps(data).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, context=context, timeout=20) as answer:
            return json.load(answer)

    play = yaml.safe_load(_PLAYBOOK.read_text(encoding="utf-8"))[0]
    info = call("/api_version")
    major = info["api_version"].split(".")[0]
    url = f"/{info['api_base_url'].strip('/')}/v{major}/login/authorize/"
    demand = call(
        url,
        {
            "app_id": play["vars"]["freebox_app_id"],
            "app_name": "PBAnsible",
            "app_version": "1",
            "device_name": socket.gethostname(),
        },
    )["result"]

    print("Accepter la demande sur l'écran de la Freebox...", file=sys.stderr)
    while (status := call(f"{url}{demand['track_id']}")["result"]["status"]) == (
        "pending"
    ):
        time.sleep(2)
    if status != "granted":
        print(f"Autorisation non accordée : {status}", file=sys.stderr)
        return 1

    print("Ligne à ajouter avec « make vault-edit » :", file=sys.stderr)
    print(f"freebox_app_token: {json.dumps(demand['app_token'])}")
    print(
        "Donner ensuite à PBAnsible le droit de modifier les réglages, dans "
        "les paramètres de Freebox OS en mode simplifié : gestion des accès, "
        "onglet Applications.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
