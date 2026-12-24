# Rôle : pm_nvidia_passthrough

Réserve les cartes NVidia d'un nœud Proxmox aux machines virtuelles
(passthrough PCI) : l'hôte ne les utilise plus, une VM peut alors les prendre.

## Activation

| Variable     | Défaut  | Description                                |
| ------------ | ------- | ------------------------------------------ |
| `use_nvidia` | `false` | Configure le passthrough des cartes NVidia |

| `use_nvidia` | Carte présente | Effet                                  |
| ------------ | -------------- | -------------------------------------- |
| `true`       | oui            | La configuration est mise en place     |
| `true`       | non            | La configuration du rôle est supprimée |
| `false`      | indifférent    | La configuration du rôle est supprimée |

La variable est à `true` pour tous les nœuds dans `inventory/group_vars/proxmox.yml`.
Pour exclure un nœud :

```yaml
# inventory/host_vars/proxmox2.yml
use_nvidia: false
```

```bash
./install-and-update proxmox2 -t nvidia
```

**Le rôle ne redémarre pas le nœud** : il affiche un message quand un redémarrage
est nécessaire.

## Fichiers gérés

| Fichier                                       | Contenu                                       |
| --------------------------------------------- | --------------------------------------------- |
| `/etc/modprobe.d/nvidia-passthrough.conf`     | Cartes liées à `vfio-pci`, pilotes bloqués    |
| `/etc/modules-load.d/nvidia-passthrough.conf` | Modules VFIO chargés au démarrage             |
| `/etc/default/grub.d/nvidia-passthrough.cfg`  | `intel_iommu=on iommu=pt` (GRUB)              |
| `/etc/kernel/cmdline`                         | `intel_iommu=on iommu=pt` (systemd-boot)      |

Une configuration faite à la main dans d'autres fichiers n'est pas modifiée.
`/etc/kernel/cmdline` est partagé : à la suppression, ces deux paramètres en sont
retirés si le rôle avait été appliqué, même s'ils y figuraient auparavant.

## Limites

- Toutes les cartes NVidia du nœud sont réservées, avec leurs fonctions audio et USB.
- Si la carte NVidia est la seule du nœud, sa console locale devient inutilisable
  après le redémarrage : l'administration se fait par SSH ou par l'interface web.
- VT-d (Intel) ou AMD-Vi doit être activé dans le BIOS/UEFI.
- L'attribution de la carte à une VM (`hostpci`) reste à faire dans Proxmox.

## Vérification après redémarrage

```bash
lspci -nnk -d 10de:              # « Kernel driver in use: vfio-pci »
ls /sys/kernel/iommu_groups      # ne doit pas être vide
```
