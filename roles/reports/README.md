# Rôle : reports

Affiche un résumé des variables de configuration actives sur chaque nœud.
Utile pour le débogage et la vérification de l'inventaire.

## Activation

| Variable     | Défaut  | Description                   |
| ------------ | ------- | ----------------------------- |
| `do_reports` | `false` | Active l'affichage du rapport |

## Utilisation

```bash
./install-and-update --tags reports -e do_reports=true
```

Les variables affichées correspondent aux préfixes : `app_`, `can_`, `has_`,
`ssh_`, `nfs_`, `user_`, `default_`, `grub_`, `samba_`.
