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

## freebox_dhcp_leases.py

Synchronise les baux DHCP statiques d'une Freebox avec une liste, au moyen de l'API de
Freebox OS. Le playbook `freebox.yml` l'utilise pour copier la variable `ips` de
l'inventaire (appareils actifs seulement). Un appareil Wi-Fi et filaire a un bail par
adresse MAC, tous avec la même adresse IP.

Mise en place, une seule fois, depuis le réseau local :

1. `make freebox-authorize`, puis accepter la demande sur l'écran de la Freebox.
2. Ajouter la ligne `freebox_app_token` affichée avec `make vault-edit`.
3. Dans les paramètres de Freebox OS, en **mode simplifié** (absent du mode avancé),
   ouvrir la gestion des accès, onglet Applications, et donner à PBAnsible le droit de
   modifier les réglages.

Ensuite :

- `make freebox-list` : affiche les baux de la Freebox (YAML) ; `MODE=full` pour tous
  les champs.
- `make freebox-check` : montre les différences sans rien modifier.
- `make freebox-sync` : applique les modifications.

Les baux absents de l'inventaire sont conservés et affichés. Pour les supprimer, mettre
`freebox_purge: true` dans `freebox.yml`.

```yaml
- name: Synchroniser les baux statiques
  freebox_dhcp_leases:
    ca_path: files/freebox-ca.pem
    app_id: net.example.app
    app_token: "{{ freebox_app_token }}"
    leases:
      - mac: 00:00:5E:00:53:01
        ip: 192.0.2.60
        comment: nas
    purge: false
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
