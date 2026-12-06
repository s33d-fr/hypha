---
id: agent-macos
path: /sv/docs/agent-macos/
title: Installera agenten på macOS
nav: macOS
section: Installera agenten
order: 11
updated: 2026-12-04
description: Installera hypha-agent på macOS med ett kommando, som launchd-daemon; vad den samlar in, kontrollera, uppdatera och avinstallera.
lead: Samma agent, som launchd-daemon, för Mac med Apple-chip och Mac med Intel.
---
## Krav

- En Mac med Apple-chip (arm64) eller Intel (amd64). Under Rosetta väljer skriptet ändå binärfilen för arm64.
- Ett administratörskonto (`sudo`).
- Utgående HTTPS till `hypha.s33d.fr`. Agenten öppnar ingen nätverksport.
- En inmatningsnyckel: **Inställningar › API-nycklar**, eller knappen **Skapa en nyckel och lägg in den** på sidan **Installera agenten**.

## Installera med ett kommando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skriptet laddar ned binärfilen, kontrollerar dess SHA-256-summa, skriver `/etc/hypha/hypha.yaml` (läge 600), installerar daemonen `fr.s33d.hypha-agent` i `/Library/LaunchDaemons` och startar den sedan. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` och `HYPHA_TLS_PIN` fungerar som på [Linux](/sv/docs/agent-linux/).

| Sökväg | Innehåll |
|---|---|
| `/usr/local/bin/hypha-agent` | binärfilen |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | konfigurationen |
| `/var/lib/hypha` | tillstånd och sändbuffert |
| `/var/log/hypha-agent.log` | agentens logg, som den själv roterar vid 10 MB |

Eftersom binärfilen laddas ned med `curl` har den inget karantänattribut: Gatekeeper stoppar den inte.

## Kontrollera

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Vad agenten samlar in på macOS

- Systemets mätvärden var 15:e sekund: CPU, minne, swap, volymer, I/O, nätverk, belastning, processer, öppna deskriptorer. Diskanvändningen läses på `/System/Volumes/Data`: de volymer som macOS monterar för egen räkning (förseglat system, VM, Preboot…) räknas inte med.
- En ögonblicksbild av processer och nätverksanslutningar varje minut.
- Inventering vid start och sedan var 6:e timme: modell, serienummer, firmware, chip, minne, NVMe- och SATA-diskar (`system_profiler`), macOS-version, formler och casks från Homebrew, program i `/Applications`.
- Väntande uppdateringar: listan som macOS behåller efter sin egen kontroll. Agenten frågar aldrig Apple.
- launchd-daemoner: en daemon från tredje part i `/Library/LaunchDaemons` som ska hållas igång (`KeepAlive`) och som hittas stoppad vid två avläsningar i rad försätter kontrollen `launchd.job` i kritiskt läge. `checks.launchd_jobs` lägger till daemoner vars tillstånd rapporteras vid varje avläsning. Apples daemoner övervakas inte.
- Portar som lyssnar på nätverket (kontrollen `defense.listeners`) och den identifierade programvaran, som på Linux.

Det agenten inte ser på macOS: den enhetliga loggen (ingen insamling av systemloggar, ingen räkning av misslyckade autentiseringar), diskväntan (`iowait`) och om en omstart behövs efter en uppdatering, något som macOS inte publicerar. Fjärråtgärder (starta om en tjänst) finns inte för launchd.

## Uppdatera

- Skript: kör installationskommandot igen; bara en ny version startar om daemonen.
- Automatiskt: med `auto_update: true` följer agenten målversionen som anges i **Inställningar › Agenter**, kontrollerar binärfilens signatur, ersätter den och avslutas; launchd startar den nya. Se [Serverpark och uppdateringar](/sv/docs/fleet/).

## Avinstallera

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Daemonen och binärfilen tas bort; konfiguration, tillstånd och logg ligger kvar. För att radera allt: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
