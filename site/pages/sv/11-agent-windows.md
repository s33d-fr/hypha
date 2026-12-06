---
id: agent-windows
path: /sv/docs/agent-windows/
title: Installera agenten på Windows
nav: Windows
section: Installera agenten
order: 11
updated: 2026-11-19
description: Installera hypha-agent på Windows och Windows Server med ett enda PowerShell-kommando; tjänst, händelseloggar, uppdatering och avinstallation.
lead: En Windows-tjänst, ”Hypha Agent”, som läser prestandaräknare, händelseloggar och tjänster.
---
## Krav

- Windows Server 2016 eller senare, eller Windows 10 och 11, 64-bitars (amd64).
- PowerShell körd **som administratör**.
- Utgående HTTPS-åtkomst till `hypha.s33d.fr`. Agenten öppnar ingen port.
- En inmatningsnyckel (**Inställningar › API-nycklar**).

## Installera med ett kommando

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Början av raden aktiverar TLS 1.2, som PowerShell 5.1 saknar som standard på Windows Server 2016 och 2019. Sidan **Inställningar › Installera agenten** ger det här kommandot färdigt att klistra in.

Skriptet laddar ned `hypha-agent.exe` till `C:\Program Files\Hypha`, kontrollerar dess SHA-256-summa, skriver `C:\ProgramData\Hypha\hypha.yaml` och installerar och startar sedan tjänsten **Hypha Agent** (kortnamn `HyphaAgent`), automatisk start, kontot LocalSystem, startas om vid fel.

Variablerna `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` och `HYPHA_TLS_PIN` (via `curl.exe`, Windows Server 2019 och senare) fungerar som på [Linux](/sv/docs/agent-linux/#install-in-one-command).

## Kontrollera

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Vad agenten samlar in som standard

- CPU, minne (inklusive allokerat minne), sidfil, diskar, I/O, nätverk, processer.
- Händelseloggarna **System** och **Application** (listan anges och filtreras av `logs.windows_eventlog`, se [Windows](/sv/docs/windows/)).
- Prestandaräknare och WMI-frågor som du väljer, Active Directory-domänkontrollanter och DNS-servrar: se [Windows](/sv/docs/windows/).
- Tjänster: en stoppad tjänst med automatisk start rapporteras på Windows Server. Uppdateringstjänster som är kända för att stanna av sig själva är undantagna; lägg till dina egna i `checks.windows_services_exclude`.
- Väntande Windows-uppdateringar, klocka (`w32tm`), certifikat i datorns arkiv.
- IIS, SQL Server, Exchange och Hyper-V när de finns. Se [Integrationer](/sv/docs/integrations/) och [Virtualisering](/sv/docs/virtualization/).

På en skrivbordsutgåva rapporteras stoppade tjänster inte som standard: ange `checks.windows_auto_services: always` för att följa dem.

## Antivirusprogram

Vissa antivirusprodukter håller kvar eller vägrar den första starten av en körbar fil som de inte känner till. Om en installation misslyckas med ”Åtkomst nekad”, tillåt `C:\Program Files\Hypha\hypha-agent.exe`.

Vid en automatisk uppdatering kör agenten binärfilen som laddats ned till `C:\ProgramData\Hypha\update\` en gång och väntar upp till 3 minuter på att den ska svara. Om den vägras, hålls kvar längre eller sätts i karantän behåller agenten den gamla binärfilen och sidan Agenter visar **blockerad av antivirus**. Tillåt den mappen i antivirusprogrammet, eller kör den nya binärfilen en gång som administratör och starta sedan om tjänsten **HyphaAgent**: ett nytt försök startar direkt. Annars försöker agenten igen en timme senare, högst tre gånger. Detaljer: [Antivirus och automatiska uppdateringar](/sv/docs/fleet/#antivirus-and-automatic-updates).

## Uppdatera

Kör installationskommandot igen, eller låt serverparken uppdatera sig själv med `auto_update: true`: se [Serverpark och uppdateringar](/sv/docs/fleet/).

## Avinstallera

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Tjänsten och binärfilen tas bort. `C:\ProgramData\Hypha` (konfiguration och tillstånd) finns kvar.
