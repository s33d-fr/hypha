---
id: agent-macos
path: /nl/docs/agent-macos/
title: De agent installeren op macOS
nav: macOS
section: De agent installeren
order: 11
updated: 2026-12-04
description: Installeer hypha-agent op macOS met één opdracht, als launchd-daemon; wat hij verzamelt en hoe je hem controleert, bijwerkt en verwijdert.
lead: Dezelfde agent, als launchd-daemon, voor Macs met Apple-chip en Intel-Macs.
---
## Vereisten

- Een Mac met Apple-chip (arm64) of Intel (amd64). Onder Rosetta kiest het script toch het arm64-binaire bestand.
- Een beheerdersaccount (`sudo`).
- Uitgaand HTTPS-verkeer naar `hypha.s33d.fr`. De agent opent geen netwerkpoort.
- Een ingestiesleutel: **Instellingen › API-sleutels**, of de knop **Een sleutel maken en invoegen** op de pagina **De agent installeren**.

## Installeren met één opdracht

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Het script downloadt het binaire bestand, controleert de SHA-256-som, schrijft `/etc/hypha/hypha.yaml` (modus 600), installeert de daemon `fr.s33d.hypha-agent` in `/Library/LaunchDaemons` en start die daarna. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` en `HYPHA_TLS_PIN` werken zoals op [Linux](/nl/docs/agent-linux/).

| Pad | Inhoud |
|---|---|
| `/usr/local/bin/hypha-agent` | het binaire bestand |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | de configuratie |
| `/var/lib/hypha` | status en verzendbuffer |
| `/var/log/hypha-agent.log` | het logboek van de agent, dat hij zelf roteert bij 10 MB |

Omdat het binaire bestand met `curl` is gedownload, heeft het geen quarantaine-attribuut: Gatekeeper houdt het niet tegen.

## Controleren

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Wat de agent op macOS verzamelt

- Systeemmetrieken elke 15 seconden: CPU, geheugen, swap, volumes, I/O, netwerk, belasting, processen, open descriptors. Het schijfgebruik wordt gelezen op `/System/Volumes/Data`: de volumes die macOS voor zichzelf koppelt (verzegeld systeem, VM, Preboot…) blijven buiten beschouwing.
- Elke minuut een momentopname van processen en netwerkverbindingen.
- Inventaris bij het starten en daarna elke 6 uur: model, serienummer, firmware, chip, geheugen, NVMe- en SATA-schijven (`system_profiler`), macOS-versie, Homebrew-formules en -casks, apps in `/Applications`.
- Openstaande updates: de lijst die macOS na zijn eigen controle bijhoudt. De agent vraagt nooit iets aan Apple.
- launchd-daemons: een daemon van derden in `/Library/LaunchDaemons` die moet blijven draaien (`KeepAlive`) en bij twee uitlezingen op rij gestopt wordt aangetroffen, zet de controle `launchd.job` op kritiek. `checks.launchd_jobs` voegt daemons toe waarvan de status bij elke uitlezing wordt gemeld. De daemons van Apple worden niet bewaakt.
- Poorten die op het netwerk luisteren (controle `defense.listeners`) en de gedetecteerde software, zoals op Linux.

Wat de agent op macOS niet ziet: het uniforme logboek (geen verzameling van de systeemlogboeken, geen telling van mislukte authenticaties), de wachttijd op de schijf (`iowait`) en of er na een update een herstart nodig is, wat macOS niet publiceert. Acties op afstand (een service herstarten) bestaan niet voor launchd.

## Bijwerken

- Script: voer de installatieopdracht opnieuw uit; alleen een nieuwe versie herstart de daemon.
- Automatisch: met `auto_update: true` volgt de agent de doelversie die in **Instellingen › Agents** is ingesteld, controleert hij de handtekening van het binaire bestand, vervangt hij het en sluit hij af; launchd start het nieuwe. Zie [Serverpark en updates](/nl/docs/fleet/).

## Verwijderen

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

De daemon en het binaire bestand worden verwijderd; configuratie, status en logboek blijven bewaard. Om alles te wissen: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
