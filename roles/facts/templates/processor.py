#!/usr/bin/env python3
# {{ansible_managed }}

"""
Script used as an Ansible fact provider in order to have information about
the processor not already provided by Ansible.
"""

import json
import sys


def convert_value(value: str, kind: str):
    """
    Retourne une valeur du type demandé
    """
    if kind == "list":
        return value.split()
    if kind == "str":
        return value
    if kind == "int":
        return int(value)
    if kind == "float":
        return float(value)
    if kind == "bool":
        return value.lower() in ("true", "yes", "1")
    raise ValueError("Unknown value type {}".format(kind))


def get_proc_info():
    # Key = field name as in /proc/cpuinfo
    # Value = field name / data kind
    wanted = {
        "flags": ["flags", "list"],
        "vmx flags": ["vmx_flags", "list"],
        "bugs": ["bugs", "list"],
        "cpu MHz": ["cpu_mhz", "float"],
        "bogomips": ["bogomips", "float"],
    }
    result = {}
    with open("/proc/cpuinfo") as f:
        for line in f:
            fields = line.strip().split(":", maxsplit=1)
            if len(fields) != 2:
                continue
            field_name = fields[0].strip()
            value = fields[1].strip()
            if field_name == "processor" and value != "0":
                break
            if field_name in wanted:
                actual_name, field_type = wanted[field_name]
                result[actual_name] = convert_value(value, field_type)
    return result


def main():
    try:
        print(json.dumps(get_proc_info(), indent=2))
    except Exception as e:
        print(
            "Error getting processor info: {}".format(e),
            file=sys.stderr,
        )
        print("{}")
        exit(1)


if __name__ == "__main__":
    main()
