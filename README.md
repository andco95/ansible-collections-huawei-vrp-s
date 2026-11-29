# Huawei VRP S-Series Ansible Collection

An Ansible collection for managing Huawei S-series switches (such as the S5735) running VRP.

It does not depend on `community.network.ce`. Instead, it includes its own `terminal` and `cliconf` plugins—handling `<SW>` / `[SW-vlan100]` prompts, `Error: ...` messages, and disabling paging via `screen-length 0 temporary`—and runs over `ansible.netcommon.network_cli`.

## Requirements

- Ansible `>= 2.15.0`
- `ansible.netcommon` `>= 5.0.0`

## What's Included

| Type | Name | Description |
|---|---|---|
| terminal | `vrp` | Prompt and error matching, disables terminal paging |
| cliconf | `vrp` | Implements `get`, `get_config`, and `edit_config` (`system-view ... return`) |
| module | `vrp_command` | Runs `display ...` and other operational commands |
| module | `vrp_config` | Pushes configuration lines (supports nested blocks via `parents`), best-effort idempotency |
| module | `vrp_vlan` | Creates, updates, and deletes VLANs (idempotent) |
| module | `vrp_facts` | Collects version, model, hostname, uptime, and VLAN facts |

## Installation

First, make sure `ansible.netcommon` is installed in the Python environment where you run Ansible:

```bash
ansible-galaxy collection install ansible.netcommon
```

### Option 1: Install directly from Git

```bash
ansible-galaxy collection install git+https://github.com/andco95/ansible-collections-huawei-vrp-s.git
```

Or add it to a `requirements.yml` file:

```yaml
collections:
  - name: ansible.netcommon
    version: ">=5.0.0"
  - name: https://github.com/andco95/ansible-collections-huawei-vrp-s.git
    type: git
    version: main
```

Then install with:

```bash
ansible-galaxy collection install -r requirements.yml
```

### Option 2: Clone and build locally

```bash
git clone https://github.com/andco95/ansible-collections-huawei-vrp-s.git
cd ansible-collections-huawei-vrp-s
ansible-galaxy collection build
ansible-galaxy collection install andco95-huawei_vrp-0.1.0.tar.gz
```

### Option 3: Use from a local checkout without installing

If you're developing or testing locally, point `ANSIBLE_COLLECTIONS_PATH` to the parent directory containing `ansible_collections/andco95/huawei_vrp`:

```bash
export ANSIBLE_COLLECTIONS_PATH=/path/to/collections-root
```

## Usage

Check out [examples/inventory.yml](examples/inventory.yml) and [examples/site.yml](examples/site.yml) for a complete starting point.

The two key connection variables for your inventory or group vars are:

```yaml
ansible_connection: ansible.netcommon.network_cli
ansible_network_os: andco95.huawei_vrp.vrp
```

### Example Inventory

```yaml
all:
  children:
    huawei_switches:
      hosts:
        s5735-01:
          ansible_host: 10.254.254.6
      vars:
        ansible_connection: ansible.netcommon.network_cli
        ansible_network_os: andco95.huawei_vrp.vrp
        ansible_user: admin
        ansible_command_timeout: 60
```

### Example Playbook

```yaml
---
- name: Basic configuration of Huawei S-series switches
  hosts: huawei_switches
  gather_facts: false
  tasks:
    - name: Gather switch facts
      andco95.huawei_vrp.vrp_facts:

    - name: Create management VLAN
      andco95.huawei_vrp.vrp_vlan:
        vlan_id: 100
        description: MGMT
        save_when: modified

    - name: Configure an access port
      andco95.huawei_vrp.vrp_config:
        parents:
          - interface GE1/0/1
        lines:
          - description server01
          - port link-type access
          - port default vlan 100
        save_when: modified
```

### Running a Playbook

```bash
ansible-playbook -i examples/inventory.yml examples/site.yml --ask-pass
```

You can also run ad-hoc commands against your switches:

```bash
ansible huawei_switches -i examples/inventory.yml --ask-pass \
  -m andco95.huawei_vrp.vrp_command \
  -a "commands='display version'"
```

## Status & Known Limitations

This collection was written without access to a physical switch or a live Ansible testbed against real hardware. The Python logic has been reviewed, but you should test it carefully against your target S5735 before using it in production.

Things to verify first:

- **Prompt regexes** in `plugins/terminal/vrp.py` — if tasks hang until they time out, this is usually the culprit.
- **Saving configuration (`save`)** — `save_config` in `plugins/module_utils/vrp.py` handles `[Y/N]` confirmations, though some VRP releases also prompt for a filename.
- **Idempotency in `vrp_config`** — changes are checked against `display current-configuration`, so lines that VRP rewrites (like encrypted passwords) will always report `changed`.
- **`display version` parsing** in `vrp_facts` and `cliconf` — output formatting varies across VRP releases.

## Troubleshooting

- **First login on a new or reset switch:** VRP may force a password change on first SSH login. Complete that manually before running Ansible.
- **Debugging connection/CLI issues:** Enable persistent message logging and run with `-vvvv`:
  ```bash
  ANSIBLE_PERSISTENT_LOG_MESSAGES=True ansible-playbook -i examples/inventory.yml examples/site.yml --ask-pass -vvvv
  ```
- **Legacy SSH algorithms:** Older VRP versions may fail during SSH key exchange or host key negotiation. If needed, add this to your inventory vars:
  ```yaml
  ansible_ssh_common_args: "-o KexAlgorithms=+diffie-hellman-group14-sha1 -o HostKeyAlgorithms=+ssh-rsa"
  ```

## License

GNU General Public License v3.0 or later.
See [LICENSE](LICENSE) to see the full text.