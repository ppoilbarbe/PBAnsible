#!/bin/bash
# {{ ansible_managed }}

# This script is a flatpak wrapper for the "run" subcommand
# just link it with your application name and it will find it
# and run it with the appropriate name (with flatpak run)

# You can define an alias for application name.
# For example pycharm-community is the application name, but you prefer pycharm
# So create a link «pycharm» to «pycharm-community» which is itself a link
# to the flatpak wrapper (this file).

SCRIPT_FILE="$(basename "$(realpath "$0")")"
ALIAS_NAME="$(basename "$0")"
APP_NAME="$(basename "$(readlink "$0")")"
if [[ "$ALIAS_NAME" == "$SCRIPT_FILE" ]]; then
    echo "$0 est un script chapeau pour flatpak, il ne peut être appelé" 1>&2
    echo "directement. Créez un lien vers ce script, le nom du lien" 1>&2
    echo "étant le nom de l'application flatpak à lancer." 1>&2
    exit 1
fi
if [[ "$APP_NAME" == "$SCRIPT_FILE" || -z "$APP_NAME" ]]; then
    APP_NAME="$ALIAS_NAME"
fi

function find_app() {
  flatpak list --app --columns=application:f,installation:f | \
  tail --lines=+1 | \
  awk -v app_name_orig="${1,,[a-z]}" '
    { name = tolower($1) ;
      size = split(name, fields, ".") ;

      if (app_name == fields[size] || app_name == name) install[$2] = $1 ;
    }

    BEGIN {
      app_name = tolower(app_name_orig)
    }
    END {
        # Priority to user installation over system one
        if (install["user"] != "")
          print "--user " install["user"]
        else
          if (install["system"] != "")
            print "--system " install["system"] ;
    }
    '
}

FLATPAK_APP="$(find_app "$APP_NAME")"

if [[ -z "$FLATPAK_APP" ]]
then
  echo "Application flatpak $APP_NAME not found" 1>&2
  exit 1
fi

# Actual launch
# shellcheck disable=SC2086
flatpak run $FLATPAK_APP "$@"
