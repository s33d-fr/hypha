---
id: agent-windows
path: /sk/docs/agent-windows/
title: Inštalácia agenta vo Windowse
nav: Windows
section: Inštalácia agenta
order: 11
updated: 2026-11-19
description: "Nainštalujte hypha-agent vo Windowse a Windows Serveri jedným príkazom PowerShellu; služba, protokoly udalostí, aktualizácia a odinštalovanie."
lead: Služba Windows „Hypha Agent“, ktorá číta počítadlá výkonu, protokoly udalostí a služby.
---
## Požiadavky

- Windows Server 2016 alebo novší, prípadne Windows 10 a 11, 64-bitový (amd64).
- PowerShell spustený **ako správca**.
- Odchádzajúci prístup HTTPS na `hypha.s33d.fr`. Agent neotvára žiadny port.
- Kľúč na príjem údajov (**Nastavenia › Kľúče API**).

## Inštalácia jedným príkazom

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Začiatok riadka zapína TLS 1.2, ktoré PowerShellu 5.1 vo Windows Serveri 2016 a 2019 predvolene chýba. Stránka **Nastavenia › Nainštalovať agenta** uvádza tento príkaz pripravený na vloženie.

Skript stiahne `hypha-agent.exe` do `C:\Program Files\Hypha`, overí jeho súčet SHA-256, zapíše `C:\ProgramData\Hypha\hypha.yaml`, potom nainštaluje a spustí službu **Hypha Agent** (krátky názov `HyphaAgent`) s automatickým spúšťaním, účtom LocalSystem a reštartom pri zlyhaní.

Premenné `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` a `HYPHA_TLS_PIN` (cez `curl.exe`, Windows Server 2019 a novší) fungujú rovnako ako v [Linuxe](/sk/docs/agent-linux/#install-in-one-command).

## Overenie

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Čo agent zbiera predvolene

- CPU, pamäť (vrátane potvrdenej pamäte), stránkovací súbor, disky, I/O, sieť, procesy.
- Protokoly udalostí **System** a **Application** (zoznam nastavuje a filtruje `logs.windows_eventlog`, pozrite [Windows](/sk/docs/windows/)).
- Počítadlá výkonu a dopyty WMI podľa vášho výberu, radiče domény Active Directory a servery DNS: pozrite [Windows](/sk/docs/windows/).
- Služby: zastavená automatická služba sa hlási vo Windows Serveri. Služby aktualizácií, o ktorých je známe, že sa samy zastavujú, sú vylúčené; svoje pridajte do `checks.windows_services_exclude`.
- Čakajúce aktualizácie Windows, hodiny (`w32tm`), certifikáty úložiska počítača.
- IIS, SQL Server, Exchange a Hyper-V, ak sú prítomné. Pozrite [Integrácie](/sk/docs/integrations/) a [Virtualizácia](/sk/docs/virtualization/).

V desktopovej edícii sa zastavené služby predvolene nehlásia: nastavte `checks.windows_auto_services: always`, ak ich chcete sledovať.

## Antivírusový softvér

Niektoré antivírusové produkty zadržia alebo odmietnu prvé spustenie programu, ktorý nepoznajú. Ak inštalácia zlyhá s hlásením „Prístup bol odmietnutý“, povoľte `C:\Program Files\Hypha\hypha-agent.exe`.

Pri automatickej aktualizácii agent raz spustí binárny súbor stiahnutý do `C:\ProgramData\Hypha\update\` a čaká až 3 minúty, kým odpovie. Ak je spustenie odmietnuté, zadržané dlhšie alebo je súbor v karanténe, agent ponechá starý binárny súbor a stránka Agenti ukáže **blokované antivírusom**. Povoľte tento priečinok v antivíruse, alebo nový binárny súbor raz spustite ako správca, a potom reštartujte službu **HyphaAgent**: nový pokus sa začne hneď. Inak to agent po hodine skúsi znova, najviac trikrát. Podrobnosti: [Antivírus a automatické aktualizácie](/sk/docs/fleet/#antivirus-and-automatic-updates).

## Aktualizácia

Spustite inštalačný príkaz znova, alebo nechajte flotilu aktualizovať sa samu pomocou `auto_update: true`: pozrite [Flotila a aktualizácie](/sk/docs/fleet/).

## Odinštalovanie

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Služba a binárny súbor sa odstránia. `C:\ProgramData\Hypha` (konfigurácia a stav) zostane na mieste.
