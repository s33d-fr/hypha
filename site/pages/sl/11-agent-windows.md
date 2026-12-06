---
id: agent-windows
path: /sl/docs/agent-windows/
title: Namestitev agenta v Windows
nav: Windows
section: Namestitev agenta
order: 11
updated: 2026-11-19
description: Namestite hypha-agent v Windows in Windows Server z enim ukazom PowerShell; storitev, dnevniki dogodkov, posodobitev in odstranitev.
lead: Storitev Windows „Hypha Agent“, ki bere števce zmogljivosti, dnevnike dogodkov in storitve.
---
## Zahteve

- Windows Server 2016 ali novejši oziroma Windows 10 in 11, 64-bitni (amd64).
- PowerShell, zagnan **kot skrbnik**.
- Odhodni dostop HTTPS do `hypha.s33d.fr`. Agent ne odpre nobenih vrat.
- Ključ za zajem (**Nastavitve › Ključi API**).

## Namestitev z enim ukazom

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Začetek vrstice omogoči TLS 1.2, ki ga PowerShell 5.1 v sistemih Windows Server 2016 in 2019 privzeto nima. Stran **Nastavitve › Namestite agenta** ta ukaz prikaže pripravljen za lepljenje.

Skripta prenese `hypha-agent.exe` v `C:\Program Files\Hypha`, preveri njegovo vsoto SHA-256, zapiše `C:\ProgramData\Hypha\hypha.yaml`, nato namesti in zažene storitev **Hypha Agent** (kratko ime `HyphaAgent`), samodejni zagon, račun LocalSystem, ob napaki ponovno zagnana.

Spremenljivke `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` in `HYPHA_TLS_PIN` (prek `curl.exe`, Windows Server 2019 in novejši) delujejo kot v [Linuxu](/sl/docs/agent-linux/#install-in-one-command).

## Preverjanje

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Kaj agent privzeto zbira

- CPU, pomnilnik (vključno z dodeljenim pomnilnikom), datoteka strani, diski, V/I, omrežje, procesi.
- Dnevnika dogodkov **System** in **Application** (seznam določa in filtrira `logs.windows_eventlog`, glejte [Windows](/sl/docs/windows/)).
- Števci zmogljivosti in poizvedbe WMI po vaši izbiri, domenski krmilniki Active Directory in strežniki DNS: glejte [Windows](/sl/docs/windows/).
- Storitve: ustavljena samodejna storitev je v sistemu Windows Server prijavljena. Storitve posodobitev, za katere je znano, da se same ustavijo, so izključene; svoje dodajte v `checks.windows_services_exclude`.
- Čakajoče posodobitve Windows, ura (`w32tm`), potrdila shrambe računalnika.
- IIS, SQL Server, Exchange in Hyper-V, kadar so prisotni. Glejte [Integracije](/sl/docs/integrations/) in [Virtualizacija](/sl/docs/virtualization/).

V namizni izdaji ustavljene storitve privzeto niso prijavljene: nastavite `checks.windows_auto_services: always`, da jim sledite.

## Protivirusna programska oprema

Nekateri protivirusni programi zadržijo ali zavrnejo prvi zagon izvedljive datoteke, ki je ne poznajo. Če namestitev spodleti z „Access denied“, dovolite `C:\Program Files\Hypha\hypha-agent.exe`.

Pri samodejni posodobitvi agent enkrat zažene izvedljivo datoteko, preneseno v `C:\ProgramData\Hypha\update\`, in počaka do 3 minute, da odgovori. Če je zavrnjena, dlje zadržana ali v karanteni, agent obdrži staro izvedljivo datoteko, stran Agenti pa prikaže **blokirano z antivirusom**. Dovolite to mapo v protivirusnem programu ali enkrat zaženite novo izvedljivo datoteko kot skrbnik, nato znova zaženite storitev **HyphaAgent**: nov poskus se začne takoj. Sicer agent poskusi znova čez eno uro, največ trikrat. Podrobnosti: [Protivirusni programi in samodejne posodobitve](/sl/docs/fleet/#antivirus-and-automatic-updates).

## Posodobitev

Znova zaženite namestitveni ukaz ali pustite, da se flota posodablja sama z `auto_update: true`: glejte [Flota in posodobitve](/sl/docs/fleet/).

## Odstranitev

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Storitev in izvedljiva datoteka sta odstranjeni. `C:\ProgramData\Hypha` (konfiguracija in stanje) ostane na mestu.
