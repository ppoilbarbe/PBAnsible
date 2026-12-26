# Rôle : networking

Gestion du réseau local : fichier `/etc/hosts`, partages NFS (client et
serveur), partages Samba, Wake-on-LAN.

## Activation

| Variable                   | Défaut  | Description                                         |
| -------------------------- | ------- | --------------------------------------------------- |
| `has_local_hosts`          | `false` | Gère `/etc/hosts` depuis l'inventaire               |
| `has_local_hosts_standard` | `false` | Variante standard de la construction du hosts       |
| `has_ip_plan_csv`          | `false` | Intègre le plan d'adressage CSV dans hosts          |
| `has_nfs`                  | `false` | Monte les partages NFS (client autofs)              |
| `has_nfs_server`           | `false` | Active le serveur NFS                               |
| `has_samba`                | `false` | Active les partages Samba                           |
| `has_wol`                  | `false` | Installe les outils Wake-on-LAN                     |
| `can_remove_nfs`           | `false` | Autorise la suppression des configs NFS résiduelles |

## Variables de configuration

```yaml
# Exports NFS (serveur uniquement)
nfs_exports:
  /data/export: "*(ro,sync,no_subtree_check)"

# Partages Samba
samba_shares:
  media:
    path: /data/media
    comment: Médias partagés
```

## Adresses fixes (`ips`)

La variable `ips` décrit les appareils du réseau. Elle sert à générer `/etc/hosts`, le
plan d'adressage CSV et le script Wake-on-LAN. Elle contient des données privées
(adresses MAC, équipements) ; elle est donc chiffrée avec Ansible Vault dans
`inventory/group_vars/all/network.yml`.

```yaml
ips:
  # Dernier octet de l'adresse IP (préfixe : ip_prefix, dans vars/main.yml)
  60:
    enabled: true
    names: [nas, linux]
    mac: ["00:00:5E:00:53:01", "00:00:5E:00:53:02"]
    # Facultatif, dans l'ordre de mac ("" : aucun) : complète le commentaire des baux
    # de la Freebox, ici « Serveur de fichiers (filaire) »
    mac_comment: [(filaire), (Wi-Fi)]
    comment: Serveur de fichiers
    wol: true
```

Le mot de passe est lu dans `~/.config/pbansible/vault-pass`, hors du dépôt. Si ce
fichier n'existe pas, `install-and-update` demande le mot de passe.

Les mêmes données alimentent les baux DHCP statiques de la Freebox : voir le module
[freebox_dhcp_leases](../../plugins/modules/README.md#freebox_dhcp_leasespy).

- `make vault-edit` : modifie le fichier chiffré.
- `make vault-encrypt` : chiffre le fichier s'il est en clair. Un hook pre-commit
  refuse de le commiter en clair.
