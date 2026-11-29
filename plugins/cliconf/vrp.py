# Copyright: (c) 2026, andco95
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = """
author: andco95
name: vrp
short_description: Cliconf plugin for Huawei VRP (S-series switches)
description:
  - Provides get, get_config and edit_config for Huawei VRP switches via ansible.netcommon.network_cli.
version_added: "0.1.0"
"""

import json
import re

from ansible.module_utils.common.text.converters import to_text
from ansible.module_utils.six import string_types
from ansible_collections.ansible.netcommon.plugins.plugin_utils.cliconf_base import CliconfBase


class Cliconf(CliconfBase):
    def get_device_info(self):
        info = {"network_os": "vrp"}
        data = to_text(self.get("display version"), errors="surrogate_or_strict")
        m = re.search(r"VRP \(R\) software, Version (\S+)(?: \((\S+) (\S+)\))?", data, re.I)
        if m:
            info["network_os_version"] = m.group(1)
            if m.group(3):
                info["network_os_patch"] = m.group(3)
        m = re.search(r"HUAWEI (S\S+) (?:Routing Switch|Terminal)", data, re.I)
        if m:
            info["network_os_model"] = m.group(1)
        return info

    def get_config(self, source="running", flags=None, format=None):
        if source != "running":
            raise ValueError("fetching configuration from %s is not supported" % source)
        cmd = "display current-configuration"
        if flags:
            cmd += " " + (flags if isinstance(flags, string_types) else " ".join(flags))
        return self.send_command(cmd)

    def edit_config(self, candidate=None, commit=True, replace=None, comment=None):
        if not candidate:
            raise ValueError("must provide a candidate config")
        if isinstance(candidate, string_types):
            candidate = candidate.splitlines()

        results = []
        requests = []
        self.send_command("system-view")
        try:
            for line in candidate:
                if not isinstance(line, dict):
                    line = {"command": line}
                cmd = line["command"].strip()
                if not cmd or cmd.startswith("#") or cmd in ("return", "end"):
                    continue
                line["command"] = cmd
                results.append(self.send_command(**line))
                requests.append(cmd)
        finally:
            #always go back to user view, even if a command failed
            try:
                self.send_command("return")
            except Exception:
                pass
        return {"request": requests, "response": results}

    def get(self, command=None, prompt=None, answer=None, sendonly=False,
            newline=True, output=None, check_all=False):
        if not command:
            raise ValueError("must provide a command to execute")
        if output:
            raise ValueError("'output' value %s is not supported for get" % output)
        return self.send_command(
            command=command, prompt=prompt, answer=answer,
            sendonly=sendonly, newline=newline, check_all=check_all,
        )

    def get_capabilities(self):
        result = super(Cliconf, self).get_capabilities()
        result["rpc"] = sorted(set(result.get("rpc", []) + ["edit_config", "get_config", "get"]))
        result["device_info"] = self.get_device_info()
        result["network_api"] = "cliconf"
        return json.dumps(result)
