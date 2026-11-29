#!/usr/bin/python

# Copyright: (c) 2026, andco95
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
module: vrp_facts
short_description: Gather facts from Huawei VRP switches
description:
  - Collects version, model, hostname, uptime and VLANs.
version_added: "0.1.0"
author: andco95
"""

EXAMPLES = r"""
- andco95.huawei_vrp.vrp_facts:
- ansible.builtin.debug:
    msg: "{{ ansible_net_model }} running {{ ansible_net_version }}"
"""

RETURN = r"""
ansible_facts:
  description: Facts prefixed with ansible_net_.
  returned: always
  type: dict
"""

import re

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.andco95.huawei_vrp.plugins.module_utils.vrp import (
    get_config, parse_vlans, run_commands,
)


def main():
    module = AnsibleModule(argument_spec={}, supports_check_mode=True)
    version_txt = run_commands(module, ["display version"])[0]
    config = get_config(module)

    facts = {"ansible_net_vlans": parse_vlans(config)}
    m = re.search(r"VRP \(R\) software, Version (\S+)(?: \((\S+) (\S+)\))?", version_txt, re.I)
    if m:
        facts["ansible_net_version"] = m.group(1)
        if m.group(3):
            facts["ansible_net_patch"] = m.group(3)
    m = re.search(r"HUAWEI (S\S+) (?:Routing Switch|Terminal)", version_txt, re.I)
    if m:
        facts["ansible_net_model"] = m.group(1)
    m = re.search(r"uptime is (.+)", version_txt)
    if m:
        facts["ansible_net_uptime"] = m.group(1).strip()
    m = re.search(r"^sysname (\S+)", config, re.M)
    if m:
        facts["ansible_net_hostname"] = m.group(1)
    module.exit_json(changed=False, ansible_facts=facts)


if __name__ == "__main__":
    main()
