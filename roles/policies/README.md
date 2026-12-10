# Rôle : policies

Déploie des politiques de configuration pour les navigateurs (Firefox,
Chrome, Chromium, Edge) via des fichiers JSON dans les répertoires système.

## Activation

| Variable               | Défaut  | Description                                      |
| ---------------------- | ------- | ------------------------------------------------ |
| `has_browser_policies` | `false` | Active le déploiement des politiques navigateurs |

## Configuration

`browser_policies` (liste, définie dans `defaults/main.yml` et surchargeable) :

```yaml
browser_policies:
  - name: Firefox policies
    wanted: true
    policy_file: /etc/firefox/policies/policies.json
    values:
      policies:
        DisableAppUpdate: true
        PasswordManagerEnabled: false
```

Chaque entrée a un champ `wanted` (bool) qui permet de désactiver
individuellement une politique sans supprimer sa définition.
