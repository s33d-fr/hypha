---
id: agent-windows
path: /hr/docs/agent-windows/
title: Instalacija agenta na Windowsu
nav: Windows
section: Instalacija agenta
order: 11
updated: 2026-11-19
description: Instalirajte hypha-agent na Windows i Windows Server jednom PowerShell naredbom; servis, dnevnici događaja, ažuriranje i uklanjanje.
lead: Windows servis „Hypha Agent“ koji čita brojače performansi, dnevnike događaja i servise.
---
## Zahtjevi

- Windows Server 2016 ili noviji, odnosno Windows 10 i 11, 64-bitni (amd64).
- PowerShell pokrenut **kao administrator**.
- Odlazni HTTPS pristup prema `hypha.s33d.fr`. Agent ne otvara nijedan port.
- Ključ za unos (**Postavke › API ključevi**).

## Instalacija jednom naredbom

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Početak retka uključuje TLS 1.2, kojeg PowerShell 5.1 na Windows Serveru 2016 i 2019 nema prema zadanim postavkama. Stranica **Postavke › Instalirajte agenta** daje ovu naredbu spremnu za lijepljenje.

Skripta preuzima `hypha-agent.exe` u `C:\Program Files\Hypha`, provjerava njegov SHA-256 zbroj, zapisuje `C:\ProgramData\Hypha\hypha.yaml`, zatim instalira i pokreće servis **Hypha Agent** (kratki naziv `HyphaAgent`), automatsko pokretanje, račun LocalSystem, ponovno pokretanje u slučaju pada.

Varijable `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` i `HYPHA_TLS_PIN` (preko `curl.exe`, Windows Server 2019 i noviji) rade kao na [Linuxu](/hr/docs/agent-linux/#install-in-one-command).

## Provjera

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Što agent prikuplja prema zadanim postavkama

- CPU, memorija (uključujući predanu memoriju), datoteka stranica, diskovi, I/O, mreža, procesi.
- Dnevnici događaja **System** i **Application** (popis zadaje i filtrira `logs.windows_eventlog`, pogledajte [Windows](/hr/docs/windows/)).
- Brojači performansi i WMI upiti po vašem izboru, kontroleri domene Active Directory i DNS poslužitelji: pogledajte [Windows](/hr/docs/windows/).
- Servisi: zaustavljeni automatski servis prijavljuje se na Windows Serveru. Servisi ažuriranja za koje je poznato da se sami zaustavljaju isključeni su; svoje dodajte u `checks.windows_services_exclude`.
- Čekajuća Windows ažuriranja, sat (`w32tm`), certifikati pohrane računala.
- IIS, SQL Server, Exchange i Hyper-V kad su prisutni. Pogledajte [Integracije](/hr/docs/integrations/) i [Virtualizacija](/hr/docs/virtualization/).

Na desktop izdanju zaustavljeni se servisi prema zadanim postavkama ne prijavljuju: postavite `checks.windows_auto_services: always` da biste ih pratili.

## Antivirusni softver

Neki antivirusni proizvodi zadržavaju ili odbijaju prvo pokretanje izvršne datoteke koju ne poznaju. Ako instalacija ne uspije s „Access denied“, dopustite `C:\Program Files\Hypha\hypha-agent.exe`.

Tijekom automatskog ažuriranja agent jednom pokreće izvršnu datoteku preuzetu u `C:\ProgramData\Hypha\update\` i čeka do 3 minute da odgovori. Ako je odbijena, dulje zadržana ili stavljena u karantenu, agent zadržava staru izvršnu datoteku, a stranica Agenti prikazuje **blokirano antivirusom**. Dopustite tu mapu u antivirusu ili jednom pokrenite novu izvršnu datoteku kao administrator, zatim ponovno pokrenite servis **HyphaAgent**: novi pokušaj počinje odmah. Inače agent pokušava ponovno nakon sat vremena, najviše tri puta. Pojedinosti: [Antivirus i automatska ažuriranja](/hr/docs/fleet/#antivirus-and-automatic-updates).

## Ažuriranje

Ponovno pokrenite instalacijsku naredbu ili pustite da se flota ažurira sama s `auto_update: true`: pogledajte [Flota i ažuriranja](/hr/docs/fleet/).

## Uklanjanje

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Servis i izvršna datoteka uklanjaju se. `C:\ProgramData\Hypha` (konfiguracija i stanje) ostaje na mjestu.
