"""
Helpers to simplify writing states depending on a condition.
For example,
    “condition | ternary('present', 'absent')” is written as
    “condition | present_absent”.
"""


def _bool(value: bool | str) -> bool:
    if isinstance(value, str):
        return value.lower() == "true"
    return bool(value)


def set_absent(feature_present: bool | str, what_is_set: str = "present"):
    """
    State to set or remove something depending on a feature.

    :param feature_present: True if the object must be set.
        False if the object must be removed.
    :param what_is_set: State to use when it is set.
    :return: Keyword for state “what_is_set”/“absent.”
    """
    return what_is_set if _bool(feature_present) else "absent"


def present_absent(feature_present: bool) -> str:
    """
    State to install or remove something depending on a feature.

    :param feature_present: True if the object must be present.
    :return: Keyword for state present/absent.
    """
    return set_absent(feature_present)


def link_absent(feature_present: bool) -> str:
    """
    State to create or remove symlink depending on a feature.

    :param feature_present: True if the feature is present, and the link must be
        created.
    :return: Keyword for apt state link/absent.
    """
    return set_absent(feature_present, "link")


def file_absent(feature_present: bool) -> str:
    """
    State to set up or remove a file depending on a feature.

    :param feature_present: True if the feature is present, and the file is updated.
        False if the feature is absent, and the file is removed.
    :return: Keyword for state file/absent.
    """
    return set_absent(feature_present, "file")


def directory_absent(feature_present: bool) -> str:
    """
    State to create or remove a directory depending on a feature.

    :param feature_present: True if feature is present and directory must be
        created:
    :return: Keyword for state directory/absent.
    """
    return set_absent(feature_present, "directory")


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
            "set_absent": set_absent,
            "file_absent": file_absent,
            "directory_absent": directory_absent,
            "link_absent": link_absent,
            "present_absent": present_absent,
        }
        return filters
