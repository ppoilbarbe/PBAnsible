# Changelog

Toutes les modifications notables de PBAnsible sont documentées ici.
Ce projet respecte la [gestion sémantique de version](https://semver.org/lang/fr/)
et le format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/).

## [Unreleased]

### Added

- **`has_warm_reboot_menu`** (`grub` role, disabled by default, enabled for the `known`
  group): hides the GRUB menu on a cold boot (`grub_timeout`) and shows it after a
  reboot started from Linux (`grub_recordfail_timeout`).
- **`nodes` Makefile target**: shows the inventory nodes by group, with their IP
  address, enabled state and comment.
- **`pm_storage` role** (`proxmox` group): mounts the local disks and declares the
  storages of the Proxmox cluster, using the new `pve_storage` module. Configured for
  `proxmox1`, `proxmox2` and `proxmox3`.
- **`vm` group** (empty for now) and its play in `install.yml`, to prepare the setup of
  the virtual machines. Replaces the planned name `vmproxmox`.
- **`freebox_dhcp_leases` module** and `freebox.yml` playbook: copy the fixed addresses of
  the inventory (`ips`) to the static DHCP leases of the Freebox. New Makefile targets:
  `freebox-authorize`, `freebox-list`, `freebox-check` and `freebox-sync`, in their own
  group in `make help`. `freebox-list` hides the `host` and `options` fields unless
  `MODE=full` is given. The optional `mac_comment` field of `ips` tells apart the leases
  of a device with several MAC addresses.
- **`isilmou`**: host added to the `known` group, with its own `host_vars`.

### Changed

- **`grub_timeout`**: default raised from 0 to 1 second; override removed for `gandalf`.
- **pre-commit**: shellcheck, ruff and markdownlint-cli2 hooks updated.
- **`nvidia_passthrough` role** renamed to `pm_nvidia_passthrough`, as it only applies to
  Proxmox nodes. Variables, tags and files on the nodes are unchanged.
- **`proxmox1`**: excluded from NVidia passthrough, as the card is its only graphics
  adapter.
- **`.gitignore`**: private notes (`infotmp.*`) are ignored.

### Removed

- **`conversions`**: host removed from the inventory.

### Fixed

- **`install-and-update`**: `--option` values are passed as is, even with spaces (one
  `--option` per argument); a relative log path is resolved from the calling directory
  instead of the repository; `--help` exits with code 0.
- **`networking` role**: `/etc/avahi/hosts` is only written when Avahi is installed;
  the role failed on Proxmox nodes.
- **`ansible.cfg`**: `~/.ansible/collections` is no longer searched, as mock modules left
  there by ansible-lint could hide the real ones (`mount`, `sysctl`, `flatpak`).

## [0.6.0] – 2026-12-18

> **Note :** le dépôt a été réinitialisé pour supprimer les vieilleries totalement
> inutiles. Les versions antérieures ne sont donc plus disponibles.

### Added

- **Cible Makefile `docs`** : documentation HTML dans `build/doc/`, générée par
  pandoc (modèle, style et filtre dans `tools/docs/`) à partir de `DOCS.md`, des
  documents de la racine et des README des rôles et plugins.
- **Cible Makefile `docs-view`** : génère la documentation et l'ouvre dans le
  navigateur par défaut (`xdg-open`).
- **gitleaks** (`.pre-commit-config.yaml`) : recherche de secrets dans les
  modifications indexées avant chaque commit, et dans tout l'historique
  (`make check`, CI).
- **`DOCS.md`** : sommaire de la documentation.
- **CI** : construction de la documentation à chaque exécution ; publication sur
  GitHub Pages depuis `main` si la variable de dépôt `PUBLISH_PAGES` vaut `true`.
- **`nas_http_base`** : variable de base HTTP (groupe `known`) pour télécharger
  les paquets hors dépôt depuis le NAS — remplace la dépendance NFS.
- **Alias `linux`** : nom d'hôte NAS ajouté dans `/etc/hosts` via le rôle
  `networking`.
- **README.md par rôle** : 11 fichiers créés (facts, users, networking, grub,
  upgrade, general, virtualization, policies, languages, tmp_dir, reports).
- **`plugins/filters/README.md`** et **`plugins/modules/README.md`** : documentation
  des 9 filtres Jinja2 et des 2 modules Ansible custom.
- **`claude_summary.txt`** : état de l'implémentation pour la reprise de contexte
  entre sessions Claude.
- **`has_development: false`** : default manquant ajouté dans `roles/general/defaults/main.yml`.
- **`dependencies: []`** : ajouté dans `meta/main.yml` des rôles `languages` et `virtualization`.
- **`[Unreleased]`** et mention [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/)
  dans `CHANGELOG.md`.
- **pixi** : environnement du projet (`pyproject.toml` — `[tool.pixi.workspace]` /
  `[tool.pixi.dependencies]`), remplace l'environnement conda nommé
  `ansible-montlaur` ; `pixi.lock` committé.
- **Cible Makefile `venv`** : installe pixi lui-même si absent
  (`~/.pixi/bin/pixi`) et crée/met à jour l'environnement du projet
  (`pixi install`) — remplace le script `create-ansible-venv`.
- **Cible Makefile `hooks`** : installe le hook Git pre-commit
  (`pre-commit install`), dépend de `venv`.
- **Rôle `nvidia_passthrough`** (groupe `proxmox`) : passthrough PCI des cartes
  NVidia vers les VMs, contrôlé par `use_nvidia` (`false` par défaut, ce qui
  supprime la configuration) ; activé pour tout le groupe `proxmox`.
- **`communicates`** : attribut optionnel de `flatpak_packages` (rôle `general`)
  autorisant une application Flatpak à lancer d'autres programmes
  (`--talk-name=org.freedesktop.Flatpak`).

### Changed

- **`IP_PLAN.md`** : schéma du réseau affiché avec le placement par défaut de
  Mermaid ; ELK, devenu inutile, n'est plus chargé par les pages HTML (lignes
  gardées en commentaire).
- **Adresses fixes du réseau** (`ips`) : déplacées du rôle `networking` vers
  `inventory/group_vars/all/network.yml`, chiffré avec Ansible Vault ; `all.yml`
  devient `all/main.yml`. Cibles `vault-edit` et `vault-encrypt`, et hook pre-commit
  refusant le fichier en clair. `install-and-update` lit le mot de passe dans
  `~/.config/pbansible/vault-pass`, ou le demande.
- **`make dist`** : archives créées avec `git archive`, donc limitées aux fichiers
  commités ; les fichiers ignorés par Git (`.claude/`, `.idea/`…) n'y figurent plus.
- **VueScan et TurboPrint** : installation via `get_url` (force: true) + `apt deb:`
  depuis `nas_http_base` — la dépendance NFS est supprimée.
- **GRUB** : premier démarrage sans attente du menu ; reboot affiche le menu 5 secondes.
- **`networking/tasks/samba.yml`** : `has_samba` utilisé directement (suppression
  de la variable locale `wanted`).
- **`install.yml`** : architecture documentée — groupes `known`, `proxmox`, `vmproxmox`
  décrits en commentaire ; noms des plays traduits en français.
- **`README.md`** : section Architecture ajoutée (tableau des trois groupes de machines).
- **`CLAUDE.md`** : section Architecture ajoutée, optimisation des tokens, suppression
  de la contrainte de squash avant push.
- **Makefile** : patron `CONDA_RUN`/`NOCONDA` — toutes les commandes outillées
  passent par l'environnement conda `ansible-montlaur`.
- **CI** (`ci.yml`) : `make check NOCONDA=1` remplace l'appel direct à `pre-commit` ;
  `tools/extract_changelog.py` (chemin mis à jour).
- **`scripts/`** renommé en **`tools/`**.
- **`.pre-commit-config.yaml`** : mise à jour ruff v0.15.10→v0.17.7,
  markdownlint v0.22.0→v0.24.2, ansible-lint v26.4.0→v26.11.1,
  shellcheck-py v0.11.0.1→v0.11.0.1-1 ; hook `ansible-lint` exécuté avec
  `language_version: python3` (Python de l'environnement pixi au lieu de 3.14).
- **Makefile** : `CONDA_RUN` renommé en `PIXI_RUN` (`pixi run` au lieu de
  `conda run -n ansible-montlaur`) ; l'échappatoire `NOCONDA` est conservée
  telle quelle.
- **`install-and-update`** : activation conda (`activate_env`/`deactivate_env`,
  `ANSIBLE_CONDA_ENV_DIR`) remplacée par un appel direct à
  `pixi run ansible-playbook`.
- **CI** (`ci.yml`) : `prefix-dev/setup-pixi` (avec `activate-environment:
  true`) remplace `actions/setup-python` 3.11 + `pip install ".[dev]"` ;
  l'étape Python 3.14 séparée est supprimée (inutile depuis `language_version: python3`).
- **`.pre-commit-config.yaml`** : hook `markdownlint-cli2` exécuté avec la dernière
  LTS de Node (`language_version: lts`) au lieu de la dernière version publiée,
  même alpha.
- **`.gitignore`** : `ansible*/` (emplacement de l'env conda) remplacé par
  `.pixi/`.
- **README.md / CLAUDE.md** : documentation mise à jour pour pixi
  (`make venv` remplace `./create-ansible-venv`).
- **Geeqie** : installé en Flatpak (`org.geeqie.Geeqie`) au lieu du paquet deb.
- **`plugins/filters/states.py`** : `set_absent` accepte aussi une chaîne
  `"true"`/`"false"` en plus d'un booléen.
- **`ansible.cfg`** : `stdout_callback=yaml` remplacé par
  `stdout_callback=default` et `result_format=yaml` ; `force_handlers` activé
  (les handlers notifiés s'exécutent même si une tâche échoue ensuite).
- **VueScan et TurboPrint** : la dernière version présente sur le NAS est
  installée par défaut (`general/tasks/nas_deb.yml`, commun aux deux) ;
  `vuescan_package` et `turboprint_package` permettent d'imposer un fichier.
- **`gandalf`** : Kdenlive, GIMP et TurboPrint désactivés.
- **`roles/general/README.md`** : description des attributs de `flatpak_packages`,
  des tags et des dépendances ; tableaux des variables corrigés.

### Fixed

- **`general/tasks/prepare.yml`** : `mode: o=rwx,g=,o=` → `mode: u=rwx,g=,o=`
  (répertoire `/root/.gnupg`).
- **`networking/tasks/samba.yml`** : `mode: u=rw,g=ro=r` → `mode: u=rw,g=r,o=r`
  (syntaxe invalide, 2 occurrences).
- **`networking/tasks/main.yml`** : typo `Nerworking` → `Networking`.
- **`README.md`** : extension `.yaml` → `.yml`.
- **`IP_PLAN.md`** : schéma Mermaid refusé par GitHub — `&quot;` remplacé par
  `#quot;` dans le libellé du switch.
- **`IP_PLAN.md`** : schéma du réseau corrigé, la liaison WiFi vers le garage part de
  la Freebox et non du switch 19".

### Removed

- **Rôle `general`** : variables `app_development` et `app_sysctl_watches`, et
  handler `Restart sabnzbdplus`, tous inutilisés.
- **`roles/virtualization/templates/flatpak-run-wrapper.sh`** : doublon du
  template déjà présent dans le rôle `general`, non utilisé par `virtualization`.
- **`create-ansible-venv`** : remplacé par `make venv`.
- **`requirements.txt`** : dépendances désormais déclarées directement dans
  `pyproject.toml` (`[tool.pixi.dependencies]`).
- **`pyproject.toml`** : extra `[project.optional-dependencies] dev`
  (`pre-commit`), devenu inutile puisque pre-commit est maintenant une
  dépendance pixi de premier rang.

## [0.5.0] – 2026-04-13

### Added

- **Infrastructure qualité** : Makefile (`lint`, `format`, `check`, `check-yaml`,
  `check-markdown`, `tags`, `tags-only`, `dist`, `bump-*`), pipeline CI GitHub Actions,
  hooks pre-commit (ruff, shellcheck, markdownlint-cli2, ansible-lint).
- **`pyproject.toml`** : configuration ruff (remplace black, isort, flake8), versionnage
  sémantique.
- **`CHANGELOG.md`** : journal des modifications au format Keep a Changelog.
- **`CLAUDE.md`** : instructions opérationnelles pour Claude Code.
- **`inventory/group_vars/all.yml`** : variable `ansible_managed` (extraite de `ansible.cfg`).
- **`scripts/bump_version.py`** et **`scripts/extract_changelog.py`** : gestion de version
  et extraction des notes de release.

### Changed

- **`create-ansible-venv`** : réécriture complète — intégration de `common.sh`, simplification,
  commentaires en français, mise à jour de `ANSIBLE_VERSIONS` depuis conda-forge.
- **`install-and-update`** : réécriture complète — intégration de `common.sh`, simplification,
  verbosité par compteur, correction de bugs (`--ask-become-pass`, stratégie `debug`).
- **Plugins Python** : correction des violations ruff (f-strings, générateurs, `contextlib.suppress`).
- **YAML** : retrait des guillemets inutiles, `ansible_managed` déplacé dans `group_vars/all.yml`.
- **`.ansible-lint`** : ajout de `mock_modules` pour les collections absentes de l'env pre-commit.
- **`requirements.txt`** : restreint aux paquets conda ; ajout de `gh` (GitHub CLI) ;
  `shellcheck-py` → `shellcheck` (nom conda-forge) ; suppression de `jsonschema` et `ansible`
  (dépendances gérées automatiquement).
- **`pyproject.toml`** : ajout de `[build-system]` et `[project.optional-dependencies] dev`
  (`pre-commit`) pour la CI.
- **CI GitHub Actions** : `pip install ".[dev]"` au lieu de `-r requirements.txt` ;
  ajout de Python 3.14 (requis par le hook pre-commit `ansible-lint v26.4.0`).
- Concordance de la version `pyproject.toml` avec le dernier tag git.

### Removed

- **`common.sh`** : fonctions intégrées directement dans chaque script.
- **`run-command`** : supprimé.
- **`setup.cfg`** : remplacé par la configuration ruff dans `pyproject.toml`.

## [0.4.0] – 2025-01-30

### Added

- Création du répertoire GPG pour root lors du provisionnement.

### Changed

- Mise à jour pour Linux Mint 21.

## [0.3.0] – 2024-05-07

### Changed

- Mise à jour pour Linux Mint 22.
- Suppression des éléments obsolètes.
- Extension des fichiers YAML renommée de `.yaml` en `.yml`.
- Simplifications diverses dans les rôles.

## [0.2.0] – 2022-11-01

### Changed

- Refactorisation : réduction du nombre de rôles et de fichiers.
- Amélioration de l'activation des fonctionnalités par variables et de la sélection
  des tâches par tags.
- Remplacement de Timeshift par Snapper.

## [0.1.0] – 2021-10-05

### Added

- Provisionnement Ansible initial pour PC Linux Mint en réseau domestique.
- Rôles : gestion des paquets, utilisateurs, réseau, virtualisation, GRUB.
- Environnement conda (Miniforge3) pour Ansible.
- Inventaire avec adressage IP fixe en 192.168.1.x.
