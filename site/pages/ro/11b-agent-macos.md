---
id: agent-macos
path: /ro/docs/agent-macos/
title: Instalarea agentului pe macOS
nav: macOS
section: Instalarea agentului
order: 11
updated: 2026-12-04
description: Instalează hypha-agent pe macOS cu o singură comandă, ca daemon launchd; ce colectează, verifică-l, actualizează-l și dezinstalează-l.
lead: Același agent, ca daemon launchd, pentru Mac-urile cu cip Apple și cele cu Intel.
---
## Cerințe

- Un Mac cu cip Apple (arm64) sau Intel (amd64). Sub Rosetta, scriptul alege totuși binarul arm64.
- Un cont de administrator (`sudo`).
- HTTPS de ieșire către `hypha.s33d.fr`. Agentul nu deschide niciun port de rețea.
- O cheie de ingestie: **Setări › Chei API** sau butonul **Creează o cheie și inserează-o** de pe pagina **Instalează agentul**.

## Instalare cu o singură comandă

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Scriptul descarcă binarul, îi verifică suma SHA-256, scrie `/etc/hypha/hypha.yaml` (mod 600), instalează daemonul `fr.s33d.hypha-agent` în `/Library/LaunchDaemons`, apoi îl pornește. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` și `HYPHA_TLS_PIN` funcționează ca pe [Linux](/ro/docs/agent-linux/).

| Cale | Conținut |
|---|---|
| `/usr/local/bin/hypha-agent` | binarul |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | configurația |
| `/var/lib/hypha` | starea și tamponul de trimitere |
| `/var/log/hypha-agent.log` | jurnalul agentului, pe care îl rotește singur la 10 MB |

Descărcat cu `curl`, binarul nu are atributul de carantină: Gatekeeper nu îl oprește.

## Verificare

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Ce colectează agentul pe macOS

- Metrici de sistem la fiecare 15 secunde: CPU, memorie, swap, volume, I/O, rețea, încărcare, procese, descriptori deschiși. Ocuparea discului se citește pe `/System/Volumes/Data`: volumele pe care macOS le montează pentru sine (sistem sigilat, VM, Preboot…) sunt lăsate deoparte.
- Un instantaneu al proceselor și al conexiunilor de rețea în fiecare minut.
- Inventar la pornire, apoi la fiecare 6 ore: model, număr de serie, firmware, cip, memorie, discuri NVMe și SATA (`system_profiler`), versiunea macOS, formule și cask-uri Homebrew, aplicații din `/Applications`.
- Actualizări în așteptare: lista pe care macOS o păstrează după propria verificare. Agentul nu interoghează niciodată Apple.
- Daemonii launchd: un daemon terț din `/Library/LaunchDaemons` care trebuie să ruleze permanent (`KeepAlive`) și este găsit oprit la două citiri la rând pune verificarea `launchd.job` în stare critică. `checks.launchd_jobs` adaugă daemoni a căror stare este raportată la fiecare citire. Daemonii Apple nu sunt supravegheați.
- Porturile care ascultă în rețea (verificarea `defense.listeners`) și software-ul detectat, ca pe Linux.

Ce nu vede agentul pe macOS: jurnalul unificat (nicio colectare a jurnalelor de sistem, nicio numărare a eșecurilor de autentificare), așteptarea discului (`iowait`) și dacă e nevoie de o repornire după o actualizare, lucru pe care macOS nu îl publică. Acțiunile de la distanță (repornirea unui serviciu) nu există pentru launchd.

## Actualizare

- Script: rulează din nou comanda de instalare; doar o versiune nouă repornește daemonul.
- Automată: cu `auto_update: true`, agentul urmează versiunea țintă setată în **Setări › Agenți**, verifică semnătura binarului, îl înlocuiește și se oprește; launchd îl pornește pe cel nou. Vezi [Flotă și actualizări](/ro/docs/fleet/).

## Dezinstalare

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Daemonul și binarul sunt eliminate; configurația, starea și jurnalul rămân. Ca să ștergi totul: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
