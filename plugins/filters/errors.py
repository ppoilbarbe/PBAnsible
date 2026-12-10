"""
Adds the ability to raise exceptions from inside jinja template
"""

# noinspection PyPackageRequirements
from ansible.errors import AnsibleRuntimeError


def raise_exception(message: str):
    """
    Used to raise an exception right in template or yaml.

    Parameters
    ----------
    message
        what to print.
    """
    raise AnsibleRuntimeError(message)


def jinja_assert(condition: bool, message: str):
    """
    Like the python asserts, it raises an exception if the condition is not met.

    Parameters
    ----------
    condition
        the test to check. If false, the exception is raised.
    message
        what to print.

    Returns
    -------
    """
    if not condition:
        raise AnsibleRuntimeError(message)
    return True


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
            "raise_exception": raise_exception,
            "assert": jinja_assert,
        }
        return filters
