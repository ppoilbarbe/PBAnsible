# Filtres Jinja2 personnalisés

## states.py — États conditionnels

Simplifient l'écriture des états `present`/`absent` selon un booléen.

| Filtre             | Usage          | Retour               |                                             |
| ------------------ | -------------- | -------------------- | ------------------------------------------- |
| `present_absent`   | `has_nfs \     | present_absent`      | `"present"` ou `"absent"`                   |
| `link_absent`      | `item.wanted \ | link_absent`         | `"link"` ou `"absent"`                      |
| `file_absent`      | `has_config \  | file_absent`         | `"file"` ou `"absent"`                      |
| `directory_absent` | `has_dir \     | directory_absent`    | `"directory"` ou `"absent"`                 |
| `set_absent`       | `cond \        | set_absent('touch')` | `"touch"` ou `"absent"` (état personnalisé) |

## variables.py — Extraction et test de variables

| Filtre         | Usage   | Description                         |                                                           |
| -------------- | ------- | ----------------------------------- | --------------------------------------------------------- |
| `extract_vars` | `vars \ | extract_vars(['has_.*', 'app_.*'])` | Filtre les variables par regex (exclut les mots de passe) |
| `is_dict`      | `val \  | is_dict`                            | Vrai si la valeur est un dictionnaire                     |
| `is_list`      | `val \  | is_list`                            | Vrai si la valeur est une liste                           |
| `is_string`    | `val \  | is_string`                          | Vrai si la valeur est une chaîne                          |

## string_helpers.py — Manipulation de chaînes

| Filtre                 | Usage                                 | Description                                   |                                                        |
| ---------------------- | ------------------------------------- | --------------------------------------------- | ------------------------------------------------------ |
| `full_match_array`     | `name \                               | full_match_array(['has_.*'])`                 | Vrai si la chaîne correspond à l'un des patterns       |
| `date_info`            | `null \                               | date_info`                                    | Convertit une date en dict (comme `ansible_date_time`) |
| `choose_serial_number` | `wanted \                             | choose_serial_number(ansible_product_serial)` | Choisit un numéro de série (gère les BIOS incomplets)  |
| `on_off`               | `is_enabled \                         | on_off`                                       | Convertit un booléen en `"on"` / `"off"`               |
| `cron_header`          | `"Sauvegarde" \                       | cron_header`                                  | Génère l'en-tête standard d'un fichier cron            |
| `cron_columns`         | `['0','3','*','*','*','root','cmd'] \ | cron_columns`                                 | Formate les colonnes d'une entrée cron                 |

## more_loops.py — Boucles avancées

| Filtre           | Usage       | Description                                                         |                                                                            |
| ---------------- | ----------- | ------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| `multi_zip_dict` | `packages \ | multi_zip_dict(attributes=['wanted','name','aliases'], unknown=[])` | ZIP de plusieurs champs d'une liste de dicts, avec extension du plus court |
| `append_all`     | `list \     | append_all('.conf')`                                                | Ajoute une chaîne à tous les éléments d'une liste                          |

## versions.py — Tri sémantique de versions

| Filtre                   | Usage   | Description             |                                                                |
| ------------------------ | ------- | ----------------------- | -------------------------------------------------------------- |
| `name_with_version_sort` | `list \ | name_with_version_sort` | Trie une liste de chaînes contenant des versions numériquement |
| `latest_version`         | `list \ | latest_version`         | Retourne la version la plus récente d'une liste                |

## file_contents.py — Contenu de fichiers

| Filtre               | Usage            | Description              |                                                       |
| -------------------- | ---------------- | ------------------------ | ----------------------------------------------------- |
| `quota_file_content` | `quota_data \    | quota_file_content`      | Génère le contenu d'un fichier de quotas              |
| `file_content`       | `'/etc/file' \   | file_content`            | Lit un fichier, supprime lignes vides et commentaires |
| `file_must_match`    | `'/etc/file' \   | file_must_match(wanted)` | Retourne le contenu si identique au voulu, sinon `""` |
| `reformat_fstab`     | `slurp_content \ | reformat_fstab`          | Reformate `/etc/fstab` avec colonnes alignées         |

## printer_helper.py — Gestion des imprimantes

| Filtre                           | Usage         | Description                                      |                                                       |
| -------------------------------- | ------------- | ------------------------------------------------ | ----------------------------------------------------- |
| `lpadmin_options`                | `opts_dict \  | lpadmin_options`                                 | Convertit un dict d'options en arguments `lpadmin -o` |
| `installed_printer_is_different` | `to_install \ | installed_printer_is_different(opts, installed)` | Compare la config souhaitée à l'imprimante installée  |

## errors.py — Gestion des erreurs dans Jinja2

| Filtre            | Usage        | Description        |                                               |
| ----------------- | ------------ | ------------------ | --------------------------------------------- |
| `raise_exception` | `"message" \ | raise_exception`   | Lève une exception `AnsibleRuntimeError`      |
| `assert`          | `condition \ | assert("message")` | Lève une exception si la condition est fausse |

## sql_tools.py — Noms SQL

| Filtre            | Usage        | Description              |                                               |
| ----------------- | ------------ | ------------------------ | --------------------------------------------- |
| `sql_name`        | `"ma base" \ | sql_name`                | Formate un nom SQL (guillemets si nécessaire) |
| `sql_table_names` | `dbs \       | sql_table_names(tables)` | Toutes les combinaisons base.table            |
| `sql_user_name`   | `user \      | sql_user_name(host)`     | Formate `user@host` en nom SQL                |
