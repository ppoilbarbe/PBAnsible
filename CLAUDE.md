# CLAUDE.md — PBAnsible

Provisionnement Ansible de PC Linux (Linux Mint) et cluster Proxmox (réseau « Montlaur »).
Auteur : Marcel Spock <mrspock@cardolan.net>, PBMou. Licence GPL-3.0-or-later. Python ≥ 3.11.

## Architecture — Groupes de machines

| Groupe      | Type               | Installation de base    | Rôle d'Ansible                                 |
| ----------- | ------------------ | ----------------------- | ---------------------------------------------- |
| `known`     | PC desktop         | DVD Ubuntu / Linux Mint | Provisionnement complet (tous les rôles)       |
| `proxmox`   | Nœuds Proxmox      | Image ISO Proxmox       | Paramétrage (réseau, facts, stockages, NVidia) |
| `vm`        | VMs sur Proxmox    | *(à l'étude)*           | *(en préparation)*                             |

Playbook principal : `install.yml`.

## Environnement

- **pixi** : environnement du dépôt (`.pixi/`, Python 3.11) déclaré dans `pyproject.toml`
  (`[tool.pixi.dependencies]`) — pas d'activation manuelle, chaque script/cible passe par `pixi run`

## Langue

- **Texte visible** (commentaires, docs Markdown, commits, tags) : **français**
- **Identifiants techniques** (variables, mots-clés YAML, clés Ansible, fonctions Python) : **anglais**

## Commandes

**Scripts** (pixi géré automatiquement) :

```
./install-and-update           # tous les hôtes du groupe known
./install-and-update machine   # hôte spécifique (ex : gandalf)
```

**Makefile** (installe pixi si absent) :

```
make venv           # crée/met à jour l'env pixi (Ansible + outillage)
make hooks          # installe le hook Git pre-commit
make lint           # ruff check plugins/ + shellcheck scripts shell
make format         # ruff format + fix plugins/
make check          # pre-commit run --all-files (tous les contrôles)
make check-yaml     # ansible-lint uniquement via pre-commit
make check-markdown # markdownlint-cli2 sur tous les fichiers Markdown
make nodes          # affiche les nœuds par groupe (adresse IP, activation, commentaire)
make freebox-authorize # autorise PBAnsible sur la Freebox (une seule fois)
make freebox-list   # affiche les baux DHCP de la Freebox (YAML), MODE=full pour tous les champs
make freebox-check  # montre les baux DHCP à modifier sur la Freebox (simulation)
make freebox-sync   # copie les adresses fixes (ips) dans les baux DHCP de la Freebox
make docs           # documentation HTML dans build/doc (pandoc, sommaire DOCS.md)
make docs-view      # idem, puis ouverture dans le navigateur par défaut
make vault-edit     # modifie les données privées chiffrées (group_vars/all/network.yml)
make vault-encrypt  # les chiffre si elles sont en clair
make clean          # supprime caches et artefacts
make dist           # archives dist/pbansible-x.y.z.tar.gz et .zip (git archive de HEAD)
make version / bump-patch / bump-minor / bump-major
```

Options fréquentes de `install-and-update` : `--ask` (sudo), `-c` (dry-run), `-t TAG` (tags), `-T TAG` (skip-tags), `-v` (verbose)

## Règles Ansible

- **Extensions YAML** : `.yml` uniquement, jamais `.yaml`.
- **Templates** (`roles/*/templates/`) : pas d'extension `.j2` — extension = format cible. `.j2` autorisé hors `templates/`.
- **Modes** : notation symbolique uniquement — `mode: u=rwx,g=rxs,o=rx` ✓ ; `"2755"` ✗ ; `02755` ✗.
- **`meta/main.yml`** : obligatoire dans chaque rôle.
- **`ansible_managed`** : une seule ligne — ne pas modifier sans mesurer l'impact global.
- **ansible-lint** : zéro erreur/avertissement (`make check-yaml`). Jamais de `# noqa` — corriger le code.
  Exceptions configurées dans `.ansible-lint` : `experimental`, `var-naming[no-role-prefix]`.
- **FQCN** : noms pleinement qualifiés pour tous les modules et actions.

## Règles Python (plugins)

Plugins : `plugins/filters/` (filtres Jinja2), `plugins/modules/` (modules Ansible custom).

- Formatage/vérification : `ruff format` + `ruff check` (config `pyproject.toml`, line-length 88, Python 3.11)
- Structure filtre obligatoire : `class FilterModule: def filters(self) -> dict: return {"name": fn}`
- Erreurs : `AnsibleFilterError` (filtres), `AnsibleRuntimeError` (modules) — jamais d'exception Python générique.

## Workflow Git

- Commits et noms de tags : en français.
- Avant commit : `pre-commit run --all-files` — zéro erreur, zéro fichier modifié. Ne jamais pousser si ça échoue.
- Avant tag/release : mettre à jour `CHANGELOG.md` avec `## [X.Y.Z] – YYYY-MM-DD` (format Keep a Changelog).

## Maintenance — OBLIGATOIRE

Après chaque session modifiant le projet, mettre à jour **`claude_summary.txt`** :
version, architecture, modules, décisions techniques. En cas de divergence, le code source fait foi.
