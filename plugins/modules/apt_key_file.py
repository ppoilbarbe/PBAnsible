#!/usr/bin/python

# Copyright © 2021-2026 Marcel Spock
# Based on apt_key module.

# GNU General Public License v3.0+
# (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
See DOCUMENTATION for help
"""

import contextlib
import os.path

# FIXME: standardize into module_common
from traceback import format_exc

# noinspection PyPackageRequirements
from ansible.module_utils.basic import AnsibleModule

# noinspection PyPackageRequirements
from ansible.module_utils.common.text.converters import to_native

# noinspection PyPackageRequirements
from ansible.module_utils.urls import fetch_url

DOCUMENTATION = """
---
module: apt_key_file
author:
- Marcel Spock <mrspock@cardolan.net>
version_added: "2.13"
short_description: Add or remove apt keyring files
description:
    - Add or remove an I(apt) key in keyring files, optionally downloading it.
notes:
    - Doesn't download the key unless it really needs it.
    - As a sanity check, downloaded key id must match the one specified.
    - |
      Use full fingerprint (40 characters) key ids to avoid key collisions.
      To generate a full-fingerprint imported key:
      C(gpg --list-keys --with-fingerprint --with-colons).
    - If you specify both the key id and the URL with C(state=present), the task
      can verify or add the key as needed.
    - Adding a new key requires an apt cache update (e.g. using the apt module's
      update_cache option).
requirements:
    - gpg
options:
    id:
        description:
            - The identifier of the key.
            - Including this allows check mode to correctly report the changed state.
            - If specifying a sub key's id be aware that gpg does not understand how
              to remove keys via a subkey id.
              Specify the primary key's id instead.
            - If used without "data", "file" nor "url" option, it implies a key
              download from a key server, using the key id.
    data:
        description:
            - The keyfile contents to put to the key file.
            - It can be armored (ascii), in this case it will be dearmored.
            - This option cannot be used with the "file" nor "url" ones.
    file:
        description:
            - The path to a file on the remote server to copy to the keyring.
            - If can be an armored file (ascii), in this case it will be dearmored.
            - This option cannot be used with the "data" nor "url" ones.
    url:
        description:
            - The URL to retrieve key from.
            - This option cannot be used with the "data" nor "file" ones.
    keyring:
        description:
            - The file name to manage without any path and no extension. It will
              be created/removed in /etc/apt/trusted.gpg.d with the '.gpg'
              extension.
              If must be a basename with no extension or with '.gpg' extension
              or with '/etc/apt/trusted.gpg.d' directory.
        required: true
    keyserver:
        description:
            - The keyserver to retrieve key from.
            - If "default" is used, a default keyserver will be chosen by GPG.
            - This option is used only if "id" is specified as the key source.
        default: keyserver.ubuntu.com
    proxy:
        description:
            - Proxy to use with GPG in order to join the key server
            - Proxy to use when downloading a key file
            - Not used for other cases
        default: none
    state:
        description:
            - Ensures that the key is present (added) or absent (revoked).
        choices: [ absent, present ]
        default: present
"""

EXAMPLES = """
- name: Add an apt key by id from a keyserver
  apt_key_file:
    keyring: my_key
    keyserver: keyserver.ubuntu.com
    id: 36A1D7869245C8950F966E92D8576A8BA88D21E9

- name: Add an apt key by id from a default keyserver
  apt_key_file:
    keyring: my_key
    id: 36A1D7869245C8950F966E92D8576A8BA88D21E9

- name: Add an Apt signing key, uses whichever key is at the URL
  apt_key_file:
    keyring: my_key
    url: https://ftp-master.debian.org/keys/archive-key-6.0.asc
    state: present

- name: Add an Apt signing key, will not download if present
  apt_key_file:
    keyring: my_key
    id: 9FED2BCBDCD29CDF762678CBAED4B06F473041FA
    url: https://ftp-master.debian.org/keys/archive-key-6.0.asc
    state: present

- name: Remove a Apt specific signing key
  apt_key_file:
    keyring: my_key.gpg
    state: absent

# Use armored file since utf-8 string is expected.
# Must be of "PGP PUBLIC KEY BLOCK" type.
- name: Add a key from a file on the Ansible server.
  apt_key_file:
    data: "{{ lookup('file', 'apt.asc') }}"
    keyring: my_key
    state: present

- name: Add an Apt signing key to a specific keyring file
  apt_key_file:
    id: 9FED2BCBDCD29CDF762678CBAED4B06F473041FA
    url: https://ftp-master.debian.org/keys/archive-key-6.0.asc
    keyring: debian

- name: Avoid Yaml to convert key ID into integer
  apt_key_file:
    # If you put "0x" at beginning, force Yaml to interpret it as string
    id: "0x9FED2BCBDCD29CDF762678CBAED4B06F473041FA"
    url: https://ftp-master.debian.org/keys/archive-key-6.0.asc
    keyring: debian

- name: Add Apt signing key on remote server to keyring
  apt_key_file:
    keyring: my_key
    id: 9FED2BCBDCD29CDF762678CBAED4B06F473041FA
    file: /tmp/apt.gpg
    state: present
"""

RETURN = """
keyring:
    description: Key file managed with full path
    returned: success
    type: str
    sample: '/etc/apt/trusted.gpg.d/my_key.gpg'
key_id:
    description: id of the key created/removed. Empty if no key removed
    returned: success
    type: str
    sample: 'A88D21E9'
keyserver:
    description: key server that was used if the key was to be downloaded
    returned: success
    type: str
    sample: hkp://keys.gnupg.net
"""


def find_needed_binaries(module: AnsibleModule):
    """Try to find location of needed commands"""
    module.get_bin_path("gpg", required=True)
    module.get_bin_path("grep", required=True)


def parse_key_id(key_id: str):
    """validate the key_id and break it into segments

    :arg key_id: The key_id as supplied by the user. A valid key_id will be
        8, 16, or more hexadecimal chars with an optional leading ``0x``.
    :return: The portion of key_id suitable for comparisons
        and the portion that can be used for downloading.
        If key_id is long enough, these will be the last 16 characters, and
        all of key_id. If key_id is not long enough, some values will be the same.
    """
    # Make sure the key_id is valid hexadecimal
    if not isinstance(key_id, str):
        raise KeyError(f"Invalid key. It must be a string. Check your YAML: {key_id}")
    try:
        int(key_id, 16)
    except ValueError:
        raise KeyError(f"Invalid key. Cannot be parsed: {key_id}")

    key_id = key_id.upper()
    if key_id.startswith("0X"):
        key_id = key_id[2:]

    key_id_len = len(key_id)
    if (key_id_len != 8 and key_id_len != 16) and key_id_len <= 16:
        raise KeyError("key_id must be 8, 16, or 16+ hexadecimal characters in length")

    # short_key_id = key_id[-8:]

    fingerprint = key_id
    if key_id_len > 16:
        fingerprint = key_id[-16:]

    # return short_key_id, fingerprint, key_id
    return fingerprint, key_id


def _add_key(*, key_list: list[str], key_value: str):
    key_value = key_value.upper()
    for key in (key_value[-8:], key_value[-16:], key_value):
        if key not in key_list:
            key_list.append(key)


def all_keys(*, module: AnsibleModule, keyring: str) -> list[str]:
    """List all keys from a keyring"""
    if not os.path.exists(keyring):
        return []
    cmd = f"gpg --no-default-keyring --list-keys --with-colons --keyring '{keyring}'"
    (rc, out, err) = module.run_command(cmd)
    results = []
    lines = to_native(out).split("\n")
    for line in lines:
        fields = line.split(":")
        if fields[0] == "sub":
            _add_key(key_list=results, key_value=fields[4])
        elif fields[0] == "fpr":
            _add_key(key_list=results, key_value=fields[9])
    return results


def download_key_file(*, module: AnsibleModule, url: str, proxy: str) -> str:
    """Download a key file and return its content"""
    # FIXME: move get_url code to common, allow for in-memory D/L, support proxies
    #        and reuse here
    if url is None:
        module.fail_json(msg="needed a URL but was not specified")

    # noinspection PyBroadException
    old_http_proxy = os.environ.get("http_proxy", default=None)
    old_https_proxy = os.environ.get("https_proxy", default=None)
    # noinspection PyBroadException
    try:
        if proxy is not None:
            os.environ["http_proxy"] = proxy
            os.environ["https_proxy"] = proxy
        rsp, info = fetch_url(module, url)
        if info["status"] != 200:
            module.fail_json(msg=f"Failed to download key at {url}: {info['msg']}")

        return rsp.read()
    except Exception:
        module.fail_json(
            msg=f"error getting key id from url: {url}", traceback=format_exc()
        )
    finally:
        if proxy is not None:
            if old_http_proxy is None:
                del os.environ["http_proxy"]
            else:
                os.environ["http_proxy"] = old_http_proxy
            if old_https_proxy is None:
                del os.environ["https_proxy"]
            else:
                os.environ["https_proxy"] = old_https_proxy


def download_key(
    *,
    module: AnsibleModule,
    keyring: str,
    keyserver: str,
    key_id: str,
    proxy: str,
):
    """
    Download a key from a key server in a temporary keyring. Then it uses GPG
    to convert it into the suited format (not old ascii armored one).
    """
    # 1. Import key in temporary keyring
    tmp_file = keyring + ".kbx"
    proxy_opt = "" if proxy is None else f"--keyserver-options http-proxy={proxy} "
    cmd = (
        f"gpg --no-options --no-default-keyring --keyserver '{keyserver}' {proxy_opt}"
        f"--keyring '{tmp_file}' --batch --receive-keys {key_id}"
    )
    rc = 0
    out = err = ""
    lang_env = dict(LANG="C", LC_ALL="C", LC_MESSAGES="C")
    for retry in range(5):
        # be sure keyring does not exist
        with contextlib.suppress(OSError):
            os.remove(tmp_file)
        (rc, out, err) = module.run_command(cmd, environ_update=lang_env)
        if rc == 0:
            break
    else:
        # Out of retries
        if rc == 2 and "not found on keyserver" in out:
            msg = f"Key {key_id} not found on keyserver {keyserver}"
            module.fail_json(cmd=cmd, msg=msg)
        else:
            msg = f"Error fetching key {key_id} from keyserver: {keyserver}"
            module.fail_json(cmd=cmd, msg=msg, rc=rc, stdout=out, stderr=err)
    # 2. Export key from temporary keyring into key file
    cmd = (
        f"gpg --no-options --no-default-keyring --keyring '{tmp_file}'"
        f" --output '{keyring}' --batch --export"
    )
    module.run_command(cmd, environ_update=lang_env, check_rc=True)
    # 3. Remove temporary keyring
    os.remove(tmp_file)
    with contextlib.suppress(OSError):
        os.remove(tmp_file + "~")


def add_key(
    *,
    module: AnsibleModule,
    keyring: str,
    keyfile: str | None = None,
    data: str | None = None,
):
    """
    Add a key to the keyring. Ensure that it is dearmored

    Parameters
    ----------
    module
        the current module
    keyring
        the key ring where to add the key
    keyfile
        file to read. Cannot be None if data is None
    data
        if not None, `keyfile` is ignored and the data are taken from this
        parameter.
    """
    cmd = f"gpg --no-options --dearmor --batch --yes --output {keyring}"
    if data is not None:
        module.run_command(cmd, data=data, check_rc=True, binary_data=True)
    else:
        if keyfile is None:
            module.fail_json(
                msg="Program error: both data and keyfile are None in add_key"
            )
        module.run_command(f"{cmd} '{keyfile}'", check_rc=True)


def main():
    """
    Main program called by Ansible
    """
    module = AnsibleModule(
        argument_spec=dict(
            # RAW to avoid problems with keys 0xABCDEF123.
            # Writing keys this way will cause YAML to convert the value
            # into integer and if we declare it as STR, it will be converted
            # back to string (with only decimal digits) by AnsibleModule.
            id=dict(type="raw"),
            url=dict(type="str"),
            data=dict(type="str"),
            file=dict(type="path"),
            keyring=dict(type="path", required=True),
            keyserver=dict(type="str", default="keyserver.ubuntu.com"),
            proxy=dict(type="str", default=None),
            state=dict(type="str", default="present", choices=["absent", "present"]),
        ),
        supports_check_mode=True,
        mutually_exclusive=(("data", "filename", "keyserver", "url"),),
    )

    key_id = module.params["id"]
    url = module.params["url"]
    data = module.params["data"]
    filename = module.params["file"]
    keyring = module.params["keyring"]
    state = module.params["state"]
    keyserver = module.params["keyserver"]
    proxy = module.params["proxy"]
    changed = False

    if sum([1 for x in (url, data, filename) if x]) > 1:
        module.fail_json(
            msg="Only at most one of 'url', 'filename' or 'data' parameters "
            "must be specified"
        )

    _key_dirname, _key_basename = os.path.split(keyring)
    if _key_dirname == "":
        _key_dirname = "/etc/apt/trusted.gpg.d"
    elif _key_dirname != "/etc/apt/trusted.gpg.d":
        module.fail_json(msg="Invalid keyring directory", id=keyring)
    _key_basename, _key_ext = os.path.splitext(_key_basename)
    if _key_ext == "":
        _key_ext = ".gpg"
    elif _key_ext != ".gpg":
        module.fail_json(msg="Invalid keyring extension", id=keyring)
    keyring = str(os.path.join(_key_dirname, _key_basename + _key_ext))

    fingerprint = key_id
    if key_id:
        try:
            fingerprint, key_id = parse_key_id(key_id)
        except KeyError as e:
            module.fail_json(msg=f"{e}", id=key_id)

    find_needed_binaries(module)

    keys = all_keys(module=module, keyring=keyring)
    return_values = dict(keyring=keyring, key_id=keys, keyserver=keyserver)
    if state == "present":
        if fingerprint and fingerprint in keys:
            module.exit_json(changed=False, **return_values)
        elif fingerprint and fingerprint not in keys and module.check_mode:
            # TODO: Someday we could go further -- write keys out to
            # a temporary file and then extract the key id from there via gpg
            # to decide if the key is installed or not.
            module.exit_json(changed=True, **return_values)
        else:
            if url:
                add_key(
                    module=module,
                    keyring=keyring,
                    data=download_key_file(module=module, url=url, proxy=proxy),
                )
            elif filename:
                add_key(module=module, keyring=keyring, keyfile=filename)
            elif key_id:
                download_key(
                    module=module,
                    keyring=keyring,
                    keyserver=keyserver,
                    key_id=key_id,
                    proxy=proxy,
                )
            elif data:
                add_key(module=module, keyring=keyring, data=data)
            else:
                module.fail_json(msg="No source for the key was specified")

            keys2 = all_keys(module=module, keyring=keyring)
            if len(keys2) == 0 or (fingerprint and fingerprint not in keys2):
                module.fail_json(msg="key does not seem to have been added", id=key_id)

            changed = len(set(keys).symmetric_difference(set(keys2))) != 0
            return_values["key_id"] = keys2
    elif state == "absent" and os.path.exists(keyring):
        if not module.check_mode:
            module.run_command("rm " + keyring, check_rc=True)
        changed = True

    module.exit_json(changed=changed, **return_values)


if __name__ == "__main__":
    main()
