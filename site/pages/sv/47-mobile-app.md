---
id: mobile
path: /sv/docs/mobile-app/
title: "HYPHA i telefonen: installerbar app och pushaviseringar"
nav: Mobilapp
section: Larma och agera
order: 47
updated: 2026-12-30
description: Installera HYPHA som app på Android, på iPhone (iOS 16.4 eller senare) eller på en dator, aktivera pushaviseringar, ta emot ett larm, läs orsaken och kvittera från aviseringen.
lead: En jourapp, från appbutikerna eller direkt från webbläsaren. HYPHA installeras från webbläsaren, ringer i telefonen, öppnar problemet med förklaringen av dess orsak och kvitteras med ett tryck.
---
## Från App Store eller Google Play

HYPHA-appen finns i [App Store](https://apps.apple.com/app/id6844237104) (iPhone) och på [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Den visar problem, deras orsak och dina värdar, kvitterar ett larm och tar emot aviseringar som är krypterade enbart för din telefon. Från version 1.1 öppnar fliken **Utforska** de andra sidorna i ditt HYPHA: mätvärden, loggar, övervakare, incidenter, instrumentpaneler och inställningar.

Behåll hypha.s33d.fr vid första starten eller tryck på **Annan server** för att ange adressen till din egen server, och logga sedan in. Resten av sidan handlar om installation från webbläsaren.

## Installera HYPHA

HYPHA-gränssnittet installeras som en app: en ikon på hemskärmen, ett eget fönster som öppnas direkt på **Problem**, genvägar till Problem och Incidenter (långt tryck på ikonen, på Android och på datorer).

### Android

1. Öppna https://hypha.s33d.fr i Chrome (eller Edge, Samsung Internet) och logga in.
2. Meny **⋮** › **Installera app** (beroende på version: **Lägg till på startskärmen**). Knappen **Installera HYPHA** i **Inställningar › Profil** gör detsamma när webbläsaren erbjuder det.
3. Öppna HYPHA från dess ikon.

### iPhone och iPad (iOS 16.4 eller senare)

På iPhone och iPad fungerar aviseringar bara i appen som har lagts till på hemskärmen, inte i en Safari-flik.

1. Öppna https://hypha.s33d.fr i **Safari**.
2. Knappen **Dela** › **Lägg till på hemskärmen** › **Lägg till**.
3. Öppna HYPHA från den nya ikonen, logga in och aktivera sedan aviseringarna (se nedan).

### Dator

I Chrome eller Edge visas installationsikonen längst till höger i adressfältet (eller meny › **Installera HYPHA**). Firefox och Safari på datorn tar också emot pushaviseringar i en flik, utan installation.

## Aktivera aviseringar på en enhet

I **Inställningar › Profil**, blocket **Pushaviseringar på den här enheten**:

1. **Aktivera aviseringar på den här enheten**: webbläsaren ber om tillstånd; godkänn.
2. **Skicka ett test**: en ”HYPHA · testavisering” kommer inom några sekunder.

**Mina enheter** listar enheterna som prenumererar på ditt konto (senaste lyckade utskick, senaste fel); **Ta bort** avslutar prenumerationen för en. Högst tio enheter per person. En enhet tillhör en person, inte en miljö: den tar emot kanalerna för varje miljö som nämner den personen. **Logga ut** från HYPHA avslutar enhetens prenumeration, så att en delad enhet inte längre tar emot dina larm.

Om aviseringar har nekats en gång frågar webbläsaren inte igen: tillåt dem i webbplatsens inställningar (hänglåset i adressfältet, eller telefonens Inställningar › Aviseringar) och gå sedan tillbaka till din profil.

## Kanalen ”Pushaviseringar”

En administratör skapar kanalen i **Inställningar › Aviseringskanaler** › **Ny kanal**, typ **Pushaviseringar**:

- **Alla medlemmar i miljön**, eller **Valda medlemmar**;
- varje mottagare får aviseringen på de enheter hen har aktiverat; en medlem som tagits bort från miljön får inget mer;
- koppla kanalen till övervakare (eller eskaleringar) som vilken annan kanal som helst; **Skicka ett test** talar om till hur många enheter testet gick.

## Aviseringen

- **Rubrik**: tillstånd, prioritet och övervakare, till exempel ”Larm · P1 · Disken nästan full”; en påminnelse, en eskalering eller en fladdrande övervakare säger det först.
- **Text**: värden och övervakarens meddelande (högst 400 tecken).
- **Att trycka på aviseringen** öppnar HYPHA på **Problem**, i problemets miljö, med **förklaringen av orsaken** från S33D:s AI (när den är påslagen för miljön).
- **Kvittera** (Android och datorer) kvitterar problemet utan att öppna appen, med webbläsarens session: ingen token läggs i aviseringen. Du behöver minst rollen **Medlem** i miljön. Har din session gått ut säger aviseringen det: öppna HYPHA, logga in igen och kvittera sedan. iPhone och iPad visar inga knappar på de här aviseringarna: tryck på den och kvittera sedan i **Problem**.
- Återgången till OK ersätter larmaviseringen; en påminnelse ringer på enheten igen.

## Integritet och begränsningar

- Meddelandet krypteras för enheten (RFC 8291) innan det lämnar: webbläsarens pushtjänst (Google för Chrome och Android, Apple, Mozilla, Microsoft) för det vidare utan att kunna läsa det.
- Pushtjänsten behåller ett meddelande i 24 timmar medan enheten är offline. Om ett larm och dess återhämtning inträffar under den tiden levereras bara det senaste tillståndet.
- På Android kräver pålitlig jour att batterisparläget inte håller tillbaka webbläsaren (Inställningar › Appar › Chrome › Batteri › Obegränsat).
- Utan nätverk visar appen en sida ”HYPHA är offline”; den sparar inga data på enheten, bara gränssnittsfilerna, som förnyas vid varje HYPHA-uppdatering.

## Egendriftad

Pushaviseringar kräver en VAPID-nyckel som är specifik för din server:

```bash
docker compose exec api python -m hypha vapid-key
```

Lägg till den utskrivna raden (`HYPHA_VAPID_PRIVATE_KEY=…`) i filen `.env` och kör sedan `docker compose up -d`. Om du byter den här nyckeln måste alla användare aktivera aviseringar igen på sina enheter. `HYPHA_VAPID_SUBJECT` (valfri) ger operatörens kontaktuppgift till pushtjänsterna (`mailto:` eller `https:`); som standard HYPHA:s publika adress.

Gränssnittet måste serveras via HTTPS med ett certifikat som enheterna litar på (ett självsignerat certifikat hindrar service worker), och servern måste nå webbläsarnas pushtjänster via HTTPS (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
