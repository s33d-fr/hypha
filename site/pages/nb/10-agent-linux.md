---
id: agent-linux
path: /nb/docs/agent-linux/
title: Installer agenten på Linux
nav: Linux
section: Installer agenten
order: 10
updated: 2026-11-19
description: Installer hypha-agent på Linux med én kommando, eller fra .deb- og .rpm-pakker; kontroller, oppdater og avinstaller den.
lead: Én enkelt binærfil uten avhengigheter, for amd64 og arm64. Den kjører som en systemd-tjeneste og bruker under én prosent av en kjerne.
---
## Krav

- En distribusjon med systemd, på amd64 eller arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64-biters Raspberry Pi OS …).
- Utgående HTTPS-tilgang til `hypha.s33d.fr`, direkte eller via en proxy. Agenten åpner ingen port på verten.
- En innsamlingsnøkkel: **Innstillinger › API-nøkler**, eller knappen **Opprett en nøkkel og sett den inn** på siden **Installer agenten**.

## Installer med én kommando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skriptet laster ned binærfilen for arkitekturen din, kontrollerer SHA-256-summen, skriver `/etc/hypha/hypha.yaml` (modus 600), installerer enheten `hypha-agent.service` og starter den. Det stiller ingen spørsmål og kan kjøres på nytt: samme versjon starter ikke tjenesten på nytt.

Godtatte variabler:

| Variabel | Formål |
|---|---|
| `HYPHA_API_KEY` | innsamlingsnøkkel, påkrevd ved første installasjon |
| `HYPHA_URL` | målserver, som standard `https://hypha.s33d.fr`; din egen adresse ved egendrift |
| `HYPHA_TAGS` | tagger som legges til alt agenten sender: `env:prod,role:web` eller `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | vertsnavn i HYPHA (som standard systemets navn) |
| `HYPHA_LANG` | Språk for den lokale loggen og for agentens kommandolinje (`en`, `de`, `ja`…), satt da filen opprettes; kommandoen som vises i **Innstillinger › Installere agenten** bruker språket til grensesnittet; `fr` som standard |
| `HYPHA_FORCE_CONF` | `1` skriver om `api_key` og `url` i en eksisterende konfigurasjon |
| `HYPHA_TLS_PIN` | egendriftet server med selvsignert sertifikat eller sertifikat fra en intern autoritet: `sha256//…`-fingeravtrykket til den offentlige nøkkelen, vist i **Innstillinger › Installer agenten**; nedlastingene kontrollerer det, og konfigurasjonen beholder det (`tls_pin`) |

`HYPHA_TAGS` og `HYPHA_HOSTNAME` gjelder bare når filen opprettes: en eksisterende konfigurasjon skrives aldri om, bortsett fra `api_key` og `url` med `HYPHA_FORCE_CONF=1`.

## Installer fra en pakke

Pakkene `.deb` og `.rpm` publiseres ved siden av binærfilen, under [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Pakken installerer eksempelkonfigurasjonen. Sett `api_key` i `/etc/hypha/hypha.yaml`, og deretter:

```bash
sudo systemctl start hypha-agent
```

En agent installert fra en pakke oppdateres av pakkebehandleren; installasjonsskriptet nekter da å erstatte den.

## Kontroller

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Verten dukker opp under **Infrastruktur** i løpet av et minutt. **Innstillinger › Agenter** viser versjonen, tilstanden til hver innsamler og den siste feilen.

## Hva agenten samler inn som standard

- Systemmetrikker hvert 15. sekund: CPU, minne, swap, disker, I/O, nettverk, belastning, prosesser.
- Systemd-journalen (`journalctl`), gjenopptatt fra siste vellykkede sending.
- Et øyeblikksbilde av prosesser og nettverkstilkoblinger hvert minutt.
- Docker-containere hvis `/var/run/docker.sock` finnes.
- Maskinvare- og programvareinventar ved oppstart, deretter hver 6. time.
- Systemd-enheter som har feilet og forsinkede timere, ventende oppdateringer, klokke, sertifikater, sensorer og SMART-disker når verktøyene er til stede.
- Oppdaget programvare: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix og de andre [integrasjonene](/nb/docs/integrations/).

Alt settes i `/etc/hypha/hypha.yaml` og `/etc/hypha/conf.d/*.yaml`: se [konfigurasjonsreferansen](/nb/docs/configuration/).

## Rettigheter og ressursbruk

- Agenten kjører som `root` for å lese alle logger og `/proc` for hver prosess.
- Systemd-enheten herder den: `/usr`, `/boot` og `/etc` skrivebeskyttet for den, `/home` skrivebeskyttet, privat `/tmp`, ingen rettighetseskalering; den skriver bare under `/var/lib/hypha`.
- Lav prioritet (`Nice=10`, ledig I/O-klasse) og tak i tilfelle uhemmet bruk: 25 % av én kjerne, 256 MB minne.
- Hvis serveren ikke kan nås, venter sendingene i en diskbuffer (256 MB som standard), og går så ut igjen.

## Oppdater

- Skript: kjør installasjonskommandoen på nytt; bare en ny versjon starter tjenesten på nytt.
- Automatisk: med `auto_update: true` følger agenten målversjonen som er satt i **Innstillinger › Agenter**, og kontrollerer signaturen til hver binærfil. Se [Serverpark og oppdateringer](/nb/docs/fleet/).
- Pakke: `apt upgrade` eller `dnf upgrade` etter at du har lastet ned den nye pakken.

## Avinstaller

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Konfigurasjonen (`/etc/hypha`) og tilstanden (`/var/lib/hypha`) beholdes. For å slette alt: `sudo rm -rf /etc/hypha /var/lib/hypha`. En agent installert fra en pakke fjernes med `apt remove hypha-agent` eller `dnf remove hypha-agent`.
