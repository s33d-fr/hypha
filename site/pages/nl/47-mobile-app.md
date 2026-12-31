---
id: mobile
path: /nl/docs/mobile-app/
title: "HYPHA op je telefoon: installeerbare app en pushmeldingen"
nav: Mobiele app
section: Alarmeren en handelen
order: 47
updated: 2026-12-30
description: Installeer HYPHA als app op Android, op iPhone (iOS 16.4 of nieuwer) of op een computer, schakel pushmeldingen in, ontvang een alarm, lees de oorzaak en bevestig vanuit de melding.
lead: Een app voor de wachtdienst, uit de appstores of rechtstreeks uit de browser. HYPHA installeer je vanuit de browser, laat je telefoon overgaan, opent het probleem met de uitleg van de oorzaak en wordt met één tik bevestigd.
---
## Uit de App Store of Google Play

De HYPHA-app staat in de [App Store](https://apps.apple.com/app/id6844237104) (iPhone) en op [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Ze toont problemen, hun oorzaak en je hosts, bevestigt een waarschuwing en ontvangt meldingen die alleen voor jouw telefoon versleuteld zijn. Vanaf versie 1.1 opent het tabblad **Verkennen** de andere pagina's van je HYPHA: metrieken, logboeken, monitoren, incidenten, dashboards en instellingen.

Laat bij de eerste start hypha.s33d.fr staan of tik op **Andere server** om het adres van je eigen server in te voeren en meld je aan. De rest van deze pagina gaat over installeren vanuit de browser.

## HYPHA installeren

De HYPHA-interface installeert als app: een pictogram op het beginscherm, een eigen venster, dat direct opent op **Problemen**, snelkoppelingen naar Problemen en Incidenten (lang indrukken op het pictogram, op Android en op computers).

### Android

1. Open https://hypha.s33d.fr in Chrome (of Edge, Samsung Internet) en meld je aan.
2. Menu **⋮** › **App installeren** (afhankelijk van de versie: **Toevoegen aan startscherm**). De knop **HYPHA installeren** in **Instellingen › Profiel** doet hetzelfde wanneer de browser dit aanbiedt.
3. Open HYPHA via het pictogram.

### iPhone en iPad (iOS 16.4 of nieuwer)

Op iPhone en iPad werken meldingen alleen in de app die aan het beginscherm is toegevoegd, niet in een Safari-tabblad.

1. Open https://hypha.s33d.fr in **Safari**.
2. Knop **Deel** › **Zet op beginscherm** › **Voeg toe**.
3. Open HYPHA via het nieuwe pictogram, meld je aan en schakel daarna de meldingen in (zie hieronder).

### Computer

In Chrome of Edge staat het installatiepictogram aan het einde van de adresbalk (of menu › **HYPHA installeren**). Firefox en Safari op desktop ontvangen pushmeldingen ook in een tabblad, zonder installatie.

## Meldingen inschakelen op een apparaat

In **Instellingen › Profiel**, blok **Pushmeldingen op dit apparaat**:

1. **Meldingen op dit apparaat inschakelen**: de browser vraagt om toestemming; accepteer.
2. **Een test sturen**: binnen enkele seconden komt een “HYPHA · testmelding” aan.

**Mijn apparaten** toont de apparaten die op je account zijn geabonneerd (laatste geslaagde verzending, laatste fout); **Verwijderen** zegt er een op. Maximaal tien apparaten per persoon. Een apparaat hoort bij een persoon, niet bij een omgeving: het ontvangt de kanalen van elke omgeving waarin die persoon wordt genoemd. **Afmelden** bij HYPHA zegt het apparaat op, zodat een gedeeld apparaat je alarmen niet meer ontvangt.

Als meldingen één keer zijn geweigerd, vraagt de browser er niet opnieuw om: sta ze toe in de site-instellingen (slotje in de adresbalk, of Instellingen › Meldingen van de telefoon) en ga dan terug naar je profiel.

## Het kanaal “Pushmeldingen”

Een beheerder maakt het kanaal aan in **Instellingen › Meldingskanalen** › **Nieuw kanaal**, type **Pushmeldingen**:

- **Alle leden van de omgeving**, of **Geselecteerde leden**;
- elke ontvanger krijgt de melding op de apparaten die hij of zij heeft ingeschakeld; een lid dat uit de omgeving is verwijderd, ontvangt niets meer;
- koppel het kanaal aan monitoren (of escalaties) zoals elk ander kanaal; **Een test sturen** laat je weten naar hoeveel apparaten de test is gegaan.

## De melding

- **Titel**: status, prioriteit en monitor, bijvoorbeeld “Alarm · P1 · Schijf bijna vol”; een herinnering, een escalatie of een flappende monitor zegt dat eerst.
- **Tekst**: de host en het bericht van de monitor (maximaal 400 tekens).
- **Op de melding tikken** opent HYPHA op **Problemen**, in de omgeving van het probleem, met de **uitleg van de oorzaak** door de AI van S33D (wanneer die voor de omgeving aan staat).
- **Bevestigen** (Android en computers) bevestigt het probleem zonder de app te openen, met de sessie van je browser: er komt geen token in de melding. Je hebt minstens de rol **Lid** in de omgeving nodig. Is je sessie verlopen, dan zegt de melding dat: open HYPHA, meld je opnieuw aan en bevestig dan. iPhone en iPad tonen geen knoppen op deze meldingen: tik erop en bevestig daarna in **Problemen**.
- De terugkeer naar OK vervangt de alarmmelding; een herinnering laat het apparaat opnieuw overgaan.

## Privacy en limieten

- Het bericht wordt versleuteld voor het apparaat (RFC 8291) voordat het vertrekt: de pushdienst van de browser (Google voor Chrome en Android, Apple, Mozilla, Microsoft) vervoert het zonder het te kunnen lezen.
- De pushdienst bewaart een bericht 24 uur terwijl het apparaat offline is. Gebeuren een alarm en het herstel ervan in die tijd, dan wordt alleen de laatste status bezorgd.
- Op Android vereist betrouwbare bereikbaarheid dat batterijbesparing de browser niet tegenhoudt (Instellingen › Apps › Chrome › Batterij › Onbeperkt).
- Zonder netwerk toont de app een pagina “HYPHA is offline”; hij bewaart geen gegevens op het apparaat, alleen de interfacebestanden, die bij elke HYPHA-update worden vernieuwd.

## Zelf gehost

Pushmeldingen hebben een VAPID-sleutel nodig die specifiek is voor je server:

```bash
docker compose exec api python -m hypha vapid-key
```

Voeg de afgedrukte regel (`HYPHA_VAPID_PRIVATE_KEY=…`) toe aan het bestand `.env` en voer daarna `docker compose up -d` uit. Als je deze sleutel wijzigt, moet elke gebruiker de meldingen op zijn of haar apparaten opnieuw inschakelen. `HYPHA_VAPID_SUBJECT` (optioneel) geeft het contactadres van de beheerder door aan de pushdiensten (`mailto:` of `https:`); standaard het openbare adres van HYPHA.

De interface moet via HTTPS worden geserveerd met een certificaat dat de apparaten vertrouwen (een zelfondertekend certificaat belet de service worker), en de server moet de pushdiensten van de browsers via HTTPS kunnen bereiken (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
