---
id: agent-linux
path: /nl/docs/agent-linux/
title: De agent installeren op Linux
nav: Linux
section: De agent installeren
order: 10
updated: 2026-11-19
description: Installeer hypha-agent op Linux met één opdracht of vanuit .deb- en .rpm-pakketten; controleer, werk bij en verwijder hem.
lead: Eén enkel binair bestand zonder afhankelijkheden, voor amd64 en arm64. Het draait als systemd-service en gebruikt minder dan één procent van een kern.
---
## Vereisten

- Een distributie met systemd, op amd64 of arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64-bits Raspberry Pi OS…).
- Uitgaande HTTPS-toegang tot `hypha.s33d.fr`, rechtstreeks of via een proxy. De agent opent geen poort op de host.
- Een ingestiesleutel: **Instellingen › API-sleutels**, of de knop **Een sleutel maken en invoegen** op de pagina **De agent installeren**.

## Installeren met één opdracht

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Het script downloadt het binaire bestand voor jouw architectuur, controleert de SHA-256-som, schrijft `/etc/hypha/hypha.yaml` (modus 600), installeert de unit `hypha-agent.service` en start die. Het stelt geen vragen en kan opnieuw worden uitgevoerd: dezelfde versie herstart de service niet.

Geaccepteerde variabelen:

| Variabele | Doel |
|---|---|
| `HYPHA_API_KEY` | ingestiesleutel, vereist bij de eerste installatie |
| `HYPHA_URL` | doelserver, standaard `https://hypha.s33d.fr`; je eigen adres bij zelf hosten |
| `HYPHA_TAGS` | tags die worden toegevoegd aan alles wat de agent verstuurt: `env:prod,role:web` of `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | hostnaam in HYPHA (standaard de systeemnaam) |
| `HYPHA_LANG` | Taal van het lokale logboek en van de opdrachtregel van de agent (`en`, `de`, `ja`…), ingesteld bij het aanmaken van het bestand; de opdracht weergegeven in **Instellingen › Agent installeren** gebruikt die van de interface; `fr` standaard |
| `HYPHA_FORCE_CONF` | `1` herschrijft `api_key` en `url` in een bestaande configuratie |
| `HYPHA_TLS_PIN` | zelf gehoste server met een zelfondertekend certificaat of een certificaat van een interne autoriteit: vingerafdruk `sha256//…` van zijn publieke sleutel, getoond in **Instellingen › Agent installeren**; de downloads controleren die en de configuratie bewaart hem (`tls_pin`) |

`HYPHA_TAGS` en `HYPHA_HOSTNAME` gelden alleen wanneer het bestand wordt gemaakt: een bestaande configuratie wordt nooit herschreven, behalve `api_key` en `url` met `HYPHA_FORCE_CONF=1`.

## Installeren vanuit een pakket

De pakketten `.deb` en `.rpm` worden naast het binaire bestand gepubliceerd, onder [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Het pakket installeert de voorbeeldconfiguratie. Stel `api_key` in in `/etc/hypha/hypha.yaml` en voer dan uit:

```bash
sudo systemctl start hypha-agent
```

Een agent die vanuit een pakket is geïnstalleerd, wordt door de pakketbeheerder bijgewerkt; het installatiescript weigert hem dan te vervangen.

## Controleren

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

De host verschijnt binnen een minuut onder **Infrastructuur**. **Instellingen › Agents** toont zijn versie, de status van elke collector en de laatste fout.

## Wat de agent standaard verzamelt

- Systeemmetrieken elke 15 seconden: CPU, geheugen, swap, schijven, I/O, netwerk, belasting, processen.
- Het systemd-journal (`journalctl`), hervat na de laatste geslaagde verzending.
- Elke minuut een momentopname van processen en netwerkverbindingen.
- Docker-containers als `/var/run/docker.sock` bestaat.
- Hardware- en software-inventaris bij het starten en daarna elke 6 uur.
- Mislukte systemd-units en achterstallige timers, openstaande updates, klok, certificaten, sensoren en SMART-schijven wanneer de tools aanwezig zijn.
- Gedetecteerde software: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix en de andere [integraties](/nl/docs/integrations/).

Alles wordt ingesteld in `/etc/hypha/hypha.yaml` en `/etc/hypha/conf.d/*.yaml`: zie de [configuratiereferentie](/nl/docs/configuration/).

## Rechten en voetafdruk

- De agent draait als `root` om elk logboek en de `/proc` van elk proces te lezen.
- De systemd-unit beveiligt hem: `/usr`, `/boot` en `/etc` zijn voor hem alleen-lezen, `/home` alleen-lezen, een privé-`/tmp`, geen escalatie van rechten; hij schrijft alleen onder `/var/lib/hypha`.
- Lage prioriteit (`Nice=10`, idle-I/O-klasse) en limieten voor het geval hij op hol slaat: 25% van één kern, 256 MB geheugen.
- Als de server onbereikbaar is, wachten de verzendingen in een buffer op schijf (standaard 256 MB) en gaan daarna alsnog weg.

## Bijwerken

- Script: voer de installatieopdracht opnieuw uit; alleen een nieuwe versie herstart de service.
- Automatisch: met `auto_update: true` volgt de agent de doelversie die in **Instellingen › Agents** is ingesteld en controleert hij de handtekening van elk binair bestand. Zie [Serverpark en updates](/nl/docs/fleet/).
- Pakket: `apt upgrade` of `dnf upgrade` na het downloaden van het nieuwe pakket.

## Verwijderen

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

De configuratie (`/etc/hypha`) en de status (`/var/lib/hypha`) blijven bewaard. Om alles te wissen: `sudo rm -rf /etc/hypha /var/lib/hypha`. Een agent die vanuit een pakket is geïnstalleerd, verwijder je met `apt remove hypha-agent` of `dnf remove hypha-agent`.
