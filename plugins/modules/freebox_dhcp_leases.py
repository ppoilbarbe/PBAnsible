#!/usr/bin/python

# Copyright © 2026 Marcel Spock
# GNU General Public License v3.0+ (see LICENSE or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""
Voir DOCUMENTATION
"""

import hashlib
import hmac
import json
from urllib.error import HTTPError

# noinspection PyPackageRequirements
from ansible.module_utils.basic import AnsibleModule

# noinspection PyPackageRequirements
from ansible.module_utils.urls import open_url

DOCUMENTATION = """
---
module: freebox_dhcp_leases
author:
    - Marcel Spock <mrspock@cardolan.net>
short_description: Synchronise les baux DHCP statiques d'une Freebox.
description:
   - Crée et modifie les baux statiques au moyen de l'API de Freebox OS.
   - Les baux sont identifiés par leur adresse MAC.
   - L'application doit avoir été autorisée sur la Freebox, avec le droit de
     modifier les réglages (voir C(tools/freebox_authorize.py)).
options:
   url:
     type: str
     description:
        - Adresse de la Freebox.
     default: https://mafreebox.freebox.fr
   ca_path:
     type: path
     description:
        - Certificats racine de Freebox, au format PEM.
   app_id:
     type: str
     description:
        - Identifiant de l'application autorisée.
     required: true
   app_token:
     type: str
     description:
        - Jeton obtenu lors de l'autorisation.
     required: true
   leases:
     type: list
     elements: dict
     description:
        - Baux voulus.
     required: true
     suboptions:
       mac:
         type: str
         description:
            - Adresse MAC de l'appareil.
         required: true
       ip:
         type: str
         description:
            - Adresse IPv4 attribuée.
         required: true
       comment:
         type: str
         description:
            - Commentaire affiché dans Freebox OS.
         default: ''
   purge:
     type: bool
     description:
        - Supprime les baux statiques absents de O(leases).
     default: false
"""

EXAMPLES = """
- name: Synchroniser les baux statiques
  freebox_dhcp_leases:
    ca_path: files/freebox-ca.pem
    app_id: net.example.app
    app_token: "{{ freebox_app_token }}"
    leases:
      - mac: 00:00:5E:00:53:01
        ip: 192.0.2.60
        comment: nas
"""

RETURN = """
diff:
    description: baux avant et après
    returned: always
    type: dict
unmanaged:
    description: baux présents sur la Freebox mais absents de la liste, conservés
    returned: always
    type: list
"""

LEASES = "/dhcp/static_lease/"


class FreeboxError(Exception):
    """Erreur renvoyée par l'API, convertie en fail_json par main()."""


class Freebox:
    """Client minimal de l'API de Freebox OS."""

    def __init__(self, url, ca_path):
        self.url = url.rstrip("/")
        self.ca_path = ca_path
        self.headers = {"Content-Type": "application/json"}
        info = self._send("GET", "/api_version")
        major = info["api_version"].split(".")[0]
        self.base = f"/{info['api_base_url'].strip('/')}/v{major}"

    def _send(self, method, path, data=None):
        try:
            response = open_url(
                self.url + path,
                method=method,
                data=None if data is None else json.dumps(data),
                headers=self.headers,
                ca_path=self.ca_path,
                timeout=20,
            )
        except HTTPError as error:
            # Les refus de l'API sont décrits en JSON dans le corps de la réponse.
            response = error
        except Exception as error:
            raise FreeboxError(f"{method} {path} : {error}") from error
        try:
            return json.loads(response.read())
        except ValueError as error:
            raise FreeboxError(f"{method} {path} : réponse illisible") from error

    def call(self, method, path, data=None):
        """Appelle l'API et retourne le champ « result »."""
        answer = self._send(method, self.base + path, data)
        if not answer.get("success"):
            raise FreeboxError(
                f"{method} {path} : {answer.get('msg')} ({answer.get('error_code')})"
            )
        return answer.get("result")

    def login(self, app_id, app_token):
        """Ouvre une session et retourne ses permissions."""
        challenge = self.call("GET", "/login/")["challenge"]
        password = hmac.new(app_token.encode(), challenge.encode(), hashlib.sha1)
        session = self.call(
            "POST",
            "/login/session/",
            {"app_id": app_id, "password": password.hexdigest()},
        )
        self.headers["X-Fbx-App-Auth"] = session["session_token"]
        return session.get("permissions", {})

    def logout(self):
        self.call("POST", "/login/logout/")


def _index(leases):
    """Indexe des baux par adresse MAC, en ne gardant que les champs gérés."""
    return {
        lease["mac"].upper(): {"ip": lease["ip"], "comment": lease["comment"] or ""}
        for lease in leases
    }


def _describe(leases):
    """Présente les baux pour l'affichage des différences."""
    return {
        mac: f"{lease['ip']} {lease['comment']}".rstrip()
        for mac, lease in sorted(leases.items())
    }


def _displaced(current, wanted, removed):
    """Retourne les baux à supprimer puis recréer, car un autre prend leur adresse.

    Plusieurs adresses MAC peuvent partager une adresse IP (Ethernet et Wi-Fi d'un
    même appareil) : un bail n'est déplacé que s'il doit lui-même changer d'adresse.
    """
    displaced = set()
    for mac, lease in wanted.items():
        if mac in current and current[mac]["ip"] == lease["ip"]:
            continue
        for other, held in current.items():
            if other == mac or other in removed or held["ip"] != lease["ip"]:
                continue
            if other not in wanted:
                raise FreeboxError(
                    f"{lease['ip']}, voulue pour {mac}, est déjà attribuée à {other}, "
                    "absente de la liste. Supprimer ce bail ou activer purge."
                )
            if wanted[other]["ip"] != held["ip"]:
                displaced.add(other)
    return displaced


def _apply(box, ids, current, wanted, removed, displaced):
    """Envoie les modifications, en libérant d'abord les adresses reprises."""
    for mac in sorted(removed | displaced):
        box.call("DELETE", LEASES + ids[mac])
    for mac, lease in wanted.items():
        if mac not in current or mac in displaced:
            box.call("POST", LEASES, {"mac": mac, **lease})
        elif lease != current[mac]:
            box.call("PUT", LEASES + ids[mac], lease)


def _sync(module, box):
    params = module.params
    wanted = _index(params["leases"])
    if len(wanted) != len(params["leases"]):
        raise FreeboxError("une adresse MAC est présente plusieurs fois dans la liste")

    permissions = box.login(params["app_id"], params["app_token"])
    try:
        # « result » est absent s'il n'y a aucun bail.
        found = box.call("GET", LEASES) or []
        ids = {lease["mac"].upper(): lease["id"] for lease in found}
        current = _index(found)
        extra = set(current) - set(wanted)
        removed = extra if params["purge"] else set()
        displaced = _displaced(current, wanted, removed)
        after = {mac: val for mac, val in current.items() if mac not in removed}
        after |= wanted
        changed = after != current

        if changed and not module.check_mode:
            if not permissions.get("settings"):
                raise FreeboxError(
                    "l'application n'a pas le droit de modifier les réglages "
                    "(paramètres de Freebox OS en mode simplifié, gestion des accès, "
                    "onglet Applications)"
                )
            _apply(box, ids, current, wanted, removed, displaced)
    finally:
        box.logout()

    unmanaged = _describe({mac: current[mac] for mac in extra - removed})
    return dict(
        changed=changed,
        diff=dict(before=_describe(current), after=_describe(after)),
        unmanaged=[f"{mac} {text}" for mac, text in unmanaged.items()],
    )


def main():
    """
    Programme principal appelé par Ansible
    """
    module = AnsibleModule(
        argument_spec=dict(
            url=dict(default="https://mafreebox.freebox.fr"),
            ca_path=dict(type="path"),
            app_id=dict(required=True),
            app_token=dict(required=True, no_log=True),
            leases=dict(
                type="list",
                elements="dict",
                required=True,
                options=dict(
                    mac=dict(required=True),
                    ip=dict(required=True),
                    comment=dict(default=""),
                ),
            ),
            purge=dict(type="bool", default=False),
        ),
        supports_check_mode=True,
    )
    try:
        box = Freebox(module.params["url"], module.params["ca_path"])
        result = _sync(module, box)
    except FreeboxError as error:
        module.fail_json(msg=f"Freebox : {error}")
    module.exit_json(**result)


if __name__ == "__main__":
    main()
