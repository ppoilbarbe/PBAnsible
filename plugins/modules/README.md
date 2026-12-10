# Modules Ansible personnalisés

## apache2_site.py

Active ou désactive un virtualhost Apache2 (équivalent de `a2ensite` /
`a2dissite`).

```yaml
- name: Activer mon site
  apache2_site:
    name: mon-site
    state: present   # ou absent
```

## apt_key_file.py

Gère les clés GPG pour les dépôts APT (fichiers `.gpg` dans
`/etc/apt/keyrings/`). Alternative au module `apt_key` déprécié, compatible
avec la méthode moderne de signature des dépôts.

```yaml
- name: Ajouter la clé du dépôt
  apt_key_file:
    url: https://example.com/repo.gpg
    dest: /etc/apt/keyrings/example.gpg
    state: present   # ou absent
```
