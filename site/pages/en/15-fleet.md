---
id: fleet
path: /en/docs/fleet/
title: Agent fleet and signed updates
nav: Fleet and updates
section: Install the agent
order: 15
updated: 2026-11-19
description: Follow the version and state of every agent, update a whole fleet from the interface, with signed and verified binaries.
lead: Choose a target version in the interface, and each agent updates itself after checking the binary's signature.
---
## The Agents page

**Settings › Agents** lists every agent: host, version (coloured when behind), system, last contact, state of each collector and integration, capabilities (actions, private synthetic tests, automatic update, SNMP devices) and last error.

## The control channel

The agent polls the server every 30 seconds (`control.interval`). It reads its target version, approved actions and the synthetic tests assigned to it. The server never connects to the agent: no port is opened on your machines.

## Update a fleet

1. Set `auto_update: true` in the configuration of the agents concerned.
2. In **Settings › Agents**, select one agent, several, or the whole fleet of a system, then choose the target version.
3. Follow the state live: download, verification, installation, then the new version at the next contact.

On every update, the agent:

1. downloads `SHA256SUMS` and its signature `SHA256SUMS.sig` from `<url>/install/`;
2. checks the **ed25519** signature with the public key built into the agent;
3. downloads the binary for its platform and checks its SHA-256 sum;
4. runs the new binary to check its version and the current configuration;
5. installs it, then restarts: on Linux through systemd, on Windows through a detached process.

A missing or wrong signature stops everything: the agent keeps its binary and reports the failure. The signed `SHA256SUMS` must list `version.txt`: a release without that line is refused. A failure is retried an hour later, three times at most.

Automatic updates never go back to an older version: a target lower than the running version is refused ("downgrade refused" in the Update column). To go back, propose and approve the **Update the agent** action towards that version.

Setting a target version requires a session opened in the interface: an application key is refused (403).

On Linux, `/usr` stays read-only for the agent: it prepares the verified binary under `/var/lib/hypha`, and the next start of the unit checks the signature again and installs it.

In a container, the agent never updates itself: change the image version.

## Antivirus and automatic updates

Before installing a new version, the agent runs the downloaded binary once (`version`, then `check-config`). Some antivirus products hold that first launch of an unknown executable (about a minute for Norton 360), refuse it ("Access denied") or quarantine the file.

The agent waits 3 minutes at most. Beyond that, or if the launch is refused, it keeps its binary and reports the state **blocked by antivirus** (code `blocked_by_security_software`), with the full message. The Agents page shows it at the top, with the list of affected agents.

Remedy, either:

1. allow the folder `C:\ProgramData\Hypha\update\` in the antivirus (on Linux, `/var/lib/hypha/update/`: `noexec` mount, SELinux or fapolicyd);
2. or run the new binary once as administrator, so that the antivirus learns it.

Then restart the **HyphaAgent** service: a new attempt starts at the next contact, without waiting for the hour. Otherwise the agent tries again an hour later, three times at most.

## Each agent's own identity

At its first contact, each agent receives from the server a secret that belongs to it alone. It keeps it in its state folder (`/var/lib/hypha/agent_secret`, readable by root only; on Windows `C:\ProgramData\Hypha\agent_secret`, SYSTEM and Administrators only) and presents it with every request. The server only keeps its fingerprint. Once the agent has presented it, the server refuses any request carrying its identifier without that secret: another machine holding the ingestion key can no longer impersonate it or take its actions. An agent no longer changes organisation without presenting its secret.

A reinstalled agent that lost its state folder is refused ("agent identity refused" in its last error). Select it on the Agents page, then **Reset identity** (administrator, open session): it receives a new secret at the next contact.

Agents 0.15 and older have no secret of their own and keep working as before.

## Self-hosting

The self-hosting kit serves the signed binaries and their signature under `/install/` on your server: your agents update from your premises, without reaching S33D.
