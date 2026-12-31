---
id: mobile
path: /hr/docs/mobile-app/
title: "HYPHA na telefonu: instalirajuća aplikacija i push obavijesti"
nav: Mobilna aplikacija
section: Alarmi i djelovanje
order: 47
updated: 2026-12-30
description: Instalirajte HYPHA kao aplikaciju na Androidu, na iPhoneu (iOS 16.4 ili noviji) ili na računalu, uključite push obavijesti, primite alarm, pročitajte uzrok i potvrdite ga iz obavijesti.
lead: Aplikacija za dežurstvo, iz trgovina ili izravno iz preglednika. HYPHA se instalira iz preglednika, zvoni na vašem telefonu, otvara problem s objašnjenjem njegova uzroka i potvrđuje se jednim dodirom.
---
## Iz App Storea ili Google Playa

Aplikacija HYPHA dostupna je na [App Store](https://apps.apple.com/app/id6844237104) (iPhone) i [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Prikazuje probleme, njihov uzrok i hostove, potvrđuje upozorenje i prima obavijesti šifrirane samo za vaš telefon. Od verzije 1.1 kartica **Istraži** otvara ostale stranice vaše HYPHA-e: metrike, dnevnike, monitore, incidente, nadzorne ploče i postavke.

Pri prvom pokretanju zadržite hypha.s33d.fr ili dodirnite **Drugi poslužitelj** i upišite adresu vlastitog poslužitelja, a zatim se prijavite. Ostatak ove stranice opisuje instalaciju iz preglednika.

## Instalacija HYPHA

Sučelje HYPHA instalira se kao aplikacija: ikona na početnom zaslonu, vlastiti prozor, otvaranje izravno na **Problemi**, prečaci do Problema i Incidenata (dugi pritisak na ikonu, na Androidu i na računalima).

### Android

1. U Chromeu (ili Edgeu, Samsung Internetu) otvorite https://hypha.s33d.fr i prijavite se.
2. Izbornik **⋮** › **Instaliraj aplikaciju** (ovisno o verziji: **Dodaj na početni zaslon**). Gumb **Instaliraj HYPHA** u **Postavke › Profil** radi isto kad ga preglednik nudi.
3. Otvorite HYPHA s njezine ikone.

### iPhone i iPad (iOS 16.4 ili noviji)

Na iPhoneu i iPadu obavijesti rade samo u aplikaciji dodanoj na početni zaslon, a ne u kartici Safarija.

1. U **Safariju** otvorite https://hypha.s33d.fr.
2. Gumb **Dijeli** › **Dodaj na početni zaslon** › **Dodaj**.
3. Otvorite HYPHA s nove ikone, prijavite se, a zatim uključite obavijesti (dolje).

### Računalo

U Chromeu ili Edgeu ikona za instalaciju pojavljuje se na kraju adresne trake (ili izbornik › **Instaliraj HYPHA**). Firefox i Safari na stolnom računalu također primaju push obavijesti u kartici, bez instalacije.

## Uključivanje obavijesti na uređaju

U **Postavke › Profil**, blok **Push obavijesti na ovom uređaju**:

1. **Uključi obavijesti na ovom uređaju**: preglednik traži dopuštenje; prihvatite.
2. **Pošalji test**: za nekoliko sekundi stiže testna obavijest HYPHA.

**Moji uređaji** popisuje uređaje pretplaćene na vaš račun (zadnje uspješno slanje, zadnja pogreška); **Ukloni** odjavljuje jedan. Najviše deset uređaja po osobi. Uređaj pripada osobi, a ne prostoru: prima kanale svakog prostora koji imenuje tu osobu. **Odjava** iz HYPHA odjavljuje uređaj s obavijesti, tako da zajednički uređaj više ne prima vaše alarme.

Ako su obavijesti jednom odbijene, preglednik više ne pita: dopustite ih u postavkama web-mjesta (lokot u adresnoj traci ili postavke telefona › obavijesti), a zatim se vratite na svoj profil.

## Kanal „Push obavijesti”

Administrator stvara kanal u **Postavke › Kanali obavijesti** › **Novi kanal**, vrsta **Push obavijesti**:

- **Svi članovi prostora** ili **Odabrani članovi**;
- svaki primatelj prima na uređajima koje je uključio; član uklonjen iz prostora više ne prima ništa;
- kanal povežite s monitorima (ili eskalacijama) kao svaki drugi kanal; **Pošalji test** govori na koliko je uređaja test otišao.

## Obavijest

- **Naslov**: stanje, prioritet i monitor, na primjer alarm, P1 i monitor za gotovo pun disk; podsjetnik, eskalacija ili monitor koji titra to navode prvo.
- **Tekst**: host i poruka monitora (najviše 400 znakova).
- **Dodir obavijesti** otvara HYPHA na **Problemi**, u prostoru problema, s **objašnjenjem uzroka** umjetne inteligencije tvrtke S33D (kad je uključena za prostor).
- **Potvrdi** (Android i računala) potvrđuje problem bez otvaranja aplikacije, sesijom vašeg preglednika: u obavijest se ne stavlja nikakav token. U prostoru trebate barem ulogu **Član**. Ako je vaša sesija istekla, obavijest to kaže: otvorite HYPHA, ponovno se prijavite, a zatim potvrdite. iPhone i iPad na tim obavijestima ne prikazuju gumbe: dodirnite je, a zatim potvrdite u **Problemi**.
- Povratak na OK zamjenjuje obavijest o alarmu; podsjetnik ponovno zvoni na uređaju.

## Privatnost i ograničenja

- Poruka je prije odlaska šifrirana za uređaj (RFC 8291): push usluga preglednika (Google za Chrome i Android, Apple, Mozilla, Microsoft) prenosi je, a da je ne može pročitati.
- Push usluga čuva poruku 24 sata dok je uređaj izvan mreže. Ako se u tom razdoblju dogode alarm i njegov oporavak, isporučuje se samo najnovije stanje.
- Na Androidu pouzdano dežurstvo zahtijeva da štednja baterije ne zadržava preglednik (postavke › aplikacije › Chrome › baterija › neograničeno).
- Bez mreže aplikacija prikazuje stranicu koja javlja da je HYPHA izvan mreže; na uređaju ne čuva nikakve podatke, samo datoteke sučelja, obnovljene pri svakom ažuriranju HYPHA.

## Vlastiti hosting

Push obavijesti trebaju VAPID ključ specifičan za vaš poslužitelj:

```bash
docker compose exec api python -m hypha vapid-key
```

Ispisani redak (`HYPHA_VAPID_PRIVATE_KEY=…`) dodajte u datoteku `.env`, a zatim `docker compose up -d`. Promjena tog ključa prisiljava sve korisnike da na svojim uređajima ponovno uključe obavijesti. `HYPHA_VAPID_SUBJECT` (neobavezno) push uslugama daje kontakt operatera (`mailto:` ili `https:`); prema zadanim postavkama javna adresa HYPHA.

Sučelje mora biti posluženo preko HTTPS-a s certifikatom kojem uređaji vjeruju (samopotpisani certifikat sprječava service worker), a poslužitelj mora preko HTTPS-a dosezati push usluge preglednika (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
