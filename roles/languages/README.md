# Rôle : languages

Gestion des paquets de langues et de la locale système. Installe les
langues souhaitées et supprime les autres.

## Activation

| Variable                  | Défaut  | Description                   |
| ------------------------- | ------- | ----------------------------- |
| `has_language_management` | `false` | Active la gestion des langues |

## Variables de configuration

| Variable                  | Défaut                 | Description                                     |
| ------------------------- | ---------------------- | ----------------------------------------------- |
| `languages_system_locale` | `fr_FR.UTF-8`          | Locale système (ou `null` pour ne pas modifier) |
| `languages_wanted`        | `[fr, ru]`             | Langues à installer                             |
| `languages_to_remove`     | `[de, es, it, pt, zh]` | Langues à désinstaller                          |
