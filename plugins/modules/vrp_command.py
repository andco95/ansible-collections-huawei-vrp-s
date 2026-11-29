#!/usr/bin/python

# Copyright: (c) 2026, andco95
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
module: vrp_command
short_description: Run display/exec commands on Huawei VRP switches
description:
  - Sends commands in user view and returns the output.
  - In check mode only commands starting with C(display) are executed.
version_added: "0.1.0"
options:
  commands:
    description: List of commands to run.
    type: list
    elements: str
    required: true
author: andco95
notes:
  - Requires C(ansible_connection=ansible.netcommon.network_cli) and C(ansible_network_os=andco95.huawei_vrp.vrp).
"""

EXAMPLES = r"""
- name: Show VLANs
  andco95.huawei_vrp.vrp_command:
    commands:
      - display vlan summary
      - display interface brief
"""

RETURN = r"""
stdout:
  description: Raw output of each command.
  returned: always
  type: list
stdout_lines:
  description: Output of each command split into lines.
  returned: always
  type: list
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.andco95.huawei_vrp.plugins.module_utils.vrp import run_commands


def main():
    module = AnsibleModule(
        argument_spec=dict(commands=dict(type="list", elements="str", required=True)),
        supports_check_mode=True,
    )
    commands = module.params["commands"]
    if module.check_mode:
        skipped = [c for c in commands if not c.strip().startswith("display")]
        if skipped:
            module.warn("Check mode: skipping non-display commands: %s" % skipped)
        commands = [c for c in commands if c.strip().startswith("display")]
    out = run_commands(module, commands)
    module.exit_json(changed=False, stdout=out, stdout_lines=[o.splitlines() for o in out])


if __name__ == "__main__":
    main()
