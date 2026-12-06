---
id: agent-windows
path: /nb/docs/agent-windows/
title: Installer agenten på Windows
nav: Windows
section: Installer agenten
order: 11
updated: 2026-11-19
description: Installer hypha-agent på Windows og Windows Server med én PowerShell-kommando; tjeneste, hendelseslogger, oppdatering og avinstallering.
lead: En Windows-tjeneste, «Hypha Agent», som leser ytelsestellere, hendelseslogger og tjenester.
---
## Krav

- Windows Server 2016 eller nyere, eller Windows 10 og 11, 64-biters (amd64).
- PowerShell kjørt **som administrator**.
- Utgående HTTPS-tilgang til `hypha.s33d.fr`. Agenten åpner ingen port.
- En innsamlingsnøkkel (**Innstillinger › API-nøkler**).

## Installer med én kommando

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Begynnelsen av linjen aktiverer TLS 1.2, som PowerShell 5.1 mangler som standard på Windows Server 2016 og 2019. Siden **Innstillinger › Installer agenten** gir denne kommandoen klar til å lime inn.

Skriptet laster ned `hypha-agent.exe` til `C:\Program Files\Hypha`, kontrollerer SHA-256-summen, skriver `C:\ProgramData\Hypha\hypha.yaml`, og installerer og starter deretter tjenesten **Hypha Agent** (kortnavn `HyphaAgent`), automatisk start, LocalSystem-konto, startes på nytt ved feil.

Variablene `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` og `HYPHA_TLS_PIN` (via `curl.exe`, Windows Server 2019 og nyere) fungerer som på [Linux](/nb/docs/agent-linux/#install-in-one-command).

## Kontroller

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Hva agenten samler inn som standard

- CPU, minne (inkludert allokert minne), sidefil, disker, I/O, nettverk, prosesser.
- Hendelsesloggene **System** og **Application** (listen settes og filtreres av `logs.windows_eventlog`, se [Windows](/nb/docs/windows/)).
- Ytelsestellere og WMI-spørringer etter eget valg, Active Directory-domenekontrollere og DNS-servere: se [Windows](/nb/docs/windows/).
- Tjenester: en stoppet automatisk tjeneste rapporteres på Windows Server. Oppdateringstjenester som er kjent for å stoppe av seg selv, er utelatt; legg til dine egne i `checks.windows_services_exclude`.
- Ventende Windows-oppdateringer, klokke (`w32tm`), sertifikater i maskinens sertifikatlager.
- IIS, SQL Server, Exchange og Hyper-V når de finnes. Se [Integrasjoner](/nb/docs/integrations/) og [Virtualisering](/nb/docs/virtualization/).

På en klientutgave rapporteres ikke stoppede tjenester som standard: sett `checks.windows_auto_services: always` for å følge dem.

## Antivirusprogramvare

Noen antivirusprodukter holder tilbake eller nekter den første kjøringen av en kjørbar fil de ikke kjenner. Hvis en installasjon feiler med «Access denied», tillat `C:\Program Files\Hypha\hypha-agent.exe`.

Under en automatisk oppdatering kjører agenten binærfilen som er lastet ned til `C:\ProgramData\Hypha\update\` én gang og venter i opptil 3 minutter på at den svarer. Hvis den nektes, holdes tilbake lenger eller settes i karantene, beholder agenten den gamle binærfilen, og Agenter-siden viser **blokkert av antivirus**. Tillat den mappen i antivirusprogrammet, eller kjør den nye binærfilen én gang som administrator, og start deretter tjenesten **HyphaAgent** på nytt: et nytt forsøk starter med en gang. Ellers prøver agenten på nytt en time senere, høyst tre ganger. Detaljer: [Antivirus og automatiske oppdateringer](/nb/docs/fleet/#antivirus-and-automatic-updates).

## Oppdater

Kjør installasjonskommandoen på nytt, eller la serverparken oppdatere seg selv med `auto_update: true`: se [Serverpark og oppdateringer](/nb/docs/fleet/).

## Avinstaller

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Tjenesten og binærfilen fjernes. `C:\ProgramData\Hypha` (konfigurasjon og tilstand) blir liggende.
