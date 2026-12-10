"""
Helps defining printers
"""

# noinspection PyPackageRequirements
from ansible.errors import AnsibleFilterError


def lpadmin_options(options: dict) -> list[str]:
    """
    Generates lpadmin -o options from dict

    :param options: the key is the option name, the value is the option value.
    :return: the list of options suitable for “lpadmin.”
    """
    result = []
    for key, value in options.items():
        result.extend(["-o", f"{key}={value}"])
    return result


def installed_printer_is_different(
    to_install: dict,
    options: dict,
    installed: dict,
) -> bool:
    """
    Check if the installed printer has different parameters to implement
    the idempotence.

    Note: It is tied to the way the printers are defined in the “printing” role.

    :param to_install: The printer definition to install.
    :param options: The options for the printer to install.
    :param installed: The installed printer definition.
    :return: True if different.
    """
    # Fields to check in general parameters.
    # The first one is the one in configuration.
    # The second one is the one found by lpadmin.
    fields = (
        ("uri", "device-uri"),
        ("description", "printer-info"),
        ("location", "printer-location"),
        ("shared", "printer-is-shared"),
    )
    try:
        for config_field, lp_field in fields:
            wanted = to_install[config_field]
            if isinstance(wanted, str):
                wanted = wanted.lower()
            if wanted != installed[lp_field]:
                return True
    except KeyError:
        return True
    installed_opts = installed["ppd_options"]
    for option, option_value in options.items():
        low_option = option.lower()
        if low_option.endswith("-default"):
            low_option = low_option[0:-8]
        low_value = str(option_value).lower()
        if low_option not in installed_opts:
            raise AnsibleFilterError(
                "Option '{}' for printer '{}' is unknown".format(
                    option, to_install["name"]
                )
            )
        if low_value != installed_opts[low_option].lower():
            return True
    return False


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
            "lpadmin_options": lpadmin_options,
            "installed_printer_is_different": installed_printer_is_different,
        }
        return filters
