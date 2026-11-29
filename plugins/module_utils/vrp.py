# Copyright: (c) 2026, andco95
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import re

from ansible.module_utils.common.text.converters import to_text
from ansible.module_utils.connection import Connection, ConnectionError


def get_connection(module):
    if not getattr(module, "_socket_path", None):
        module.fail_json(
            msg="This module requires ansible_connection=ansible.netcommon.network_cli "
                "and ansible_network_os=andco95.huawei_vrp.vrp"
        )
    return Connection(module._socket_path)


def run_commands(module, commands):
    conn = get_connection(module)
    out = []
    for cmd in commands:
        try:
            out.append(to_text(conn.get(command=cmd), errors="surrogate_then_replace"))
        except ConnectionError as exc:
            module.fail_json(msg=to_text(exc, errors="surrogate_then_replace"), command=cmd)
    return out


def get_config(module, flags=None):
    conn = get_connection(module)
    try:
        text = conn.get_config(flags=flags)
    except ConnectionError as exc:
        module.fail_json(msg=to_text(exc, errors="surrogate_then_replace"))
    return to_text(text, errors="surrogate_then_replace").replace("\r", "")


def load_config(module, commands):
    conn = get_connection(module)
    try:
        return conn.edit_config(candidate=commands)
    except ConnectionError as exc:
        module.fail_json(
            msg=to_text(exc, errors="surrogate_then_replace"), commands=commands
        )


def save_config(module):
    """Run 'save' answering the [Y/N] confirmation."""
    conn = get_connection(module)
    try:
        conn.get(command="save", prompt=[r"\[Y/N\]"], answer=["y"])
    except ConnectionError as exc:
        module.fail_json(msg=to_text(exc, errors="surrogate_then_replace"), command="save")


def present_under(config, parents, line):
    """True if `line` exists in `config` nested under the `parents` path.

    VRP separates blocks with '#' and indents children with one space.
    """
    parents = list(parents or [])
    stack = []
    for raw in config.splitlines():
        text = raw.strip()
        if not text or text == "#":
            stack = []
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if [t for _, t in stack] == parents and text == line:
            return True
        stack.append((indent, text))
    return False


def parse_vlans(config):
    """Return {vlan_id: {'name': ..., 'description': ...}} from the running config."""
    vlans = {}
    for m in re.finditer(r"^vlan batch (.+)$", config, re.M):
        tokens = m.group(1).split()
        i = 0
        while i < len(tokens):
            if i + 2 < len(tokens) and tokens[i + 1] == "to":
                for v in range(int(tokens[i]), int(tokens[i + 2]) + 1):
                    vlans.setdefault(v, {})
                i += 3
            else:
                vlans.setdefault(int(tokens[i]), {})
                i += 1
    for m in re.finditer(r"^vlan (\d+)[ \t]*\n((?: .*\n?)*)", config, re.M):
        attrs = {}
        for line in m.group(2).splitlines():
            line = line.strip()
            if line.startswith("name "):
                attrs["name"] = line[len("name "):]
            elif line.startswith("description "):
                attrs["description"] = line[len("description "):]
        vlans.setdefault(int(m.group(1)), {}).update(attrs)
    return vlans
