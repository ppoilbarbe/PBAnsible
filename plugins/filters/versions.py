"""
Used to manipulate version numbers.
"""

import re


def normalize_num(match_object: re.Match) -> str:
    """
    Callback for "re.sub" to normalize version numbers.

    It converts each sequence of digits in a 10-digit sequence.
    So the order, when sorting is not [“1”,"10","2,"23","3"] but
    [“0000000001”,"0000000002,"0000000003","0000000010","0000000023"]

    :param match_object: The matching object to analyze.
    :return: Updated string.
    """
    return f"{int(match_object.group(0)):>010d}"


def version_key_sort(x: str) -> str:
    """
    Allow sorting strings containing v1.12.3 after v1.2.3.

    :param x: key to normalize.
    :return: normalized key.
    """
    return re.sub(r"\d+", normalize_num, x)


def name_with_version_sort(name_list: list[str]) -> list[str]:
    """
    Sorts a list of strings containing versions (or any number)
    according to the number values and not only the string themselves.

    :param name_list: list of strings to sort.
    :return: sorted strings.
    """
    return sorted(name_list, key=version_key_sort)


def latest_version(name_list: list[str]) -> str | None:
    """
    Sorts a list of strings containing versions (or any number)
    according to the number values and not only the string themselves.
    Then return the last one (the newest)

    :param name_list: list of strings to check.
    :return: None if list is empty.
        Otherwise, the last value got from `name_with_version_sort`.
    """
    if len(name_list) <= 0:
        return None
    return name_with_version_sort(name_list)[-1]


class FilterModule:
    """Ansible jinja2 filters"""

    # noinspection PyMethodMayBeStatic
    def filters(self) -> dict:
        """
        Register filters

        :return: A hash containing the filter name (key) and filter function (value)
        """
        filters = {
            "name_with_version_sort": name_with_version_sort,
            "latest_version": latest_version,
        }
        return filters
