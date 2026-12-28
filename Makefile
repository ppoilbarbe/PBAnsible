# ---------------------------------------------------------------------------
# PBAnsible – Makefile
# ---------------------------------------------------------------------------
PIXI := $(HOME)/.pixi/bin/pixi
ifdef NOCONDA
PIXI_RUN   :=
else
PIXI_RUN   := $(PIXI) run
endif

PLAYBOOK   := install.yml

# Données privées de l'inventaire, chiffrées avec Ansible Vault. Le mot de passe est
# lu dans un fichier hors du dépôt.
VAULT_FILE := inventory/group_vars/all/network.yml
VAULT_PASS := $(HOME)/.config/pbansible/vault-pass
ifneq ($(wildcard $(VAULT_PASS)),)
export ANSIBLE_VAULT_PASSWORD_FILE ?= $(VAULT_PASS)
endif

# Scripts shell du projet (vérifiés par shellcheck)
SHELL_SCRIPTS := install-and-update

VERSION    := $(shell grep '^version' pyproject.toml | sed 's/version = "\(.*\)"/\1/')
DIST_NAME  := pbansible-$(VERSION)
DIST_DIR   := dist

# Documentation HTML : DOCS.md devient index.html, les autres fichiers gardent
# leur chemin (roles/grub/README.md -> roles/grub/README.html)
BUILD_DIR  := build
DOC_DIR    := $(BUILD_DIR)/doc
DOC_TOOLS  := tools/docs
DOC_PAGES  := README.md IP_PLAN.md VM_PROXMOX.md README_ASUSTOR.md CHANGELOG.md \
              $(sort $(wildcard roles/*/README.md plugins/*/README.md))

.DEFAULT_GOAL := help

.PHONY: venv hooks lint format check check-yaml check-markdown nodes tags tags-only docs docs-view vault-encrypt vault-edit clean dist version bump-patch bump-minor bump-major help
.PHONY: freebox-authorize freebox-list freebox-check freebox-sync

$(PIXI):
	@printf "pixi introuvable, installation...\n"
	curl -fsSL https://pixi.sh/install.sh | sh

venv: $(PIXI)  ## Crée ou met à jour l'environnement pixi
	$(PIXI) install

hooks: venv  ## Installe le hook Git pre-commit (vérifications à chaque commit)
	$(PIXI_RUN) pre-commit install

format:  ## Formate le code Python des plugins avec ruff
	$(PIXI_RUN) pre-commit run ruff
	$(PIXI_RUN) pre-commit run ruff-format

check:  ## Lance tous les contrôles via pre-commit (gitleaks, ruff, shellcheck, markdownlint, ansible-lint)
	SKIP=no-commit-to-branch $(PIXI_RUN) pre-commit run --all-files

check-yaml:  ## Lance ansible-lint via pre-commit
	$(PIXI_RUN) pre-commit run ansible-lint --all-files

check-markdown:  ## Vérifie tous les fichiers Markdown via pre-commit
	$(PIXI_RUN) pre-commit run markdownlint-cli2 --all-files

nodes:  ## Affiche les nœuds de l'inventaire par groupe (adresse IP, activation, commentaire)
	@$(PIXI_RUN) python3 tools/show_nodes.py

tags:  ## Liste toutes les tâches avec leurs tags, y compris celles marquées « never »
	$(PIXI_RUN) ansible-playbook --list-tasks --tags tagged,never $(PLAYBOOK)

tags-only:  ## Liste uniquement les noms de tags (exclut les tâches « never »)
	$(PIXI_RUN) ansible-playbook --list-tags $(PLAYBOOK)

vault-encrypt:  ## Chiffre les données privées de l'inventaire (Ansible Vault)
	$(PIXI_RUN) ansible-vault encrypt $(VAULT_FILE)

vault-edit:  ## Modifie les données privées de l'inventaire (Ansible Vault)
	$(PIXI_RUN) ansible-vault edit $(VAULT_FILE)

docs:  ## Génère la documentation HTML dans build/doc (pandoc)
	@rm -rf $(DOC_DIR)
	@mkdir -p $(DOC_DIR)
	@cp $(DOC_TOOLS)/style.css $(DOC_DIR)/
	@set -e; for src in DOCS.md $(DOC_PAGES); do \
	    if [ "$$src" = DOCS.md ]; then \
	      dst=$(DOC_DIR)/index.html; \
	    else \
	      grep -qF "($$src)" DOCS.md || { \
	        echo "[docs] $$src n'est pas référencé dans DOCS.md" >&2; exit 1; }; \
	      dst="$(DOC_DIR)/$${src%.md}.html"; \
	    fi; \
	    mkdir -p "$$(dirname "$$dst")"; \
	    $(PIXI_RUN) pandoc --from gfm --to html5 --standalone --toc --toc-depth 3 \
	      --template $(DOC_TOOLS)/template.html --lua-filter $(DOC_TOOLS)/filter.lua \
	      --fail-if-warnings --output "$$dst" "$$src"; \
	  done
	@echo "[docs] $(DOC_DIR)/index.html"

docs-view: docs  ## Génère la documentation et l'ouvre dans le navigateur par défaut
	@xdg-open $(DOC_DIR)/index.html

clean:  ## Supprime les caches et artefacts générés
	rm -rf $(DIST_DIR) $(BUILD_DIR) .ruff_cache
	find . -name "__pycache__" -not -path "./.git/*" -exec rm -rf {} +
	find . -name "*.pyc" -not -path "./.git/*" -delete

dist:  ## Crée les archives dist/pbansible-x.y.z.tar.gz et .zip (fichiers commités)
	@git diff --quiet HEAD || \
	  echo "[dist] attention : les modifications non commitées ne sont pas incluses" >&2
	@mkdir -p $(DIST_DIR)
	@git archive --prefix=$(DIST_NAME)/ -o $(DIST_DIR)/$(DIST_NAME).tar.gz HEAD
	@git archive --prefix=$(DIST_NAME)/ -o $(DIST_DIR)/$(DIST_NAME).zip HEAD
	@echo "[dist] $(DIST_DIR)/$(DIST_NAME).tar.gz"
	@echo "[dist] $(DIST_DIR)/$(DIST_NAME).zip"

version:  ## Affiche la version courante
	@grep '^version' pyproject.toml | sed 's/version = "\(.*\)"/\1/'

bump-patch:  ## Incrémente le patch  (0.1.0 → 0.1.1)
	$(PIXI_RUN) python3 tools/bump_version.py patch

bump-minor:  ## Incrémente le mineur (0.1.0 → 0.2.0, remet patch à zéro)
	$(PIXI_RUN) python3 tools/bump_version.py minor

bump-major:  ## Incrémente le majeur (0.1.0 → 1.0.0, remet minor+patch à zéro)
	$(PIXI_RUN) python3 tools/bump_version.py major

help:  ## Affiche cette aide
	@echo ""
	@echo "PBAnsible – cibles Makefile disponibles"
	@echo "========================================"
	@grep -E '^([a-zA-Z_-]+:.*?## |##@ ).*$$' $(MAKEFILE_LIST) | \
	    awk 'BEGIN {FS = ":.*?## "}; /^##@ / {printf "\n%s\n", substr($$0, 5); next}; {printf "  \033[36m%-17s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  Variable NOCONDA=1  Bypasse pixi run ; les outils doivent être dans le PATH"
	@echo "  ex : make lint NOCONDA=1   ou   export NOCONDA=1"
	@echo ""

# ---------------------------------------------------------------------------
# Freebox – baux DHCP statiques. « ##@ » ouvre un groupe dans l'aide.
# ---------------------------------------------------------------------------
##@ Freebox

freebox-authorize:  ## Autorise PBAnsible sur la Freebox et affiche le jeton (une seule fois)
	@$(PIXI_RUN) python3 tools/freebox_authorize.py

freebox-list: MODE = simple
freebox-list:  ## Affiche les baux DHCP statiques de la Freebox (YAML), MODE=full pour tous les champs
	@$(PIXI_RUN) python3 tools/freebox_list.py $(MODE)

freebox-check:  ## Montre les baux DHCP statiques à modifier sur la Freebox, sans rien changer
	$(PIXI_RUN) ansible-playbook --check --diff freebox.yml

freebox-sync:  ## Copie les adresses fixes de l'inventaire dans les baux DHCP de la Freebox
	$(PIXI_RUN) ansible-playbook --diff freebox.yml
