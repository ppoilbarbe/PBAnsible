# Rôle : grub

Configure GRUB via un fichier de surcharge dans `/etc/default/grub.d/`.
Sans effet si `has_grub_config` vaut `false`.

## Activation

| Variable               | Défaut  | Description                                                             |
| ---------------------- | ------- | ----------------------------------------------------------------------- |
| `has_grub_config`      | `false` | Déploie la configuration GRUB personnalisée                             |
| `has_warm_reboot_menu` | `false` | Cache le menu à froid, l'affiche après un redémarrage (voir ci-dessous) |

## Variables de configuration

| Variable                  | Défaut  | Description                                   |
| ------------------------- | ------- | --------------------------------------------- |
| `grub_timeout`            | `1`     | Délai avant le démarrage (secondes)           |
| `grub_recordfail_timeout` | `6`     | Délai si démarrage précédent échoué           |
| `grub_style`              | `menu`  | Style du menu (`menu`, `hidden`, `countdown`) |
| `grub_os_prober`          | `false` | Détecte les autres systèmes d'exploitation    |

Si GRUB ne peut pas écrire dans `/boot/grub` (btrfs, LVM) en UEFI, il utilise
`grub_recordfail_timeout` à chaque démarrage, sauf avec `has_warm_reboot_menu`.

## Menu affiché seulement après un redémarrage

GRUB ne distingue pas un démarrage à froid d'un redémarrage. Avec
`has_grub_config: true` et `has_warm_reboot_menu: true`, le service
`grub-warm-reboot` écrit un indicateur dans `grubenv` lors d'un redémarrage, et
`/etc/grub.d/99_warm_reboot` choisit le délai. `grub_style` est alors ignoré.

| Démarrage            | Menu    | Délai                                          |
| -------------------- | ------- | ---------------------------------------------- |
| À froid              | Caché   | `grub_timeout`, pendant lequel Échap l'affiche |
| Après un redémarrage | Affiché | `grub_recordfail_timeout`                      |

Limites :

- Seul un redémarrage propre lancé depuis Linux est détecté, pas le bouton reset,
  un plantage ou un redémarrage depuis un autre système.
- Si GRUB ne peut pas écrire dans `/boot/grub` (btrfs, LVM), le menu ne s'affiche pas
  automatiquement après l'échec d'un démarrage à froid : utiliser Échap.
