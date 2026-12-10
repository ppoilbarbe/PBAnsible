# Rôle : tmp_dir

Monte `/tmp` sur un disque RAM (tmpfs) pour améliorer les performances
et réduire l'usure des SSD.

## Activation

| Variable         | Défaut  | Description                                          |
| ---------------- | ------- | ---------------------------------------------------- |
| `has_tmp_in_ram` | `false` | Monte `/tmp` en RAM                                  |
| `tmp_ram_size`   | `500M`  | Taille du disque RAM (syntaxe noyau : `500M`, `1G`…) |
