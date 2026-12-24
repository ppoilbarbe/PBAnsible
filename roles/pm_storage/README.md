# Rôle : pm_storage

Recrée les stockages d'un cluster Proxmox : montage des disques locaux, puis
déclaration dans `/etc/pve/storage.cfg`.

## Activation

| Variable       | Défaut  | Description                              |
| -------------- | ------- | ---------------------------------------- |
| `has_storages` | `false` | Monte les disques, déclare les stockages |

Avec `false`, le rôle ne modifie rien : les stockages existants sont conservés.

```bash
./install-and-update -c proxmox -t storage   # simulation
./install-and-update proxmox -t storage
```

## Stockages (`pm_storages`)

Communs à tous les nœuds du cluster, dans `inventory/group_vars/proxmox.yml`. Les
paramètres portent les mêmes noms que dans `storage.cfg`.

```yaml
pm_storages:
  local-ssd:
    type: dir
    path: /var/lib/pve/local-ssd
    content: [rootdir, iso, images]
  backup-nfs:
    type: nfs
    server: 192.0.2.10
    export: /volume1/proxmox
    content: [iso, backup]
  ancien:
    wanted: false   # retire la déclaration, sans supprimer les données
```

- Un stockage absent de `pm_storages` n'est pas modifié.
- Un paramètre ajouté à la main sur un stockage géré est retiré.
- Proxmox ne permet pas de modifier `type`, `path`, `server` ou `export` : le rôle
  s'arrête alors sur une erreur.
- Les stockages qui demandent un mot de passe (CIFS, PBS) ne sont pas gérés.

## Disques locaux (`pm_storage_mounts`)

Propres à chaque nœud, dans `inventory/host_vars/<nœud>.yml`.

```yaml
pm_storage_mounts:
  /var/lib/pve/local-ssd:
    uuid: 00000000-0000-0000-0000-000000000000
    fstype: btrfs    # défaut
    opts: defaults   # défaut
```

**Le rôle ne formate jamais un disque.** Pour un disque neuf, créer le système de
fichiers à la main (`mkfs.btrfs`), puis reporter son UUID, donné par
`lsblk -o NAME,SIZE,FSTYPE,UUID`.

## Réinstallation d'un nœud

1. Intégrer le nœud au cluster (`pvecm add`). Il reçoit alors `storage.cfg`.
2. Vérifier l'UUID de son disque dans `host_vars`.
3. Lancer le rôle : il remonte le disque et complète les déclarations manquantes.

Le contenu des stockages (disques de VM, sauvegardes) n'est pas restauré.
