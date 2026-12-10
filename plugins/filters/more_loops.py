"""
Jinja filters which extends looping
"""

import itertools
from typing import Any

# noinspection PyPackageRequirements
from ansible.errors import AnsibleFilterError

# noinspection PyPackageRequirements
from ansible.module_utils.common.text.converters import to_native


def multi_zip_dict(
    data: dict | list,
    attributes: list[str] = None,
    circular: bool = False,
    unknown: list | None = None,
) -> list[any]:
    """
    Creates a combination of all fields specified with extending each field
    to the longest one:

        a=dict(
           one: [0,1,2,3,4],
           two: "name",
           three: ["a","b"]
        multi_zip_dict(a, attributes=["one", "three", "two"])
        -->
            (0, "a", "name"),
            (1, "b", "name"),
            (2, "b", "name"),
            (3, "b", "name"),
            (4, "b", "name"),
        multi_zip_dict(a, attributes=["one", "three", "two"], circular=True)
        -->
            (0, "a", "name"),
            (1, "b", "name"),
            (2, "a", "name"),
            (3, "b", "name"),
            (4, "a", "name"),
        multi_zip_dict(a, attributes=["one", "three", "four"], unknown=["c", "c"])
        -->
            (0, "a", "c"),
            (0, "a", "d"),
            (1, "b", "c"),
            (1, "b", "d"),
            (2, "a", "c"),
            (2, "a", "d"),
            (3, "b", "c"),
            (3, "b", "d"),
            (4, "a", "c"),
            (4, "a", "d"),
        multi_zip_dict(a, attributes=["one", "three", "four"], unknown=[])
        -> []

    :param data: the dictionary to extract fields from, or a list of dictionaries
        with the same fields.
    :param attributes: name of the attributes to extract
    :param circular: if the list is too short, the latest element is copied to
        get the right length. If this parameter is true, values are taken in a
        round-robin fashion.
    :param unknown: if none and a field does not exist, it raises an exception.
        else the field value is taken from this parameter.
    :return: a zip of all extended fields.
    """

    def field_size(x: Any) -> int:
        """
        The size of the element

          - len(x) if x is a list.
          - 0 if x is None.
          - 1 otherwise.
        """
        if isinstance(x, (list, tuple)):
            return len(x)
        if x is None:
            return 0
        return 1

    # noinspection PyShadowingNames
    def extend(x, size, circular):
        """
        Extend a field to the desired size
        """
        if isinstance(x, (list, tuple)):
            if len(x) == size:
                return x
            if circular:
                buffer_size = len(x)
                return [x[i % buffer_size] for i in range(size)]
            return x + [x[-1]] * (size - len(x))
        return [x] * size

    def get_data(x, index):
        try:
            return x[index]
        except (KeyError, IndexError):
            if unknown is None:
                raise
            return unknown

    if attributes is None:
        return []
    if not isinstance(attributes, (list, tuple)):
        attributes = [attributes]

    if isinstance(data, dict):
        data = [data]
    try:
        result = []
        for item in data:
            fields = [get_data(item, x) for x in attributes]
            sizes = [field_size(x) for x in fields]
            if min(sizes) > 0:
                max_size = max(sizes)
                fields = [extend(x, max_size, circular) for x in fields]
                result.extend(list(zip(*fields)))
    except ValueError as e:
        raise AnsibleFilterError(
            f"Something happened, this was original exception: {to_native(e)}"
        )
    return result


def append_all(data: list, append: str | list, fillvalue: str = "") -> list:
    """
    Append strings to all element of list
    :param data: Data to append string to
    :param append: string to append to all elements.
        If list, element of list are appended to the same
        index of the data. If "append" is shorter than "data",
        filler is used.
    :return: Updated list
    """
    if isinstance(append, str):
        if fillvalue == "":
            fillvalue = append
        append = [append]
    return [
        x + y
        for x, y in itertools.zip_longest(
            data, append[0 : len(data)], fillvalue=fillvalue
        )
    ]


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
            "multi_zip_dict": multi_zip_dict,
            "append_all": append_all,
        }
        return filters
