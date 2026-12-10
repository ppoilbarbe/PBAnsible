# Rôle : general

Installation et configuration des paquets courants : paquets deb, applications
Flatpak, impression (CUPS / TurboPrint), VueScan, paramètres sysctl.

Le rôle fonctionne dans les deux sens : ce qui est activé est installé, **ce qui
est désactivé est désinstallé** (paquets deb avec purge de leur configuration).

## Activation par fonctionnalité

| Variable                | Défaut  | Description                                                               |
| ----------------------- | ------- | ------------------------------------------------------------------------- |
| `has_development`       | `false` | Outils de développement (deb) : autoconf, autogen, git, gitg, make, meld… |
| `has_wol`               | `false` | Installe `wakeonlan` (défaut défini par le rôle `networking`)             |
| `has_cups_browsing`     | `false` | Installe `cups-browsed` (découverte réseau CUPS)                          |
| `has_turboprint`        | `false` | Installe TurboPrint et sa configuration                                   |
| `has_sysctl_watches`    | `false` | `fs.inotify.max_user_watches` = 524288 (utile à PyCharm)                  |
| `has_lowest_swappiness` | `true`  | `vm.swappiness` = 0                                                       |
| `vuescan_package`       | `""`    | Fichier `.deb` VueScan à installer ; `""` : dernière version du NAS       |
| `turboprint_package`    | `""`    | Fichier `.deb` TurboPrint à installer ; `""` : dernière version du NAS    |

## Applications (préfixe `app_`)

Chaque application est contrôlée par un booléen `app_<nom>`, `false` par défaut,
à activer dans l'inventaire (`host_vars` ou `group_vars`). Exemples :

| Variable      | Application                                     |
| ------------- | ----------------------------------------------- |
| `app_geeqie`  | Geeqie (Flatpak)                                |
| `app_gimp`    | GIMP (Flatpak)                                  |
| `app_vlc`     | VLC (Flatpak) et ffmpeg (deb)                   |
| `app_pycharm` | PyCharm Community (Flatpak)                     |
| `app_mkv`     | HandBrake (Flatpak), MKVToolNix et ffmpeg (deb) |
| `app_geany`   | Geany (deb)                                     |
| `app_keepass` | KeePassXC (deb, dépôt PPA dédié)                |
| `app_vuescan` | VueScan (deb servi par le NAS)                  |

Voir `defaults/main.yml` pour la liste complète (`app_*`, `deb_packages` et
`flatpak_packages`). Quelques paquets sont toujours installés : apt-file, gparted,
gprename, qpdf, zip, unzip et Flatseal (Flatpak).

## Applications Flatpak

Chaque application est installée depuis Flathub et reçoit une commande dans
`/usr/local/bin`, nommée d'après la fin de son identifiant en minuscules
(ex : `org.videolan.VLC` → `vlc`).

Attributs des éléments de `flatpak_packages` :

| Attribut       | Description                                                         |
| -------------- | ------------------------------------------------------------------- |
| `name`         | Identifiant Flathub                                                 |
| `wanted`       | Installe (`true`) ou désinstalle (`false`) l'application            |
| `aliases`      | Noms de commande supplémentaires (liste)                            |
| `old_aliases`  | Anciens alias à supprimer (liste)                                   |
| `communicates` | Autorise à lancer d'autres programmes (`flatpak-spawn`, `xdg-open`) |
| `sdk`          | Extension sans commande associée dans `/usr/local/bin`              |

## NAS HTTP (`nas_http_base`)

Les binaires trop volumineux pour git (VueScan, TurboPrint) sont servis via
un serveur HTTP sur le NAS (`nas_http_base`, défini dans `group_vars/known.yml`).

Structure attendue sur le NAS :

```
<nas_http_base>/
├── VueScan/
│   ├── vuescan_9.8.60.0-0_amd64.deb   ← une ou plusieurs versions
│   └── vuescanrc                      ← configuration (peut contenir une licence)
└── TurboPrint/
    ├── turboprint_2.56-1_amd64.deb    ← une ou plusieurs versions
    └── turboprint-config.tar.gz       ← archive de /etc/turboprint/
```

La dernière version est recherchée dans la liste des fichiers affichée par le
serveur HTTP : l'indexation des répertoires doit être active (Apache :
`Options +Indexes`). Elle est inutile si le nom du fichier est fixé par
`vuescan_package` ou `turboprint_package`.

Pour créer l'archive de configuration TurboPrint sur le NAS :

```bash
tar -czf turboprint-config.tar.gz -C /etc/turboprint .
```

## Tags

| Tag          | Contenu                                          |
| ------------ | ------------------------------------------------ |
| `packages`   | Tout le rôle                                     |
| `prepare`    | Répertoire `/root/.gnupg`                        |
| `flatpak`    | Dépôt Flathub, applications, commandes et alias  |
| `deb`        | Paquets deb et dépôt KeePassXC                   |
| `printing`   | TurboPrint et `cups-browsed`                     |
| `turboprint` | TurboPrint uniquement                            |
| `vuescan`    | VueScan et sa configuration                      |
| `sysctl`     | Paramètres noyau (`/etc/sysctl.d/50-local.conf`) |

Exemple : `./install-and-update gandalf -t vuescan`

## Dépendances

- Rôle `networking` (déclaré dans `meta/main.yml`), qui permet notamment de
  résoudre le nom `linux` du NAS.
- `ubuntu_codename` et `nas_http_base`, définis dans `group_vars/known.yml`.
