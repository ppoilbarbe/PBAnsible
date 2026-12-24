# Modules Ansible personnalisés

## apache2_site.py

Active ou désactive un virtualhost Apache2 (équivalent de `a2ensite` /
`a2dissite`).

```yaml
- name: Activer mon site
  apache2_site:
    name: mon-site
    state: present   # ou absent
```

## apt_key_file.py

Gère les clés GPG pour les dépôts APT (fichiers `.gpg` dans
`/etc/apt/keyrings/`). Alternative au module `apt_key` déprécié, compatible
avec la méthode moderne de signature des dépôts.

```yaml
- name: Ajouter la clé du dépôt
  apt_key_file:
    url: https://example.com/repo.gpg
    dest: /etc/apt/keyrings/example.gpg
    state: present   # ou absent
```

## pve_storage.py

Déclare un stockage dans Proxmox VE (`/etc/pve/storage.cfg`) au moyen de `pvesh`.
Utilisé par le rôle [pm_storage](../../roles/pm_storage/README.md).

```yaml
- name: Déclarer un partage NFS
  pve_storage:
    name: backup-nfs
    options:
      type: nfs
      server: 192.0.2.10
      export: /volume1/proxmox
      content: [iso, backup]
    state: present   # ou absent
```
