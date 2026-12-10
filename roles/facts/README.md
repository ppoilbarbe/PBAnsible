# Rôle : facts

Collecte et enregistre des facts personnalisés sur chaque nœud :
imprimantes installées, architectures disponibles, informations processeur.

## Activation

| Variable           | Défaut  | Description                               |
| ------------------ | ------- | ----------------------------------------- |
| `has_custom_facts` | `false` | Active la collecte de facts personnalisés |
| `show_facts`       | `false` | Affiche les facts récoltés (débogage)     |

## Utilisation

```yaml
# host_vars/ma-machine.yml
has_custom_facts: true
```
