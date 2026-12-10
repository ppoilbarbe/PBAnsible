#!/usr/bin/python

# Copyright © 2021-2026 Marcel Spock
# GNU General Public License v3.0+ (see LICENSE or
# https://www.gnu.org/licenses/gpl-3.0.txt)
# Based on apache2_module from Christian Berendt <berendt@b1-systems.de>

"""
See DOCUMENTATION for help
"""

# import module snippets
# noinspection PyPackageRequirements
from ansible.module_utils.basic import AnsibleModule

DOCUMENTATION = """
---
module: apache2_site
author:
    - Marcel Spock <mrspock@cardolan.net>
short_description: Enables/disables a site of the Apache2 webserver.
description:
   - Enables or disables a specified site of the Apache2 webserver.
options:
   name:
     type: str
     description:
        - Name of the site to enable/disable as given to C(a2ensite/a2dissite).
     required: true
   state:
     type: str
     description:
        - Desired state of the module.
     choices: ['present', 'absent']
     default: present
requirements: ["a2ensite","a2dissite"]
"""

EXAMPLES = """
- name: Enable a local site my_site
  apache2_site:
    state: present
    name: my_site

- name: Disables a local module my_site
  apache2_site:
    state: absent
    name: my_site
"""

RETURN = """
result:
    description: message about action taken
    returned: success
    type: str
warnings:
    description: list of warning messages
    returned: when needed
    type: list
rc:
    description: return code of underlying command
    returned: failed
    type: int
stdout:
    description: stdout of underlying command
    returned: failed
    type: str
stderr:
    description: stderr of underlying command
    returned: failed
    type: str
"""


def _get_ctl_binary(module):
    for command in ["apache2ctl", "apachectl"]:
        ctl_binary = module.get_bin_path(command)
        if ctl_binary is not None:
            return ctl_binary

    module.fail_json(
        msg="Neither of apache2ctl nor apachctl found. At least one "
        "apache control binary is necessary."
    )


def _site_is_enabled(module):
    control_binary = _get_ctl_binary(module)
    result, stdout, stderr = module.run_command([control_binary, "-S"])

    if result != 0:
        error_msg = f"Error executing {control_binary}: {stderr}"
        module.fail_json(msg=error_msg)

    searchstring = "/" + module.params["name"] + ".conf"
    return searchstring in stdout


def _set_state(module, state):
    name = module.params["name"]

    want_enabled = state == "present"
    state_string = {"present": "enabled", "absent": "disabled"}[state]
    a2site_binary = {"present": "a2ensite", "absent": "a2dissite"}[state]
    success_msg = f"Module {name} {state_string}"

    if _site_is_enabled(module) != want_enabled:
        if module.check_mode:
            module.exit_json(changed=True, result=success_msg, warnings=module.warnings)

        a2site_binary_path = module.get_bin_path(a2site_binary)
        if a2site_binary_path is None:
            msg = (
                f"{a2site_binary} not found. Perhaps this system does not use "
                f"{a2site_binary} to manage apache"
            )
            module.fail_json(msg=msg)

        a2site_binary_cmd = [a2site_binary_path]

        if not want_enabled:
            # purge all traces in apache database when disabling
            a2site_binary_cmd.append("--purge")

        result, stdout, stderr = module.run_command(a2site_binary_cmd + [name])

        if _site_is_enabled(module) == want_enabled:
            module.exit_json(changed=True, result=success_msg, warnings=module.warnings)
        else:
            msg = f"Failed to set site {name} to {state_string}:\n{stdout}"
            module.fail_json(msg=msg, rc=result, stdout=stdout, stderr=stderr)
    else:
        module.exit_json(changed=False, result=success_msg, warnings=module.warnings)


def main():
    """
    Main program called by Ansible
    """
    module = AnsibleModule(
        argument_spec=dict(
            name=dict(required=True),
            state=dict(default="present", choices=["absent", "present"]),
        ),
        supports_check_mode=True,
    )

    module.warnings = []

    if module.params["state"] in ["present", "absent"]:
        _set_state(module, module.params["state"])


if __name__ == "__main__":
    main()
