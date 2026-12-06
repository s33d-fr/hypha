---
id: agent-windows
path: /cs/docs/agent-windows/
title: Instalace agenta ve Windows
nav: Windows
section: Instalace agenta
order: 11
updated: 2026-11-19
description: "Nainstalujte hypha-agent ve Windows a Windows Serveru jedním příkazem PowerShellu; služba, protokoly událostí, aktualizace a odinstalace."
lead: Služba Windows „Hypha Agent“, která čte čítače výkonu, protokoly událostí a služby.
---
## Požadavky

- Windows Server 2016 nebo novější, případně Windows 10 a 11, 64bitový (amd64).
- PowerShell spuštěný **jako správce**.
- Odchozí přístup HTTPS na `hypha.s33d.fr`. Agent neotevírá žádný port.
- Klíč pro příjem dat (**Nastavení › Klíče API**).

## Instalace jedním příkazem

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Začátek řádku zapíná TLS 1.2, které PowerShellu 5.1 ve Windows Serveru 2016 a 2019 ve výchozím stavu chybí. Stránka **Nastavení › Nainstalovat agenta** uvádí tento příkaz připravený ke vložení.

Skript stáhne `hypha-agent.exe` do `C:\Program Files\Hypha`, ověří jeho součet SHA-256, zapíše `C:\ProgramData\Hypha\hypha.yaml`, poté nainstaluje a spustí službu **Hypha Agent** (krátký název `HyphaAgent`) s automatickým spouštěním, účtem LocalSystem a restartem při selhání.

Proměnné `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` a `HYPHA_TLS_PIN` (přes `curl.exe`, Windows Server 2019 a novější) fungují stejně jako v [Linuxu](/cs/docs/agent-linux/#install-in-one-command).

## Ověření

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Co agent sbírá ve výchozím stavu

- CPU, paměť (včetně potvrzené paměti), stránkovací soubor, disky, I/O, síť, procesy.
- Protokoly událostí **System** a **Application** (seznam nastavuje a filtruje `logs.windows_eventlog`, viz [Windows](/cs/docs/windows/)).
- Čítače výkonu a dotazy WMI podle vašeho výběru, řadiče domény Active Directory a servery DNS: viz [Windows](/cs/docs/windows/).
- Služby: zastavená automatická služba se hlásí ve Windows Serveru. Služby aktualizací, o nichž je známo, že se samy zastavují, jsou vyloučeny; své přidejte do `checks.windows_services_exclude`.
- Čekající aktualizace Windows, hodiny (`w32tm`), certifikáty úložiště počítače.
- IIS, SQL Server, Exchange a Hyper-V, pokud jsou přítomny. Viz [Integrace](/cs/docs/integrations/) a [Virtualizace](/cs/docs/virtualization/).

V desktopové edici se zastavené služby ve výchozím stavu nehlásí: nastavte `checks.windows_auto_services: always`, chcete-li je sledovat.

## Antivirový software

Některé antivirové produkty zadrží nebo odmítnou první spuštění programu, který neznají. Selže-li instalace s hlášením „Přístup byl odepřen“, povolte `C:\Program Files\Hypha\hypha-agent.exe`.

Při automatické aktualizaci agent jednou spustí binární soubor stažený do `C:\ProgramData\Hypha\update\` a čeká až 3 minuty, než odpoví. Je-li spuštění odmítnuto, zadrženo déle nebo je soubor v karanténě, agent ponechá starý binární soubor a stránka Agenti ukáže **blokováno antivirem**. Povolte tuto složku v antiviru, nebo nový binární soubor jednou spusťte jako správce, a poté restartujte službu **HyphaAgent**: nový pokus začne hned. Jinak to agent po hodině zkusí znovu, nejvýše třikrát. Podrobnosti: [Antivirus a automatické aktualizace](/cs/docs/fleet/#antivirus-and-automatic-updates).

## Aktualizace

Spusťte instalační příkaz znovu, nebo nechte flotilu aktualizovat se samu pomocí `auto_update: true`: viz [Flotila a aktualizace](/cs/docs/fleet/).

## Odinstalace

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Služba a binární soubor se odstraní. `C:\ProgramData\Hypha` (konfigurace a stav) zůstane na místě.
