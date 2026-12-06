---
id: agent-macos
path: /nb/docs/agent-macos/
title: Installer agenten på macOS
nav: macOS
section: Installer agenten
order: 11
updated: 2026-12-04
description: Installer hypha-agent på macOS med én kommando, som launchd-daemon; hva den samler inn, kontroller, oppdater og avinstaller.
lead: Den samme agenten, som launchd-daemon, for Mac med Apple-brikke og Mac med Intel.
---
## Krav

- En Mac med Apple-brikke (arm64) eller Intel (amd64). Under Rosetta velger skriptet likevel binærfilen for arm64.
- En administratorkonto (`sudo`).
- Utgående HTTPS til `hypha.s33d.fr`. Agenten åpner ingen nettverksport.
- En innsamlingsnøkkel: **Innstillinger › API-nøkler**, eller knappen **Opprett en nøkkel og sett den inn** på siden **Installer agenten**.

## Installer med én kommando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skriptet laster ned binærfilen, kontrollerer SHA-256-summen, skriver `/etc/hypha/hypha.yaml` (modus 600), installerer daemonen `fr.s33d.hypha-agent` i `/Library/LaunchDaemons` og starter den deretter. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` og `HYPHA_TLS_PIN` fungerer som på [Linux](/nb/docs/agent-linux/).

| Sti | Innhold |
|---|---|
| `/usr/local/bin/hypha-agent` | binærfilen |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | konfigurasjonen |
| `/var/lib/hypha` | tilstand og sendebuffer |
| `/var/log/hypha-agent.log` | agentens logg, som den selv roterer ved 10 MB |

Siden binærfilen lastes ned med `curl`, har den ikke noe karanteneattributt: Gatekeeper stopper den ikke.

## Kontroller

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Hva agenten samler inn på macOS

- Systemmetrikker hvert 15. sekund: CPU, minne, swap, volumer, I/O, nettverk, last, prosesser, åpne deskriptorer. Diskbruken leses på `/System/Volumes/Data`: volumene som macOS monterer for seg selv (forseglet system, VM, Preboot…), holdes utenfor.
- Et øyeblikksbilde av prosesser og nettverkstilkoblinger hvert minutt.
- Inventar ved oppstart, deretter hver 6. time: modell, serienummer, fastvare, brikke, minne, NVMe- og SATA-disker (`system_profiler`), macOS-versjon, formler og casks fra Homebrew, programmer i `/Applications`.
- Ventende oppdateringer: listen macOS beholder etter sin egen sjekk. Agenten spør aldri Apple.
- launchd-daemoner: en tredjeparts daemon i `/Library/LaunchDaemons` som skal holdes i gang (`KeepAlive`), og som blir funnet stoppet ved to avlesninger på rad, setter kontrollen `launchd.job` til kritisk. `checks.launchd_jobs` legger til daemoner som rapporteres ved hver avlesning. Apples daemoner overvåkes ikke.
- Porter som lytter på nettverket (kontrollen `defense.listeners`) og den oppdagede programvaren, som på Linux.

Det agenten ikke ser på macOS: den enhetlige loggen (ingen innsamling av systemlogger, ingen telling av mislykkede autentiseringer), ventetid på disk (`iowait`) og om det trengs en omstart etter en oppdatering, noe macOS ikke publiserer. Fjernhandlinger (starte en tjeneste på nytt) finnes ikke for launchd.

## Oppdater

- Skript: kjør installasjonskommandoen på nytt; bare en ny versjon starter daemonen på nytt.
- Automatisk: med `auto_update: true` følger agenten målversjonen som er satt i **Innstillinger › Agenter**, kontrollerer signaturen til binærfilen, erstatter den og avslutter; launchd starter den nye. Se [Serverpark og oppdateringer](/nb/docs/fleet/).

## Avinstaller

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Daemonen og binærfilen fjernes; konfigurasjon, tilstand og logg blir liggende. For å slette alt: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
