---
id: boxes-defense
path: /en/docs/boxes-and-defense/
title: "Internet boxes and host defence: Freebox, Livebox, open ports, authentication failures, web probing"
nav: Boxes and defence
section: Integrations
order: 29
updated: 2026-12-04
description: HYPHA reads the Freebox or Livebox read-only (line, throughput, devices, everything the box opens to the Internet) and watches the host - listening ports, bursts of authentication failures, web probing, Suricata alerts.
lead: Know what your box opens to the Internet and what your servers listen on, get warned when that changes, see bursts of failed logins and web probing. Detection only, nothing is blocked.
---
## At a glance

| Part | What the agent reads | What is sent to HYPHA |
|---|---|---|
| Box | The box's local interface, over HTTPS | Line, throughput, temperatures, number of devices, list of what the box opens |
| Listening ports | The host's sockets | Ports listening on a network address, with their process |
| Authentication | Logs already collected | Failure counts, addresses above the threshold, account of a login that succeeds right after a burst |
| Web probing | Access logs, read in place | Probe counts, addresses above the threshold, three sample requests |

Defence is on by default on every agent from 0.17.0. A box is declared in the configuration.

## Internet boxes

HYPHA reads the **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution, and the Pro if its local interface is open) and the **Livebox** (checked on a Livebox 7). Bouygues Telecom and SFR boxes are not supported yet. The agent runs on a machine of the box's network: it is not installed in the box.

Reads go over HTTPS. The box certificate is signed by no public authority: on first contact the agent pins the key of the authority that signs it (or of the certificate itself) and its name, then refuses any other certificate. A "Box certificate pinned" event says so.

What leaves your network: line state, throughput, temperatures, the **number** of connected and active devices, and the list of what the box opens to the Internet, with for each opening the port, the local address it targets and the rule's description. Never the box's public address, nor the list of connected devices: their names, addresses and MAC addresses stay with you. To recognise a device it has already seen, the agent keeps on the host a salted hash of each MAC address (file `appareils-<box>.json` in the state directory, forgotten after 180 days without seeing the device): a hash of a MAC address is not anonymous, and it never leaves the host. Only the number of devices never seen before is sent (`box.devices.new`).

**Freebox.** Request a read token, then approve it on the box (right arrow of the display, or the Freebox screen):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

In Freebox OS (Settings › Access management › Applications), keep the "Modify Freebox settings" right off: reading is enough.

**Livebox.** The interface's `admin` account, its password in a file with mode 600. After a refused password the agent waits 15 minutes before trying again: the Livebox locks its interface after several failures.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

What the agent counts as open to the Internet: every active port forward, every UPnP mapping, UPnP itself (any device on the network can then open a port), the exposed host (DMZ), remote access to the box interface, box services reachable from the Internet (Freebox: remote access, FTP, VPN, BitTorrent), Livebox IPv6 pinholes, and a disabled IPv6 firewall.

| Metric or check | Meaning |
|---|---|
| `box.can_connect` | Box read (critical: box unreachable, password or token refused, certificate changed) |
| `box.wan`, `box.wan.up` | Internet line up |
| `box.wan.rate_in`, `box.wan.rate_out` | Throughput in bytes per second (Freebox) |
| `box.temperature`, `box.fan.speed` | Box sensors (Freebox) |
| `box.devices.total`, `box.devices.active` | Number of devices, read every 5 minutes |
| `box.devices.new` | Devices the agent had never seen, counted for one hour after they first appear; the first reading records the list without counting anything, and a device the box forgets and learns again does not count (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | What the box opens, and what is outside the accepted reference |

## Host defence

Detection only: the agent blocks nothing and changes no firewall.

**Listening ports.** TCP ports listening and UDP ports open on a network address of the host, with their process. Loopback (127.0.0.1, ::1) does not count. A UDP port in the ephemeral range is a client (DNS resolution, NTP): ignored. A TCP port in the ephemeral range changes at every start (RPC, NFS, Windows services): it is tracked by its process name. "Listening on the network" does not mean "reachable from the Internet": the host firewall or the box may close it. DHCP (68) and DHCPv6 (546) client ports are ignored too. The ephemeral range is the system's: `ip_local_port_range` on Linux, the TCP and UDP settings on Windows, which can start it well below 49152; on such a host a new port of a process already listening does not count, only a new listening process does. On Windows, the two reserved UDP ports (512 to 1023) that the NFS client opens as System change at every start: they are tracked as a variable port of System. A reference set by agents 0.17.0 to 0.17.2 moves to these rules at the first reading of agent 0.17.3, without announcing anything.

**Authentication failures.** Read in the logs the agent already collects: SSH, Postfix authenticated SMTP, Dovecot IMAP and POP, and on Windows the logons of the Security channel (4625 failed, 4624 successful). The agent reads these two events by default, on the host: none of these lines is sent. To find them in HYPHA as well, list the channel yourself (example below). Failures that Exchange records without a source address (authenticated SMTP, IMAP and POP) count towards the global threshold. Warning when one address goes above the threshold in the window, or when all together go above the global threshold (distributed attack). Critical when a login succeeds from an address that had just failed. On macOS, the agent does not count authentication failures: it does not read the unified log.

**Web probing.** The agent reads nginx and Apache access logs in place (common, combined and vhost_combined formats): no line is sent. A request counts as a probe if it targets a sensitive file (`.env`, `.git`, configuration backups) or a system file (`etc/passwd`), from the public lists of the OWASP Core Rule Set, or if it climbs the directory tree (`../`, encoded or not). At start, reading begins at the end of each log. `max_read_mb` caps how much one pass reads.

**Suricata.** If Suricata runs on the host, each high-severity alert becomes a HYPHA event, grouped by signature, by the host that opened the flow and by target, at most once an hour. The host kept is the one that opened the flow, not the sender of the alerted packet: a server answering your requests is never named as the origin.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## Exposure reference

On the first reading the agent sets a reference: everything open is accepted, and an event gives the full list, so that nothing already open goes unseen. After that, any open item outside the reference puts the check (`box.exposure` or `defense.listeners`) in warning. The alert clears as soon as the item closes, or when you accept it on the agent's host:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Ready-made monitors and dashboards

Monitor templates: "Box unreachable or read refused", "Box Internet line down", "The box opens something new to the Internet", "Box too hot", "New device on the box", "New port listening on the network", "Burst of authentication failures", "Burst of web probing". Ready-made dashboards: "Internet box" and "Host defence". See also [Security](/en/docs/security/).

## Limits

Read on real boxes: Freebox Delta (Freebox OS 4.13) and Livebox 7. Not yet tested on a real box: a UPnP mapping (UPnP is off on our boxes), the Freebox Pop, Ultra and Pro, and the `freebox-autoriser` command, which needs a press on the box (tested against a simulated box). Defence reports; it does not guarantee that no attack gets through.
