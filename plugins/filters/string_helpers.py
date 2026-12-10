"""
Manipulates strings
"""

import datetime
import re
import time
from textwrap import dedent

# noinspection PyPackageRequirements
from ansible.errors import AnsibleFilterError


def full_match_array(
    to_match: str,
    regexes: str | list[str] = None,
    empty_matches: bool = False,
) -> bool:
    """
    Find if a string matches one of in a series of regexes.

    :param to_match: String to be compared to.
    :param regexes: re or list of re to match against.
        Example: [“has_.*”, “slurm_.*”]
    :param empty_matches: if regexes is an empty list,
        this is the returned value.
    """
    try:
        if regexes is None:
            # Like an empty list
            return empty_matches
        if not isinstance(regexes, (list, tuple)):
            regexes = [regexes]
        if len(regexes) == 0:
            return empty_matches
        for regex in regexes:
            if re.fullmatch(regex, to_match):
                return True
    except Exception as e:
        raise AnsibleFilterError(
            f"Error in matching expressions '{to_match}' over '{regexes}': {e}"
        )
    return False


def tz_infos(tz: datetime.tzinfo | datetime.timezone) -> tuple[str, str, str]:
    """returns the timezone as a string"""
    delta = tz.utcoffset(None)
    sign = "-" if delta.days < 0 else "+"
    delta = abs(delta).seconds // 60
    hours = delta // 60
    minutes = delta % 3600
    return tz.tzname(None), "", f"{sign}{hours:02d}:{minutes:02d}"


def date_info(
    date: None
    | str
    | int
    | float
    | datetime.datetime
    | list[None | str | int | float | datetime.datetime],
    utc: bool = False,
) -> dict | list[dict]:
    """
    Parses/interprets a date and returns a dictionary like ansible_date_time
    but corresponding to the given date.

    :param date: what to convert.
        If it is:

        - None, it is Now
        - a string, it is parsed as an ISO 8601 format (if it is empty, it is now).
        - an integer, this is considered as a timestamp.
        - float, this is considered as a timestamp with fractional seconds.
        - datetime, this is considered as a… datetime.
        - list, this is taken as a list of above possibilities, and a list
        of dict is returned.
    :param utc: if “true,” timestamps are as UTC, otherwise they are in localtime.
        If “true,” the strings are also considered as expressed in UTC timezone.
    """
    try:
        is_list = isinstance(date, (list, tuple))
        check = date if is_list else [date]
        result = []
        tz_utc = datetime.UTC
        tz = time.strftime("%Z")
        tz_dst = time.tzname[1]
        tz_offset = time.strftime("%z")
        for i, v in enumerate(check):
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                if utc:
                    value = datetime.datetime.utcfromtimestamp(v)
                    value_utc = value
                    tz, tz_dst, tz_offset = tz_infos(tz_utc)
                else:
                    value = datetime.datetime.fromtimestamp(v)
                    value_utc = value.astimezone(tz_utc)
            else:
                if v is None or v == "":
                    epoch_ts = time.time()
                    value = datetime.datetime.fromtimestamp(epoch_ts)
                    value_utc = datetime.datetime.utcfromtimestamp(epoch_ts)
                elif isinstance(v, datetime.datetime):
                    value = v
                    value_utc = value.astimezone(tz_utc)
                    if value.tzinfo is not None:
                        tz, tz_dst, tz_offset = tz_infos(value.tzinfo)
                elif isinstance(v, str):
                    value = datetime.datetime.fromisoformat(v)
                    # utc=True: string is interpreted as already in UTC timezone
                    value_utc = value if utc else value.astimezone(tz_utc)
                else:
                    raise AnsibleFilterError(
                        f"Invalid type {type(v)} for date (allowed is None, str, "
                        "int, float and datetime)"
                    )
                if utc:
                    value = value_utc
                    tz, tz_dst, tz_offset = tz_infos(tz_utc)
            item = dict(
                year=value.strftime("%Y"),
                month=value.strftime("%m"),
                weekday=value.strftime("%A"),
                weekday_number=value.strftime("%w"),
                weeknumber=value.strftime("%W"),
                day=value.strftime("%d"),
                hour=value.strftime("%H"),
                minute=value.strftime("%M"),
                second=value.strftime("%S"),
                epoch=value.strftime("%s"),
                epoch_int=str(int(value.strftime("%s"))),
                date=value.strftime("%Y-%m-%d"),
                time=value.strftime("%H:%M:%S"),
                iso8601_micro=value_utc.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                iso8601=value_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                iso8601_basic=value.strftime("%Y%m%dT%H%M%S%f"),
                iso8601_basic_short=value.strftime("%Y%m%dT%H%M%S"),
                tz=tz,
                tz_dst=tz_dst,
                tz_offset=tz_offset,
                date_time=value,
                date_time_utc=value_utc,
            )
            result.append(item)
    except Exception as e:
        raise AnsibleFilterError(f"Error converting dates for '{date}': {e}")
    return result if is_list else result[0]


# noinspection PyShadowingBuiltins
def choose_serial_number(
    wanted: str,
    ansible_original: str = "==not-set==",
    filter: str = r"System Serial Number|Not Specified|To Be Filled By O\.E\.M\.",
):
    """
    Find a serial number for the current node.
    Generally, it is taken from BIOS, but sometimes it has disappeared (when
    the BIOS was flashed to be upgraded) or has never been registered in ROM.

    :param wanted: expected serial number.
    :param ansible_original: he serial number determined by ansible.
    :param filter: the regex to filter to skip invalid serial numbers (from
        "ansible_original") as it can be something like “To be filled by O.E.M.”
    :raises AnsibleFilterError: If “ansible_original” is valid and different
        from “wanted” (badly declared serial number).
    :return:
        - None if there is no need to choose a serial number (wanted is None or empty),
          or ansible_original is equal to wanted
        - wanted if it can be chosen.
    """
    if wanted is None or wanted.strip() == "" or wanted == ansible_original:
        return None
    if re.fullmatch(filter, ansible_original, re.IGNORECASE):
        return wanted
    raise AnsibleFilterError(
        f"Serial number wanted is '{wanted}' while actual is '{ansible_original}'. "
        "Review your declarations"
    )


def on_off(
    state: str | bool,
    more_allowed: str | list[str] | None = None,
) -> str:
    """
    On/Off state for configuration files like Apache or proftpd

    :param state: A boolean being converted to “on” of “off” or a string “on” or “off”
    :param more_allowed: Other values accepted.
    :return: The converted string (“on” or “off”).
    """
    if isinstance(state, bool):
        return "on" if state else "off"
    result = str(state).lower()
    if result not in ("on", "off"):
        if more_allowed is None:
            raise AnsibleFilterError(
                f"State expected to be a boolean, 'on' or 'off', not '{state}'"
            )
        if not isinstance(more_allowed, (list, tuple)):
            more_allowed = [more_allowed]
        if state in more_allowed:
            return state
        if result in more_allowed:
            return result
        raise AnsibleFilterError(
            "State expected to be a boolean, or in [on, off, {}], not {}".format(
                ", ".join(more_allowed),
                state,
            )
        )

    return result


CRON_HELP = dedent(
    """\
    # .------------------ minute (0 - 59)
    # |   .-------------- hour (0 - 23)
    # |   |   .---------- day of month (1 - 31)
    # |   |   |   .------- month (1 - 12) OR jan,feb,mar,apr ...
    # |   |   |   |   .---- day of week (0 - 7) (Sunday=0 or 7) OR
    # |   |   |   |   |     (sun,mon,tue,wed,thu,fri,sat)
    # |   |   |   |   |
    # m   h  dom mon dow user command\
    """
)


def cron_header(
    content: str | list[str],
    mail: str = "mrspock@cardolan.net",
    shell: str = "/bin/sh",
    path: str = "/usr/local/sbin:/usr/local/bin:/sbin:/bin:/usr/sbin:/usr/bin",
    message: str | list[str] = "",
    with_help: bool = True,
    **kwargs,
) -> str:
    """
    A standard header for cron files.

    :param content: Little explanation on cron file content.
    :param mail: Address where to send output to.
    :param shell: The shell to use.
    :param path: The minimal path to use.
    :param message: Another message to show.
    :param with_help: Include help about cron fields.
    :param kwargs: Variables to set in the file.
    :return: Formatted text.
    """

    def split_message(msg):
        """Separates the lines of a message"""
        if isinstance(msg, str):
            return msg.splitlines()
        result = []
        for line in msg:
            result.extend(str(line).splitlines())
        return result

    env_vars = dict(
        MAILTO=mail,
        SHELL=shell,
        PATH=path,
    )
    env_vars.update(kwargs)
    content = "#\n" + "".join([f"# {x}\n" for x in split_message(content)]) + "#"
    if message == "":
        message = "\n"
    else:
        message = (
            "\n#\n" + "".join([f"# {x}\n" for x in split_message(message)]) + "#\n"
        )
    cron_help = CRON_HELP if with_help else ""
    variables = "".join([f'\n{k}="{v}"' for k, v in env_vars.items()])
    return "".join([content, variables, message, cron_help]).strip()


def cron_columns(values: list[str], with_help: bool = False) -> str:
    """
    Format cron columns.

    :param values: fields of the cron (Minutes, hours … command).
    :param with_help: Whether to prepend the help on cron fields or not.
    :return: formatted text (maybe multiline if `with_help` is true).
    """
    sizes = [3, 3, 3, 3, 3, 4]
    result = CRON_HELP if with_help else ""
    for i, n in enumerate(values):
        try:
            size = sizes[i]
        except IndexError:
            size = 1
        txt = str(n)
        first = last = 0
        if len(txt) < size:
            first = (size - len(txt)) // 2
            last = size - len(txt) - first
            assert first >= 0
            assert last >= 0
        result += " " + (" " * first) + txt + (" " * last)
    return result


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
            "full_match_array": full_match_array,
            "date_info": date_info,
            "choose_serial_number": choose_serial_number,
            "on_off": on_off,
            "cron_header": cron_header,
            "cron_columns": cron_columns,
        }
        return filters
