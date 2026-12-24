#!/usr/bin/python

# Copyright © 2026 Marcel Spock
# GNU General Public License v3.0+ (see LICENSE or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""
Voir DOCUMENTATION
"""

import json

# noinspection PyPackageRequirements
from ansible.module_utils.basic import AnsibleModule

DOCUMENTATION = """
---
module: pve_storage
author:
    - Marcel Spock <mrspock@cardolan.net>
short_description: Déclare un stockage Proxmox VE.
description:
   - Crée, modifie ou retire la déclaration d'un stockage dans
     C(/etc/pve/storage.cfg), au moyen de C(pvesh).
   - Cette déclaration est commune à tous les nœuds d'un cluster.
   - Les données du stockage ne sont jamais supprimées.
options:
   name:
     type: str
     description:
        - Identifiant du stockage.
     required: true
   options:
     type: dict
     description:
        - Paramètres du stockage, avec les noms de C(storage.cfg), dont C(type).
        - Les listes sont acceptées, par exemple pour C(content).
        - Un paramètre modifiable présent sur le nœud mais absent d'ici est retiré.
        - Ne pas y mettre de secret, Proxmox ne permet pas de le relire.
     default: {}
   state:
     type: str
     description:
        - État voulu de la déclaration.
     choices: ['present', 'absent']
     default: present
requirements: ["pvesh"]
"""

EXAMPLES = """
- name: Déclarer un partage NFS
  pve_storage:
    name: backup-nfs
    options:
      type: nfs
      server: 192.0.2.10
      export: /volume1/proxmox
      content: [iso, backup]

- name: Retirer une déclaration
  pve_storage:
    name: backup-nfs
    state: absent
"""

RETURN = """
diff:
    description: paramètres avant et après
    returned: always
    type: dict
"""

# Paramètres que Proxmox refuse de modifier après la création.
FIXED = {
    "type",
    "path",
    "server",
    "export",
    "share",
    "datastore",
    "pool",
    "vgname",
    "thinpool",
    "snapshot-as-volume-chain",
}

# Ajoutés par l'API, sans être des paramètres de storage.cfg.
METADATA = {"storage", "digest"}

# Paramètres que Proxmox peut renseigner lui-même : ignorés s'ils ne sont pas voulus.
IMPLICIT = FIXED | {"shared"}


def _to_text(value):
    """Convertit une valeur YAML au format attendu par Proxmox."""
    if isinstance(value, bool):
        return str(int(value))
    if isinstance(value, (list, tuple)):
        return ",".join(_to_text(item) for item in value)
    return str(value)


def _same(first, second):
    """Compare deux valeurs, sans tenir compte de l'ordre des listes."""
    if first is None or second is None:
        return first is second
    return set(first.split(",")) == set(second.split(","))


def _pvesh(module, *args):
    command = [module.get_bin_path("pvesh", required=True), *args]
    _, stdout, _ = module.run_command(command, check_rc=True)
    return stdout


def _read(module, name):
    """Retourne les paramètres actuels et l'empreinte de la configuration."""
    storages = json.loads(_pvesh(module, "get", "/storage", "--output-format", "json"))
    for storage in storages:
        if storage["storage"] == name:
            options = {
                key: _to_text(value)
                for key, value in storage.items()
                if key not in METADATA
            }
            return options, storage.get("digest")
    return None, None


def _to_args(options):
    return [arg for key in sorted(options) for arg in (f"--{key}", options[key])]


def _update(module, name, current, digest, wanted):
    """Aligne un stockage existant et retourne les paramètres après modification."""
    changed = {
        key: value
        for key, value in wanted.items()
        if not _same(current.get(key), value)
    }
    removed = sorted(set(current) - set(wanted) - IMPLICIT)

    if fixed := sorted(FIXED & set(changed)):
        details = ", ".join(
            f"{key} : {current.get(key)} -> {changed[key]}" for key in fixed
        )
        module.fail_json(
            msg=f"Stockage {name} : Proxmox ne permet pas de modifier ces paramètres "
            f"({details}). Retirer d'abord la déclaration (state: absent)."
        )

    if (changed or removed) and not module.check_mode:
        args = _to_args(changed)
        if removed:
            args += ["--delete", ",".join(removed)]
        if digest:
            args += ["--digest", digest]
        _pvesh(module, "set", f"/storage/{name}", *args)

    after = {key: value for key, value in current.items() if key not in removed}
    return after | changed


def main():
    """
    Programme principal appelé par Ansible
    """
    module = AnsibleModule(
        argument_spec=dict(
            name=dict(required=True),
            options=dict(type="dict", default={}),
            state=dict(default="present", choices=["absent", "present"]),
        ),
        supports_check_mode=True,
    )
    name = module.params["name"]
    wanted = {key: _to_text(value) for key, value in module.params["options"].items()}
    current, digest = _read(module, name)

    if module.params["state"] == "absent":
        after = None
        if current is not None and not module.check_mode:
            _pvesh(module, "delete", f"/storage/{name}")
    elif "type" not in wanted:
        module.fail_json(
            msg=f"Stockage {name} : le paramètre « type » est obligatoire."
        )
    elif current is None:
        after = wanted
        if not module.check_mode:
            _pvesh(module, "create", "/storage", "--storage", name, *_to_args(wanted))
    else:
        after = _update(module, name, current, digest, wanted)

    module.exit_json(
        changed=current != after,
        diff=dict(before=current or {}, after=after or {}),
    )


if __name__ == "__main__":
    main()
