---
id: agent-windows
path: /hu/docs/agent-windows/
title: Az ügynök telepítése Windowson
nav: Windows
section: Az ügynök telepítése
order: 11
updated: 2026-11-19
description: Telepítsd a hypha-agent programot Windowson és Windows Serveren egyetlen PowerShell-paranccsal; szolgáltatás, eseménynaplók, frissítés és eltávolítás.
lead: Egy "Hypha Agent" nevű Windows-szolgáltatás, amely teljesítményszámlálókat, eseménynaplókat és szolgáltatásokat olvas.
---
## Követelmények

- Windows Server 2016 vagy újabb, illetve Windows 10 és 11, 64 bites (amd64).
- **Rendszergazdaként** indított PowerShell.
- Kimenő HTTPS-hozzáférés a `hypha.s33d.fr` címhez. Az ügynök nem nyit portot.
- Egy betöltési kulcs (**Beállítások › API-kulcsok**).

## Telepítés egyetlen paranccsal

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

A sor eleje bekapcsolja a TLS 1.2-t, amely a PowerShell 5.1-ből alapértelmezés szerint hiányzik a Windows Server 2016-on és 2019-en. A **Beállítások › Ügynök telepítése** oldal ezt a parancsot beillesztésre készen adja meg.

A szkript letölti a `hypha-agent.exe` fájlt a `C:\Program Files\Hypha` mappába, ellenőrzi az SHA-256 összegét, megírja a `C:\ProgramData\Hypha\hypha.yaml` fájlt, majd telepíti és elindítja a **Hypha Agent** szolgáltatást (rövid neve `HyphaAgent`), automatikus indítással, LocalSystem fiókkal, hiba esetén újraindítva.

A `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` és `HYPHA_TLS_PIN` változók (a `curl.exe` segítségével, Windows Server 2019-től) ugyanúgy működnek, mint [Linuxon](/hu/docs/agent-linux/#install-in-one-command).

## Ellenőrzés

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Mit gyűjt az ügynök alapértelmezés szerint

- CPU, memória (a lefoglalt memóriát is beleértve), lapozófájl, lemezek, I/O, hálózat, folyamatok.
- A **System** és az **Application** eseménynapló (a listát a `logs.windows_eventlog` állítja be és szűri, lásd a [Windows](/hu/docs/windows/) oldalt).
- Teljesítményszámlálók és tetszés szerinti WMI-lekérdezések, Active Directory tartományvezérlők és DNS-szerverek: lásd a [Windows](/hu/docs/windows/) oldalt.
- Szolgáltatások: Windows Serveren a leállt automatikus szolgáltatást jelzi a rendszer. A magukat önállóan leállító frissítési szolgáltatások ki vannak zárva; a sajátjaidat add hozzá a `checks.windows_services_exclude` beállításban.
- Függőben lévő Windows-frissítések, óra (`w32tm`), a számítógép tárolójának tanúsítványai.
- IIS, SQL Server, Exchange és Hyper-V, ha jelen vannak. Lásd az [Integrációk](/hu/docs/integrations/) és a [Virtualizáció](/hu/docs/virtualization/) oldalt.

Asztali kiadáson a leállt szolgáltatásokat alapértelmezés szerint nem jelzi a rendszer: a követésükhöz állítsd be a `checks.windows_auto_services: always` értéket.

## Víruskereső szoftver

Egyes víruskeresők feltartják vagy megtagadják egy általuk nem ismert futtatható fájl első indítását. Ha a telepítés „Hozzáférés megtagadva” hibával elbukik, engedélyezd a `C:\Program Files\Hypha\hypha-agent.exe` fájlt.

Automatikus frissítéskor az ügynök egyszer lefuttatja a `C:\ProgramData\Hypha\update\` mappába letöltött binárist, és legfeljebb 3 percig vár a válaszára. Ha elutasítják, tovább feltartják vagy karanténba teszik, az ügynök megtartja a régi binárist, az Ügynökök oldalon pedig a **blokkolta a víruskereső** felirat jelenik meg. Engedélyezd ezt a mappát a víruskeresőben, vagy futtasd egyszer rendszergazdaként az új binárist, majd indítsd újra a **HyphaAgent** szolgáltatást: azonnal új kísérlet indul. Egyébként az ügynök egy óra múlva újra próbálkozik, legfeljebb háromszor. Részletek: [Víruskereső és automatikus frissítések](/hu/docs/fleet/#antivirus-and-automatic-updates).

## Frissítés

Futtasd újra a telepítőparancsot, vagy hagyd, hogy a géppark az `auto_update: true` beállítással magától frissüljön: lásd a [Géppark és frissítések](/hu/docs/fleet/) oldalt.

## Eltávolítás

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

A szolgáltatás és a bináris eltűnik. A `C:\ProgramData\Hypha` mappa (konfiguráció és állapot) a helyén marad.
