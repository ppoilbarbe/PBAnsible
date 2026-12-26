# Gestion automatisée des machines personnelles

Provisionnement et maintenance par Ansible du réseau domestique « Montlaur ».

## Architecture — Groupes de machines

| Groupe      | Type de machine    | Installation de base        | Rôle d'Ansible                           |
| ----------- | ------------------ | --------------------------- | ---------------------------------------- |
| `known`     | PC desktop         | DVD Ubuntu / Linux Mint     | Provisionnement complet (tous les rôles) |
| `proxmox`   | Nœuds Proxmox      | Image ISO Proxmox           | Paramétrage (réseau, facts, NVidia)      |
| `vm`        | VMs sur Proxmox    | *(à l'étude)*               | *(en préparation)*                       |

Le playbook principal est `install.yml`.

## PC desktop (groupe `known`)

Les PC sont sous Linux Mint. La procédure ci-dessous s'applique après l'installation
minimale de base via DVD Ubuntu/Mint.

Les PC sont provisionnés par Ansible [^GG1].

[^GG1]: Les « playbooks » Ansible ont été vérifiés et exécutés avec
Ansible 6.1+ (paquet conda-forge « ansible », installé via pixi)_

# Rôles

Ensemble des rôles qui font tout le travail effectif. Dans une installation
normale, chaque rôle est exécuté. Il doit soit installer ce dont il s'occupe,
soit le supprimer si le PC n'en a pas besoin.

# Commandes

Voici une liste des commandes disponibles. Toutes sauf une s'exécutent
dans l'environnement [pixi](https://pixi.sh) du dépôt (`.pixi/`), sans avoir
besoin de l'activer soi-même.

Toutes les commandes ont une option «`--help`» qui offre une aide plus
détaillée que celle figurant ici.


## make venv

C'est cette commande qui ne s'exécute pas dans l'environnement pixi
d'Ansible, puisque c'est elle qui le crée (ou le met à jour).

Elle installe pixi lui-même si absent (`~/.pixi/bin/pixi`), puis crée ou
met à jour l'environnement du dépôt (`.pixi/`) à partir des dépendances
déclarées dans `pyproject.toml` (`[tool.pixi.dependencies]`) : Ansible et
le minimum de paquets pour l'exécution de tous les rôles définis.

***Note :** Si l'environnement existe déjà, il est mis à jour avec les
dépendances déclarées dans le manifeste. Pour ajouter une dépendance, éditer
`pyproject.toml` ou utiliser `pixi add <paquet>`.*

## install-and-update

C'est la commande principale pour exécuter les rôles. Elle dispose
de beaucoup d'options pour indiquer ce que vous voulez.

Le cas général est : « `install-and-update` » qui lance l'installation
ou la mise à jour de tous les nœuds de l'inventaire.

## make freebox-sync

Copie les adresses fixes de l'inventaire dans les baux DHCP statiques de la Freebox.
`make freebox-check` montre d'abord les différences. La mise en place est décrite dans la
[documentation du module](plugins/modules/README.md#freebox_dhcp_leasespy).

## make docs

Génère la documentation HTML dans `build/doc/` avec pandoc (page d'accueil :
`build/doc/index.html`). Les pages suivent l'arborescence du dépôt, et
[DOCS.md](DOCS.md) en est le sommaire.

`make docs-view` la génère, puis l'ouvre dans le navigateur par défaut.

Un nouveau README de rôle ou de plugin est pris en compte automatiquement, mais
doit être ajouté à `DOCS.md` : sinon, la commande s'arrête en erreur. Un lien
vers un fichier Markdown inexistant provoque aussi une erreur.

Le schéma du réseau est dessiné par le navigateur, avec la bibliothèque Mermaid
chargée depuis Internet.

### Publication sur GitHub Pages

La CI génère la documentation à chaque exécution, mais ne la publie que depuis
`main`, et seulement après ces deux réglages sur GitHub :

1. *Settings > Pages > Source* : « GitHub Actions » ;
2. *Settings > Secrets and variables > Actions > Variables* : créer
   `PUBLISH_PAGES` avec la valeur `true`.

Le site est public, comme le dépôt : ne rien écrire de privé dans la documentation.

# Configurations

## Ansible

La configuration d'Ansible est dans le fichier «`ansible.cfg`».

### `ansible_managed`

Texte à inclure en commentaire dans les fichiers gérés par Ansible pour
indiquer de ne pas les modifier sous peine de perdre les modifications lors
de la prochaine exécution de Ansible.

Ce texte doit <span style="color :red ;">**impérativement**</span> être sur
une seule ligne.

Ce texte n'est pas présent dans les fichiers gérés par Ansible qui ne supportent
pas les commentaires.

### `inventory`

Indique l'inventaire à prendre, et ce, sans avoir à le préciser à
chaque exécution.

### `nocows`

Si l'exécutable «`cowsay`» [^COWS1] est présent Ansible affiche des vaches à
tout bout de champ. Ceci le désactive et rend le texte plus lisible...

[^COWS1]: Ce qui, normalement, ne devrait pas être le cas.


### `pipelining`

Essaie de minimiser les connexions SSH.

### `remote_user`

Utilisateur avec lequel on se connecte sur les nœuds (avant de devenir root).

### `strategy`

Stratégie de parallélisme pour Ansible lorsqu'on demande plus d'une machine

### `unparsed_is_failed`

Impérativement laisser ce paramètre à « vrai » de manière à sortir en erreur
à la moindre incohérence ou erreur dans la récupération de l'inventaire.


## Configuration des outils

### `pyproject.toml`

Configuration de ruff (formatage et vérification Python) et de l'environnement
[pixi](https://pixi.sh) du dépôt (`[tool.pixi.dependencies]` : Ansible et les
paquets requis pour l'exécution de tous les rôles définis).


# Procédure d'installation

## Création de l’environnement virtuel python (pixi)

La création de l’environnement pixi avec Ansible installé à l’intérieur
s’effectue avec la cible Makefile `venv` :

```
make venv
```

## Lancer l’installation

```bash
install-and-update machine
```

ou

```bash
sudo install-and-update machine
```

Où, `machine` est le nom de la machine :

* _gandalf_ (PC)
* _saroumane_ (PC)
* ...
* _known_ (tous les noms connus)

`install-and-update` active l'environnement python qui contient ansible et lance
le playbook `install.yaml`

Si le script n'est pas lancé en tant que root (c.-à-d. sans `sudo`), le mot de
passe  pour devenir `root` sur la machine distante sera demandé. Si plusieurs
machines sont à mettre à jour, le mot de passe devra être le même.

# Règles d'écriture

## Extensions

  * Les extensions des fichiers yaml sont : « `.yml` ».
  * Toutes les extensions sont en minuscules

## Fichiers modèles (templates)

Tous les fichiers étant dans les répertoires « templates » étant des
fichiers Jinja2, l'extension « `.j2`» (ou autre extension pour Jinja)
est déconseillée, l'extension du fichier donnant le format principal du
fichier.

Ailleurs, une extension « `.j2` » **peut** être utilisée pour signaler
que c'est un modèle.

## meta/main.yml

Chaque rôle a un fichier « `meta/main.yml` » qui décrit le rôle et ses
dépendances.

## Rôles et tâches

### mode

On préfèrera la version chaîne de caractères pour les modes des fichiers et
répertoires :

  * `mode: 02755` ⇒ *Non* (numérique interprété par Yaml)
  * `mode: "2755"` ⇒ *Non* (numérique interprété par Ansible)
  * `mode: u=rwx,g=rxs,o=rx` ⇒ **Oui**

# Auteur

Marcel Spock <mrspock@cardolan.net>\
PBMou

PBMou est un jeu de mots entre deux langues : « PB » pour « Poilbarbe », et
« Mou », traduction française de « Soft ». On y lit donc « PBSoft » à moitié traduit.

# Licence

Copyright © 2021-2026 Marcel Spock

PBAnsible est un logiciel libre, distribué sous licence
[GNU GPL version 3](https://www.gnu.org/licenses/gpl-3.0.html) ou, à votre choix,
toute version ultérieure (`GPL-3.0-or-later`). Il est fourni sans aucune garantie.
Le texte complet est dans le fichier `LICENSE`.

Certains fichiers dérivent d'autres projets et conservent leurs mentions
d'origine : `plugins/modules/apache2_site.py` et `plugins/modules/apt_key_file.py`
(Ansible, GPL v3+), `roles/networking/templates/hosts.j2` (Avahi, LGPL).
