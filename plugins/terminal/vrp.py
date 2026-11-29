# Copyright: (c) 2026, andco95
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = """
author: andco95
name: vrp
short_description: Terminal plugin for Huawei VRP (S-series switches)
description:
  - Prompt and error detection for Huawei VRP CLI, used by ansible.netcommon.network_cli.
version_added: "0.1.0"
"""

import re

from ansible.errors import AnsibleConnectionFailure
from ansible.module_utils.common.text.converters import to_text
from ansible_collections.ansible.netcommon.plugins.plugin_utils.terminal_base import TerminalBase


class TerminalModule(TerminalBase):
    #user view:  <SW1>
    #system view / sub-views:  [SW1]  [SW1-vlan100]  [~SW1]  [*SW1]
    terminal_stdout_re = [
        re.compile(rb"[\r\n]?(?:<[^<>\r\n]+>|\[[^\[\]\r\n]+\])\s*$"),
    ]

    terminal_stderr_re = [
        re.compile(rb"^Error:", re.M),
        re.compile(rb"Unrecognized command", re.I),
        re.compile(rb"Incomplete command", re.I),
        re.compile(rb"Too many parameters", re.I),
        re.compile(rb"Wrong parameter", re.I),
        re.compile(rb"Ambiguous command", re.I),
    ]

    def on_open_shell(self):
        #disable the "---- More ----" pager for this session only.
        try:
            self._exec_cli_command(b"screen-length 0 temporary")
        except AnsibleConnectionFailure:
            #older VRP releases: screen-length 0 in user view
            try:
                self._exec_cli_command(b"screen-length 0")
            except AnsibleConnectionFailure:
                raise AnsibleConnectionFailure("unable to set terminal parameters (screen-length)")

    def on_close_shell(self):
        pass
