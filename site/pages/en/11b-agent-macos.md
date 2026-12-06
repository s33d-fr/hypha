---
id: agent-macos
path: /en/docs/agent-macos/
title: Install the agent on macOS
nav: macOS
section: Install the agent
order: 11
updated: 2026-12-04
description: Install hypha-agent on macOS in one command, as a launchd daemon; what it collects, check, update and uninstall it.
lead: The same agent, as a launchd daemon, for Apple silicon and Intel Macs.
---
## Requirements

- A Mac with Apple silicon (arm64) or Intel (amd64). Under Rosetta, the script still picks the arm64 binary.
- An administrator account (`sudo`).
- Outbound HTTPS to `hypha.s33d.fr`. The agent opens no network port.
- An ingestion key: **Settings › API keys**, or the **Create a key and insert it** button on the **Install the agent** page.

## Install in one command

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

The script downloads the binary, checks its SHA-256 sum, writes `/etc/hypha/hypha.yaml` (mode 600), installs the `fr.s33d.hypha-agent` daemon in `/Library/LaunchDaemons`, then starts it. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` and `HYPHA_TLS_PIN` work as on [Linux](/en/docs/agent-linux/).

| Path | Content |
|---|---|
| `/usr/local/bin/hypha-agent` | the binary |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | the configuration |
| `/var/lib/hypha` | state and send buffer |
| `/var/log/hypha-agent.log` | the agent's log, which it rotates itself at 10 MB |

Downloaded by `curl`, the binary carries no quarantine attribute: Gatekeeper does not stop it.

## Check

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## What the agent collects on macOS

- System metrics every 15 seconds: CPU, memory, swap, volumes, I/O, network, load, processes, open descriptors. Disk usage is read on `/System/Volumes/Data`: the volumes macOS mounts for itself (sealed system, VM, Preboot…) are left out.
- A snapshot of processes and network connections every minute.
- Inventory at start, then every 6 hours: model, serial number, firmware, chip, memory, NVMe and SATA disks (`system_profiler`), macOS version, Homebrew formulae and casks, applications in `/Applications`.
- Pending updates: the list macOS keeps after its own check. The agent never queries Apple.
- launchd daemons: a third-party daemon in `/Library/LaunchDaemons` that must stay running (`KeepAlive`) and is found stopped two readings in a row raises the `launchd.job` check as critical. `checks.launchd_jobs` adds daemons reported at every reading. Apple's daemons are not watched.
- Ports listening on the network (`defense.listeners` check) and the detected software, as on Linux.

What the agent does not see on macOS: the unified log (no system log collection, no count of authentication failures), disk wait (`iowait`), and whether a restart is needed after an update, which macOS does not publish. Remote actions (restart a service) do not exist for launchd.

## Update

- Script: run the install command again; only a new version restarts the daemon.
- Automatic: with `auto_update: true`, the agent follows the target version set in **Settings › Agents**, checks the binary's signature, replaces it and exits; launchd starts the new one. See [Fleet and updates](/en/docs/fleet/).

## Uninstall

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

The daemon and binary are removed; configuration, state and log stay. To erase everything: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
