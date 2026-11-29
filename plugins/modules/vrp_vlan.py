#!/usr/bin/python

# Copyright: (c) 2026, andco95
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
module: vrp_vlan
short_description: Manage VLANs on Huawei VRP switches
description:
  - Creates, updates or removes VLANs. Idempotent, based on the running configuration.
version_added: "0.1.0"
options:
  vlan_id:
    description: VLAN ID (1-4094).
    type: int
    required: true
  name:
    description: VLAN name (C(name) in VLAN view).
    type: str
  description:
    description: VLAN description.
    type: str
  state:
    description: Whether the VLAN should exist.
    type: str
    choices: [present, absent]
    default: present
  save_when:
    description: When to run C(save).
    type: str
    choices: [never, modified, always]
    default: never
author: andco95
"""

EXAMPLES = r"""
- name: Management VLAN
  andco95.huawei_vrp.vrp_vlan:
    vlan_id: 100
    description: MGMT
    save_when: modified

- name: Remove VLAN 200
  andco95.huawei_vrp.vrp_vlan:
    vlan_id: 200
    state: absent
"""

RETURN = r"""
commands:
  description: Commands sent to the device.
  returned: always
  type: list
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.andco95.huawei_vrp.plugins.module_utils.vrp import (
    get_config, load_config, parse_vlans, save_config,
)


def main():
    module = AnsibleModule(
        argument_spec=dict(
            vlan_id=dict(type="int", required=True),
            name=dict(type="str"),
            description=dict(type="str"),
            state=dict(type="str", default="present", choices=["present", "absent"]),
            save_when=dict(type="str", default="never", choices=["never", "modified", "always"]),
        ),
        supports_check_mode=True,
    )
    p = module.params
    vid = p["vlan_id"]
    if not 1 <= vid <= 4094:
        module.fail_json(msg="vlan_id must be between 1 and 4094")

    vlans = parse_vlans(get_config(module))
    commands = []
    if p["state"] == "absent":
        if vid in vlans and vid != 1:
            commands = ["undo vlan %d" % vid]
    else:
        current = vlans.get(vid)
        body = []
        for attr in ("name", "description"):
            if p[attr] is not None and (current is None or current.get(attr) != p[attr]):
                body.append("%s %s" % (attr, p[attr]))
        if current is None or body:
            commands = ["vlan %d" % vid] + body + ["quit"]

    changed = bool(commands)
    if changed and not module.check_mode:
        load_config(module, commands)
    if not module.check_mode and (
        p["save_when"] == "always" or (p["save_when"] == "modified" and changed)
    ):
        save_config(module)
    module.exit_json(changed=changed, commands=commands)


if __name__ == "__main__":
    main()
