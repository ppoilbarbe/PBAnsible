"""
SQL helpers to define/setup databases
"""

import re


def sql_name(name: str, add_default_table: bool = False) -> str:
    """
    Formats a name to be compatible

    :param name: Name to format.
    :param add_default_table: Whether to add the default table name or not.
    :return: The formatted name.
    """
    result = []
    has_table_separator = False
    for field in re.split(r"([@.])", name):
        field = re.sub(r"^'(.*)'$", "\1", field)
        field = re.sub(r'^"(.*)"$', "\1", field)
        if re.fullmatch(r"\w+", field) or field == "*" or any(c in field for c in "@."):
            has_table_separator = has_table_separator or field == "."
            result.append(field)
        elif '"' in field:
            result.append("'" + field + "'")
        else:
            result.append('"' + field + '"')
    if add_default_table and not has_table_separator:
        result.append(".*")
    return "".join(result)


def sql_table_names(
    databases: str | list[str], tables: str | list[str] | None = None
) -> list[str]:
    """
    Build SQL database/table names from a list of databases, and a list of tables
    (all combinations).

    :param databases: list of databases or single database names.
    :param tables: list of tables or single database name (or None).
        If None, or name is “” or list is empty, all tables are taken
        (“.*” in SQL).
    :return: Result of combinations.
    """
    if not isinstance(tables, (list, tuple)):
        tables = ["*"] if tables is None or tables == "" else [str(tables)]
    if len(tables) == 0:
        tables = ["*"]
    if not isinstance(databases, (list, tuple)):
        databases = [str(databases)]
    return sorted(
        [
            sql_name(x + "." + y, add_default_table=True)
            for x in databases
            for y in tables
        ]
    )


def sql_user_name(user: str, host: str) -> str:
    """Combine user and host to create an SQL name."""
    return sql_name(user + "@" + host)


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
            "sql_name": sql_name,
            "sql_table_names": sql_table_names,
            "sql_user_name": sql_user_name,
        }
        return filters
