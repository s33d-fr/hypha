---
id: docs
path: /hu/docs/
title: HYPHA dokumentáció
nav: Áttekintés
section: Első lépések
order: 1
updated: 2026-11-20
description: A HYPHA, az S33D megfigyelési platformjának dokumentációja: telepítsd az ügynököt, kapcsolj be integrációkat, kövesd a metrikákat, naplókat és nyomkövetéseket, riaszts és javíts.
lead: A HYPHA szervereket, alkalmazásokat, hálózatokat és felhőket figyel. Az áramkimaradás okát a te nyelveden közli, majd javítást javasol, amelyet egyetlen kattintással jóváhagysz.
---
## Hol kezdd

<div class="cards">
<a class="card" href="/hu/docs/getting-started/"><b>Első lépések</b><span>Hozz létre fiókot, telepítsd az első ügynököt, kapd meg az első riasztást.</span></a>
<a class="card" href="/hu/docs/videos/"><b>Videók</b><span>Hét rövid bemutató, a valódi felületen felvéve.</span></a>
<a class="card" href="/hu/docs/agent-linux/"><b>Az ügynök telepítése</b><span>Linux, Windows, Docker és Kubernetes.</span></a>
<a class="card" href="/hu/docs/integrations/"><b>Integrációk</b><span>Adatbázisok, levelezés, webszerverek, SNMP, felhők és hipervizorok.</span></a>
<a class="card" href="/hu/docs/monitors/"><b>Monitorok</b><span>Küszöbök, anomáliák, előrejelzések és több mint 90 kész sablon.</span></a>
<a class="card" href="/hu/docs/explain-and-repair/"><b>Magyarázat és javítás</b><span>Az üzemkimaradás oka, bizonyítékai, majd az egy kattintással jóváhagyott művelet.</span></a>
<a class="card" href="/hu/docs/api/"><b>API</b><span>Kulcsok, adatbetöltés, OpenTelemetry, automatizálás.</span></a>
<a class="card" href="/hu/docs/self-hosting/"><b>Saját üzemeltetés</b><span>Ugyanez a szoftver a saját szervereden, az adataid nálad maradnak.</span></a>
</div>

## Mit csinál a HYPHA

- **Infrastruktúra**: Linux és Windows gazdagépek, folyamatok, hálózat, konténerek, hardver- és szoftverleltár, tanúsítványok.
- **Naplók**: gyűjtés, teljes szövegű keresés, facetek, minták, kizáró szűrők, érzékeny adatok maszkolása.
- **Nyomkövetések**: OpenTelemetry, szolgáltatástérkép, hibakövetés, valódi felhasználók megfigyelése (RUM).
- **Hálózat és felhők**: SNMP-eszközök, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Riasztások**: monitorok, Problémák nézet, tizenkét csatornatípus, köztük a telefonodra érkező push-értesítések, leállások, eszkalációk, incidensek, SLO-k, állapotoldalak.
- **Magyarázat és javítás**: az S33D mesterséges intelligenciája bizonyítékokkal együtt leírja a valószínű okot; a megnevezett műveletet egy kattintással jóváhagyod, az ügynök pedig lefuttatja.

## Kétféleképpen használhatod

| | Üzemeltetett szolgáltatás | Saját üzemeltetés |
|---|---|---|
| Hol vannak az adatok | az S33D saját infrastruktúráján, Franciaországban | a te szervereden |
| Csomagok | Découverte (ingyenes), Pro, Entreprise | Libre (ingyenes) |
| Kezdés | egy S33D-fiók, majd az ügynök | `docker compose up -d`, majd az ügynök |

A csomagok és az árak az [Árak](/hu/pricing/) oldalon találhatók. A szerver AGPL v3 licenc alatt jelenik meg, az ügynök Apache 2.0 licenc alatt.

## A HYPHA szótára

- **Munkaterület**: a szervezeted a HYPHA-ban. A tagok, a kulcsok, a monitorok és az adatok egy munkaterülethez tartoznak.
- **Ügynök**: a `hypha-agent` program, amelyet minden gépre telepítesz. Metrikákat, naplókat és ellenőrzéseket küld, és lekérdezi a megadott eszközöket és API-kat.
- **Gazdagép**: egy megfigyelt gép. Az SNMP-eszköz vagy a felhőerőforrás is gazdagépként jelenik meg.
- **Monitor**: szabály, amely kiértékeli az adatokat és állapotot vált (OK, figyelmeztetés, riasztás, nincs adat).
- **Csoport**: a monitor egy sora, például `host:web-02` a gazdagépenként csoportosított monitornál.
