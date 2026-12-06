---
id: agent-windows
path: /nl/docs/agent-windows/
title: De agent installeren op Windows
nav: Windows
section: De agent installeren
order: 11
updated: 2026-11-19
description: Installeer hypha-agent op Windows en Windows Server met één PowerShell-opdracht; service, gebeurtenislogboeken, bijwerken en verwijderen.
lead: Een Windows-service, “Hypha Agent”, die prestatiemeters, gebeurtenislogboeken en services leest.
---
## Vereisten

- Windows Server 2016 of nieuwer, of Windows 10 en 11, 64-bits (amd64).
- PowerShell uitgevoerd **als beheerder**.
- Uitgaande HTTPS-toegang tot `hypha.s33d.fr`. De agent opent geen poort.
- Een ingestiesleutel (**Instellingen › API-sleutels**).

## Installeren met één opdracht

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Het begin van de regel schakelt TLS 1.2 in, dat PowerShell 5.1 op Windows Server 2016 en 2019 standaard mist. De pagina **Instellingen › Agent installeren** geeft deze opdracht kant-en-klaar om te plakken.

Het script downloadt `hypha-agent.exe` naar `C:\Program Files\Hypha`, controleert de SHA-256-som, schrijft `C:\ProgramData\Hypha\hypha.yaml` en installeert en start dan de service **Hypha Agent** (korte naam `HyphaAgent`), automatisch starten, account LocalSystem, herstart bij een fout.

De variabelen `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` en `HYPHA_TLS_PIN` (via `curl.exe`, Windows Server 2019 en nieuwer) werken zoals op [Linux](/nl/docs/agent-linux/#install-in-one-command).

## Controleren

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Wat de agent standaard verzamelt

- CPU, geheugen (inclusief toegewezen geheugen), wisselbestand, schijven, I/O, netwerk, processen.
- De gebeurtenislogboeken **Systeem** en **Toepassing** (lijst ingesteld en gefilterd door `logs.windows_eventlog`, zie [Windows](/nl/docs/windows/)).
- Prestatiemeters en WMI-query’s naar keuze, Active Directory-domeincontrollers en DNS-servers: zie [Windows](/nl/docs/windows/).
- Services: een gestopte service met automatische start wordt op Windows Server gemeld. Updateservices waarvan bekend is dat ze uit zichzelf stoppen, zijn uitgesloten; voeg de jouwe toe in `checks.windows_services_exclude`.
- Openstaande Windows-updates, klok (`w32tm`), certificaten van het computerarchief.
- IIS, SQL Server, Exchange en Hyper-V wanneer aanwezig. Zie [Integraties](/nl/docs/integrations/) en [Virtualisatie](/nl/docs/virtualization/).

Op een desktopeditie worden gestopte services standaard niet gemeld: stel `checks.windows_auto_services: always` in om ze te volgen.

## Antivirussoftware

Sommige antivirusproducten houden de eerste start van een onbekend uitvoerbaar bestand tegen of weigeren die. Als een installatie mislukt met “Toegang geweigerd”, sta dan `C:\Program Files\Hypha\hypha-agent.exe` toe.

Bij een automatische update voert de agent het binaire bestand dat in `C:\ProgramData\Hypha\update\` is gedownload eenmaal uit en wacht hij maximaal 3 minuten op een antwoord. Als het wordt geweigerd, langer wordt vastgehouden of in quarantaine wordt geplaatst, houdt de agent het oude binaire bestand en toont de pagina Agents **geblokkeerd door antivirus**. Sta die map toe in de antivirus, of voer het nieuwe binaire bestand eenmaal uit als beheerder en herstart dan de service **HyphaAgent**: er begint meteen een nieuwe poging. Anders probeert de agent het een uur later opnieuw, ten hoogste drie keer. Details: [Antivirus en automatische updates](/nl/docs/fleet/#antivirus-and-automatic-updates).

## Bijwerken

Voer de installatieopdracht opnieuw uit, of laat het serverpark zichzelf bijwerken met `auto_update: true`: zie [Serverpark en updates](/nl/docs/fleet/).

## Verwijderen

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

De service en het binaire bestand worden verwijderd. `C:\ProgramData\Hypha` (configuratie en status) blijft staan.
