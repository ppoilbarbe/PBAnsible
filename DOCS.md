# Documentation de PBAnsible

Point d'entrée de la documentation. `make docs` en produit une version HTML dans
`build/doc/`, dont cette page est l'accueil.

## Généralités

- [Présentation et utilisation](README.md) : commandes, configuration,
  installation, règles d'écriture.
- [Journal des modifications](CHANGELOG.md).

## Réseau et machines

- [Plan d'adressage IP](IP_PLAN.md) : sous-réseaux et schéma du réseau.
- [Machines virtuelles Proxmox](VM_PROXMOX.md).
- [NAS Asustor](README_ASUSTOR.md).

## Rôles

- [facts](roles/facts/README.md) : informations collectées sur chaque nœud.
- [general](roles/general/README.md) : paquets courants, Flatpak, impression, VueScan.
- [grub](roles/grub/README.md) : configuration de GRUB.
- [languages](roles/languages/README.md) : langues et locale du système.
- [networking](roles/networking/README.md) : `/etc/hosts`, NFS, Samba, Wake-on-LAN.
- [pm_nvidia_passthrough](roles/pm_nvidia_passthrough/README.md) : cartes NVidia réservées aux VM Proxmox.
- [pm_storage](roles/pm_storage/README.md) : stockages du cluster Proxmox.
- [policies](roles/policies/README.md) : politiques des navigateurs.
- [reports](roles/reports/README.md) : résumé de la configuration active.
- [tmp_dir](roles/tmp_dir/README.md) : `/tmp` en mémoire.
- [upgrade](roles/upgrade/README.md) : mise à jour des paquets.
- [users](roles/users/README.md) : utilisateurs et groupes locaux.
- [virtualization](roles/virtualization/README.md) : outils invité des machines virtuelles.

## Plugins

- [Filtres Jinja2](plugins/filters/README.md).
- [Modules Ansible](plugins/modules/README.md).
