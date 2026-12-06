---
id: agent-windows
path: /ro/docs/agent-windows/
title: Instalarea agentului pe Windows
nav: Windows
section: Instalarea agentului
order: 11
updated: 2026-11-19
description: Instalează hypha-agent pe Windows și Windows Server cu o singură comandă PowerShell; serviciu, jurnale de evenimente, actualizare și dezinstalare.
lead: Un serviciu Windows, „Hypha Agent”, care citește contoare de performanță, jurnale de evenimente și servicii.
---
## Cerințe

- Windows Server 2016 sau mai nou, ori Windows 10 și 11, pe 64 de biți (amd64).
- PowerShell rulat **ca administrator**.
- Acces HTTPS de ieșire către `hypha.s33d.fr`. Agentul nu deschide niciun port.
- O cheie de ingestie (**Setări › Chei API**).

## Instalare cu o singură comandă

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Începutul liniei activează TLS 1.2, care lipsește implicit din PowerShell 5.1 pe Windows Server 2016 și 2019. Pagina **Setări › Instalează agentul** îți dă această comandă gata de lipit.

Scriptul descarcă `hypha-agent.exe` în `C:\Program Files\Hypha`, îi verifică suma SHA-256, scrie `C:\ProgramData\Hypha\hypha.yaml`, apoi instalează și pornește serviciul **Hypha Agent** (nume scurt `HyphaAgent`), cu pornire automată, cont LocalSystem, repornit în caz de eroare.

Variabilele `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` și `HYPHA_TLS_PIN` (prin `curl.exe`, Windows Server 2019 și mai nou) funcționează ca pe [Linux](/ro/docs/agent-linux/#install-in-one-command).

## Verificare

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Ce colectează agentul implicit

- CPU, memorie (inclusiv memoria angajată), fișier de paginare, discuri, I/O, rețea, procese.
- Jurnalele de evenimente **System** și **Application** (lista este setată și filtrată de `logs.windows_eventlog`, vezi [Windows](/ro/docs/windows/)).
- Contoare de performanță și interogări WMI la alegerea ta, controlere de domeniu Active Directory și servere DNS: vezi [Windows](/ro/docs/windows/).
- Servicii: pe Windows Server este raportat un serviciu automat oprit. Serviciile de actualizare cunoscute că se opresc singure sunt excluse; adaugă-le pe ale tale în `checks.windows_services_exclude`.
- Actualizări Windows în așteptare, ceas (`w32tm`), certificatele din magazinul computerului.
- IIS, SQL Server, Exchange și Hyper-V, când sunt prezente. Vezi [Integrări](/ro/docs/integrations/) și [Virtualizare](/ro/docs/virtualization/).

Pe o ediție desktop, serviciile oprite nu sunt raportate implicit: setează `checks.windows_auto_services: always` ca să le urmărești.

## Software antivirus

Unele produse antivirus rețin sau refuză prima lansare a unui executabil necunoscut lor. Dacă o instalare eșuează cu „Acces refuzat”, permite `C:\Program Files\Hypha\hypha-agent.exe`.

La o actualizare automată, agentul rulează o dată binarul descărcat în `C:\ProgramData\Hypha\update\` și așteaptă până la 3 minute un răspuns de la el. Dacă este refuzat, reținut mai mult sau pus în carantină, agentul păstrează binarul vechi, iar pagina Agenți afișează **blocat de antivirus**. Permite acest dosar în antivirus sau rulează o dată binarul nou ca administrator, apoi repornește serviciul **HyphaAgent**: o nouă încercare începe imediat. Altfel, agentul încearcă din nou peste o oră, de cel mult trei ori. Detalii: [Antivirus și actualizări automate](/ro/docs/fleet/#antivirus-and-automatic-updates).

## Actualizare

Rulează din nou comanda de instalare sau lasă flota să se actualizeze singură cu `auto_update: true`: vezi [Flotă și actualizări](/ro/docs/fleet/).

## Dezinstalare

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Serviciul și binarul sunt șterse. `C:\ProgramData\Hypha` (configurația și starea) rămâne pe loc.
