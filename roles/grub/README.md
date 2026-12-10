# Rôle : grub

Configure GRUB via un fichier de surcharge dans `/etc/default/grub.d/`.
Sans effet si `has_grub_config` vaut `false`.

## Activation

| Variable          | Défaut  | Description                                 |
| ----------------- | ------- | ------------------------------------------- |
| `has_grub_config` | `false` | Déploie la configuration GRUB personnalisée |

## Variables de configuration

| Variable                  | Défaut  | Description                                   |
| ------------------------- | ------- | --------------------------------------------- |
| `grub_timeout`            | `0`     | Délai d'affichage du menu (secondes)          |
| `grub_recordfail_timeout` | `6`     | Délai si démarrage précédent échoué           |
| `grub_style`              | `menu`  | Style du menu (`menu`, `hidden`, `countdown`) |
| `grub_os_prober`          | `false` | Détecte les autres systèmes d'exploitation    |
