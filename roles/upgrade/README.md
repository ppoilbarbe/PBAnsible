# Rôle : upgrade

Met à jour tous les paquets apt vers leur dernière version disponible
(`apt-get upgrade --safe`). Aucune variable de contrôle : ce rôle
s'exécute systématiquement.

## Utilisation

Limiter l'exécution à ce seul rôle :

```bash
./install-and-update --tags upgrade
```
