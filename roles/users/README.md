# Rôle : users

Gestion des utilisateurs et groupes locaux. Crée ou supprime les comptes
selon la variable `accounts`.

## Activation

| Variable          | Défaut  | Description                               |
| ----------------- | ------- | ----------------------------------------- |
| `has_local_users` | `false` | Active la gestion des utilisateurs locaux |

## Variables

`accounts` (dict, défini en group_vars ou host_vars) :

```yaml
accounts:
  alice:
    id: 1001
    comment: Alice Durand
    state: present
  bob:
    id: 1002
    comment: Bob Martin
    state: absent
```
