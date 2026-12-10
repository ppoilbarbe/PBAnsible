#!/usr/bin/env python3
# {{ansible_managed }}

"""
Script used as an Ansible fact provider in order to have information on
installed printers.
"""

import json
import re
import shlex
import sys
from subprocess import run
from typing import Any, Dict


def convert_value(value: str):
    """
    Retourne une valeur d'un type python de base déterminé à partir de la valeur
    """
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    # if value == "none":
    #     return None
    if re.fullmatch(r"[-+]?\d+(.\d*)?(e[-+]?\d+)?", value):
        if "." in value or "e" in value:
            return float(value)
        return int(value)
    return value


def run_command(*args, one_line_result=False):
    """
    Lance une commande et récupère le résultat en tant que tableau
    de lignes (sans les fins de lignes) en minuscules de manière à
    normaliser. De toutes manières les commandes ne sont pas sensibles
    à la casse.
    """
    result = [
        x.strip()
        for x in run(args, capture_output=True, check=True, encoding="utf-8")
        .stdout.lower()
        .splitlines()
    ]
    if not one_line_result:
        return result
    return "" if len(result) == 0 else result[0]


def lpstat(*args, one_line_result=False):
    """
    Récupère les informations d'état de l'imprimante ou des imprimantes
    """
    return run_command(
        "lpstat", "-h", "localhost", *args, one_line_result=one_line_result
    )


def lpoptions(printer, default_one: bool = False) -> Dict[str, Any]:
    """
    Récupère les informations sur les options de l'imprimante
    """
    result = dict()
    for option in sorted(
        shlex.split(run_command("lpoptions", "-E", "-p", printer, one_line_result=True))
        + ["printer-is-default={}".format(default_one)]
    ):
        if "=" not in option:
            name, value = option, ""
        else:
            name, value = option.split("=", maxsplit=1)
        result[name.strip()] = convert_value(value.strip())
    result["printer-state"] = "unknown"
    if "printer-state" in result:
        for state, name in ((3, "idle"), (4, "printing"), (5, "disabled")):
            if result["printer-state"] == state:
                result["printer-state"] = name
                break

    result["ppd_options"] = {}
    # Analyzes the PPD options reported by lpoptions, one per line.
    # Format is:
    # OptionName/User text: value1 value2 value3…
    # Where “User text” is what is shown for the option in printer dialogs
    #       valueX: are all the possible values, the current one has a star
    #              ("*") prepended.
    for line in sorted(run_command("lpoptions", "-E", "-p", printer, "-l")):
        opt_name, opt_values = line.split(":", maxsplit=1)
        # Remove the user text and keep only the option name
        if "/" in opt_name:
            opt_name, _ = opt_name.split("/", maxsplit=1)
        opt_value = "unknown"
        for opt in [x.strip() for x in opt_values.split()]:
            if opt[0] == "*":
                opt_value = convert_value(opt[1:])
                break
        result["ppd_options"][opt_name.strip()] = opt_value
    return result


def default_printer() -> str:
    """
    Retourne le nom de l'imprimante par défaut du système
    """
    return lpstat("-d", one_line_result=True).split()[-1]


def get_printers() -> Dict[str, dict]:
    """
    Renvoie un dictionnaire dont les clefs sont les noms des imprimantes
    et les valeurs les descriptions des paramètres/options de l'imprimante.
    """
    result = {}
    default = default_printer()
    lines = []
    # lpstat lines may continue on next line if they end with hyphen
    for line in lpstat("-a"):
        if len(lines) > 0 and lines[-1].endswith("-"):
            lines[-1] += " " + line
        elif line != "":
            lines.append(line)
    for printer_name in [line.split()[0].strip() for line in lines]:
        result[printer_name] = lpoptions(
            printer_name,
            default_one=printer_name == default,
        )
    return result


def main():
    try:
        print(json.dumps(get_printers(), indent=2))
    except Exception as e:
        print(
            "Error getting printers: {}\nAssume that there is no printer".format(e),
            file=sys.stderr,
        )
        print("{}")


if __name__ == "__main__":
    main()
