---
id: mobile
path: /nb/docs/mobile-app/
title: "HYPHA på telefonen: installerbar app og push-varsler"
nav: Mobilapp
section: Varsle og handle
order: 47
updated: 2026-12-30
description: Installer HYPHA som en app på Android, på iPhone (iOS 16.4 eller nyere) eller på en datamaskin, slå på push-varsler, motta en alarm, les årsaken og kvitter fra varselet.
lead: En vaktapp, fra appbutikkene eller rett fra nettleseren. HYPHA installeres fra nettleseren, ringer på telefonen, åpner problemet med forklaringen på årsaken og kvitteres med ett trykk.
---
## Fra App Store eller Google Play

HYPHA-appen finnes i [App Store](https://apps.apple.com/app/id6844237104) (iPhone) og på [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Den viser problemer, årsaken deres og vertene dine, kvitterer et varsel og mottar varsler som er kryptert bare for telefonen din. Fra versjon 1.1 åpner fanen **Utforsk** de andre sidene i din HYPHA: metrikker, logger, overvåkere, incidenter, dashbord og innstillinger.

Behold hypha.s33d.fr ved første oppstart, eller trykk på **Annen server** for å skrive inn adressen til din egen server, og logg deretter inn. Resten av siden handler om installasjon fra nettleseren.

## Installer HYPHA

HYPHA-grensesnittet installeres som en app: et ikon på startskjermen, et eget vindu, åpning rett på **Problemer**, snarveier til Problemer og Incidenter (langt trykk på ikonet, på Android og på datamaskiner).

### Android

1. Åpne https://hypha.s33d.fr i Chrome (eller Edge, Samsung Internet) og logg inn.
2. Meny **⋮** › **Installer app** (avhengig av versjon: **Legg til på startskjermen**). Knappen **Installer HYPHA** i **Innstillinger › Profil** gjør det samme når nettleseren tilbyr det.
3. Åpne HYPHA fra ikonet.

### iPhone og iPad (iOS 16.4 eller nyere)

På iPhone og iPad fungerer varsler bare i appen som er lagt til på startskjermen, ikke i en Safari-fane.

1. Åpne https://hypha.s33d.fr i **Safari**.
2. Knappen **Del** › **Legg til på Hjem-skjerm** › **Legg til**.
3. Åpne HYPHA fra det nye ikonet, logg inn og slå deretter på varsler (se nedenfor).

### Datamaskin

I Chrome eller Edge vises installasjonsikonet på slutten av adressefeltet (eller meny › **Installer HYPHA**). Firefox og Safari på skrivebordet mottar også push-varsler i en fane, uten installasjon.

## Slå på varsler på en enhet

I **Innstillinger › Profil**, blokken **Push-varsler på denne enheten**:

1. **Slå på varsler på denne enheten**: nettleseren ber om tillatelse; godta.
2. **Send en test**: et «HYPHA · testvarsel» kommer fram i løpet av noen sekunder.

**Mine enheter** viser enhetene som er abonnert på kontoen din (siste vellykkede sending, siste feil); **Fjern** avslutter abonnementet for én enhet. Maksimalt ti enheter per person. En enhet tilhører en person, ikke et arbeidsområde: den mottar kanalene i alle arbeidsområder som nevner den personen. **Utlogging** fra HYPHA avslutter abonnementet for enheten, slik at en delt enhet ikke lenger mottar alarmene dine.

Hvis varsler ble avslått én gang, spør ikke nettleseren på nytt: tillat dem i nettstedsinnstillingene (hengelåsen i adressefeltet, eller telefonens Innstillinger › Varsler), og gå deretter tilbake til profilen din.

## Kanalen «Push-varsler»

En administrator oppretter kanalen i **Innstillinger › Varslingskanaler** › **Ny kanal**, type **Push-varsler**:

- **Alle medlemmer i arbeidsområdet**, eller **Utvalgte medlemmer**;
- hver mottaker får varselet på enhetene de har slått på; et medlem som fjernes fra arbeidsområdet, mottar ingenting mer;
- knytt kanalen til overvåkere (eller eskaleringer) som enhver annen kanal; **Send en test** forteller deg hvor mange enheter testen gikk til.

## Varselet

- **Tittel**: tilstand, prioritet og overvåker, for eksempel «Alarm · P1 · Disken er nesten full»; en påminnelse, en eskalering eller en overvåker som svinger sier fra om det først.
- **Tekst**: verten og meldingen fra overvåkeren (maksimalt 400 tegn).
- **Når du trykker på varselet**, åpnes HYPHA på **Problemer**, i problemets arbeidsområde, med **forklaringen på årsaken** fra KI-en til S33D (når den er slått på for arbeidsområdet).
- **Kvittere** (Android og datamaskiner) kvitterer for problemet uten å åpne appen, med nettleserens økt: ingen token legges i varselet. Du trenger minst rollen **Medlem** i arbeidsområdet. Hvis økten din er utløpt, sier varselet fra om det: åpne HYPHA, logg inn på nytt og kvitter deretter. iPhone og iPad viser ikke knapper på disse varslene: trykk på det, og kvitter deretter i **Problemer**.
- Tilbakegangen til OK erstatter alarmvarselet; en påminnelse ringer på enheten igjen.

## Personvern og begrensninger

- Meldingen krypteres for enheten (RFC 8291) før den forlater serveren: nettleserens push-tjeneste (Google for Chrome og Android, Apple, Mozilla, Microsoft) frakter den uten å kunne lese den.
- Push-tjenesten beholder en melding i 24 timer mens enheten er frakoblet. Hvis en alarm og gjenopprettingen skjer i løpet av den tiden, leveres bare den siste tilstanden.
- På Android krever pålitelig vakt at batterisparing ikke holder nettleseren tilbake (Innstillinger › Apper › Chrome › Batteri › Ubegrenset).
- Uten nettverk viser appen en side «HYPHA er frakoblet»; den lagrer ingen data på enheten, bare grensesnittfilene, som fornyes ved hver oppdatering av HYPHA.

## Egendriftet

Push-varsler krever en VAPID-nøkkel som er spesifikk for serveren din:

```bash
docker compose exec api python -m hypha vapid-key
```

Legg linjen som skrives ut (`HYPHA_VAPID_PRIVATE_KEY=…`) til i filen `.env`, og kjør deretter `docker compose up -d`. Hvis du bytter denne nøkkelen, må alle brukere slå på varsler på nytt på enhetene sine. `HYPHA_VAPID_SUBJECT` (valgfri) gir driftsansvarliges kontaktinformasjon til push-tjenestene (`mailto:` eller `https:`); som standard den offentlige adressen til HYPHA.

Grensesnittet må serveres over HTTPS med et sertifikat som enhetene stoler på (et selvsignert sertifikat hindrer service workeren), og serveren må nå nettleserenes push-tjenester over HTTPS (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
