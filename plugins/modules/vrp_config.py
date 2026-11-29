#!/usr/bin/python

# Copyright: (c) 2026, andco95
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
module: vrp_config
short_description: Manage configuration lines on Huawei VRP switches
description:
  - Sends configuration lines in system-view, optionally nested under parent views.
  - Idempotence is best effort - it compares each line with the output of C(display current-configuration).
    Lines that VRP rewrites when displaying (e.g. passwords) will always be reported as changed.
version_added: "0.1.0"
options:
  lines:
    description: Configuration lines to apply. Lines starting with C(undo ) are applied only if the positive form is present.
    type: list
    elements: str
    required: true
  parents:
    description: Path of views to enter before the lines (e.g. C([interface GigabitEthernet0/0/1])). Views are left with C(quit) afterwards.
    type: list
    elements: str
  save_when:
    description: When to run C(save).
    type: str
    choices: [never, modified, always]
    default: never
author: andco95
"""

EXAMPLES = r"""
- name: Access port
  andco95.huawei_vrp.vrp_config:
    parents: [interface GigabitEthernet0/0/1]
    lines:
      - description server01
      - port link-type access
      - port default vlan 100
    save_when: modified

- name: Global settings
  andco95.huawei_vrp.vrp_config:
    lines: [sysname SW-CORE-01, ntp-service unicast-server 10.0.0.1]
"""

RETURN = r"""
commands:
  description: Commands sent to the device (without system-view/return).
  returned: always
  type: list
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.andco95.huawei_vrp.plugins.module_utils.vrp import (
    get_config, load_config, present_under, save_config,
)


def main():
    module = AnsibleModule(
        argument_spec=dict(
            lines=dict(type="list", elements="str", required=True),
            parents=dict(type="list", elements="str"),
            save_when=dict(type="str", default="never", choices=["never", "modified", "always"]),
        ),
        supports_check_mode=True,
    )
    parents = module.params["parents"] or []
    config = get_config(module)

    todo = []
    for line in module.params["lines"]:
        line = line.strip()
        if line.startswith("undo "):
            if present_under(config, parents, line[len("undo "):]):
                todo.append(line)
        elif not present_under(config, parents, line):
            todo.append(line)

    commands = []
    if todo:
        commands = list(parents) + todo + ["quit"] * len(parents)

    changed = bool(commands)
    if changed and not module.check_mode:
        load_config(module, commands)
    if not module.check_mode and (
        module.params["save_when"] == "always"
        or (module.params["save_when"] == "modified" and changed)
    ):
        save_config(module)
    module.exit_json(changed=changed, commands=commands)


if __name__ == "__main__":
    main()
