"""
Helpers for manipulating/extracting variable values
"""

import re
from typing import Any

# noinspection PyPackageRequirements
from ansible.errors import AnsibleFilterError


def extract_vars(
    variables: dict, templates: list[str] | None, ignore: list[str] | None = None
) -> dict[str, Any]:
    """
    Do a report about variables

    :param variables: what to check.
    :param templates: Regular expressions to know witch variables to print.
        Each RE must match the full name.
        Example: ["has_.*", "slurm_.*"]
    :param ignore: Regular expressions to know witch variables to ignore.
        If not given, [".*password.*"] is taken.
        It has precedence over `templates`.
    """
    result = {}
    if ignore is None:
        ignore = [".*password.*"]
    expression_list = templates
    try:
        ok_re = re.compile(
            r"(?:" + ")|(?:".join(expression_list) + ")", flags=re.IGNORECASE
        )
        expression_list = ignore
        ignore_re = re.compile(
            r"(?:" + ")|(?:".join(expression_list) + ")", flags=re.IGNORECASE
        )
    except Exception as e:
        raise AnsibleFilterError(
            'Error in matching expressions "{}": {}'.format(
                '", "'.join(expression_list),
                e,
            )
        )

    for key, value in sorted(variables.items()):
        if ok_re.fullmatch(key) and not ignore_re.match(key):
            # result.append("{:<25s} : {}".format(key, value))
            result[key] = value
    return result


def is_dict(value: Any) -> bool:
    """
    Check if a variable is a dictionary
    """
    return isinstance(value, dict)


def is_list(value: Any) -> bool:
    """
    Check if a variable is a list (or tuple)
    """
    return isinstance(value, (list, tuple))


def is_string(value: Any) -> bool:
    """
    Check if a variable is a string
    """
    return isinstance(value, str)


class FilterModule:
    """Ansible jinja2 filters"""

    # noinspection PyMethodMayBeStatic
    def filters(
        self,
    ) -> dict:
        """
        Register filters

        :return: A hash containing the filter name (key) and filter function (value)
        """
        filters = {
            "extract_vars": extract_vars,
            "is_dict": is_dict,
            "is_list": is_list,
            "is_string": is_string,
        }
        return filters
