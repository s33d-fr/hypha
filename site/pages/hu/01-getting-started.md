---
id: getting-started
path: /hu/docs/getting-started/
title: Első lépések a HYPHA-val
nav: Első lépések
section: Első lépések
order: 2
updated: 2026-11-19
description: Hozz létre HYPHA-fiókot, telepítsd az első ügynököt, és kapd meg az első riasztást tíz perc alatt.
lead: Egy fiók, egy ügynök, és az első adatok egy percen belül megérkeznek. Számolj tíz perccel.
---
## 1. Hozz létre egy fiókot

1. Nyisd meg a [hypha.s33d.fr](https://hypha.s33d.fr) oldalt, és válaszd a **Bejelentkezés** gombot.
2. Jelentkezz be az S33D-fiókoddal, vagy hozz létre egyet: e-mail-címmel, illetve Google-, Microsoft-, Apple-, Facebook- vagy GitHub-fiókkal.
3. Az első bejelentkezéskor a HYPHA létrehozza a **munkaterületedet** a Découverte csomaggal, ingyen és bankkártya nélkül.

Az új munkaterülethez tartozik:

- egy e-mailes értesítési csatorna a fiókod címére;
- hat monitor, amely ehhez a csatornához kapcsolódik: a gazdagép nem jelentkezik, a lemez majdnem megtelt, a memória telített, egy systemd-egység hibás, egy Windows-szolgáltatás leállt, egy tanúsítvány hamarosan lejár (a nevük egyelőre franciául van; nevezd át őket tetszés szerint).

Egy gyakori üzemzavarról anélkül kapsz figyelmeztetést, hogy bármit beállítottál volna.

> Az adataidnak a saját telephelyeden kell maradniuk? Telepítsd ugyanezt a szoftvert a saját szervereden: lásd a [Saját üzemeltetés](/hu/docs/self-hosting/) oldalt.

## 2. Telepítsd az ügynököt

Nyisd meg a **Beállítások › Ügynök telepítése** oldalt. Az oldal megadja a rendszeredhez való parancsot, és létre is hozhatja helyetted a betöltési kulcsot (**Kulcs létrehozása és beillesztése** gomb).

Linuxon:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Windowson, rendszergazdaként indított PowerShellben:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Részletek rendszerenként: [Linux](/hu/docs/agent-linux/), [Windows](/hu/docs/agent-windows/), [macOS](/hu/docs/agent-macos/), [Docker](/hu/docs/agent-docker/), [Kubernetes](/hu/docs/kubernetes/).

## 3. Nézd meg az adataidat

Egy percen belül a gazdagép megjelenik az **Infrastruktúra** oldalon. Az áttekintés a metrikáit mutatja; a gazdagép oldalán a folyamatait, naplóit, ellenőrzéseit és leltárát látod.

Amíg nincs ügynök csatlakoztatva, az áttekintés három lépést mutat útmutatóként.

## 4. Kapj egy riasztást

A hat alapértelmezett monitor már figyeli a gazdagépet. A továbblépéshez:

- a **Monitorok › Új monitor › Sablonból** több mint 90 sablont kínál: CPU, memória, 48 órán belül megtelő lemez, tanúsítványok, adatbázisok, felhők, Kubernetes;
- a **Beállítások › Értesítési csatornák** Slacket, Teamst, Telegramot, Discordot, PagerDutyt, webhookot és más csatornákat tesz hozzá;
- minden csatorna **Teszt küldése** gombja ellenőrzi, hogy az üzenet eljut-e a célhoz.

## 5. Hívd meg a csapatodat

A **Beállítások › Tagok** oldalon e-mail-címmel hívhatsz meg valakit, szereppel: olvasó, tag, rendszergazda vagy tulajdonos. A meghívás az első bejelentkezéskor lép érvénybe. Lásd a [Fiókok és szerepek](/hu/docs/accounts-and-roles/) oldalt.

## Következő lépések

- Kapcsold be a gazdagép szoftvereit: [Integrációk](/hu/docs/integrations/) és [Adatbázisok](/hu/docs/databases/).
- Figyeld a hálózati eszközöket: [SNMP](/hu/docs/snmp/).
- Olvass be egy AWS-, Azure-, Google Cloud-, OVHcloud- vagy Scaleway-fiókot: [Felhők](/hu/docs/cloud/).
- Értsd meg és javítsd ki az üzemzavart: [Magyarázat és javítás](/hu/docs/explain-and-repair/).
