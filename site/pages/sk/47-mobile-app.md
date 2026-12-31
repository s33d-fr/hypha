---
id: mobile
path: /sk/docs/mobile-app/
title: "HYPHA v telefóne: inštalovateľná aplikácia a push oznámenia"
nav: Mobilná aplikácia
section: Výstrahy a akcie
order: 47
updated: 2026-12-30
description: "Nainštalujte si HYPHA ako aplikáciu na Androide, iPhone (iOS 16.4 alebo novší) alebo počítači, povoľte push oznámenia, prijmite výstrahu, prečítajte si príčinu a potvrďte priamo z oznámenia."
lead: Pohotovostná aplikácia, z obchodov alebo priamo z prehliadača. HYPHA sa inštaluje z prehliadača, zvoní v telefóne, otvorí problém s vysvetlením jeho príčiny a potvrdí sa jedným klepnutím.
---
## Z App Store alebo Google Play

Aplikácia HYPHA je v [App Store](https://apps.apple.com/app/id6844237104) (iPhone) a na [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Ukazuje problémy, ich príčinu a hostiteľov, potvrdzuje upozornenie a prijíma oznámenia šifrované len pre váš telefón. Od verzie 1.1 karta **Preskúmať** otvára ostatné stránky vašej HYPHA: metriky, záznamy, monitory, incidenty, prístrojové panely a nastavenia.

Pri prvom spustení ponechajte hypha.s33d.fr, alebo ťuknite na **Iný server** a zadajte adresu vlastného servera, a prihláste sa. Zvyšok tejto stránky opisuje inštaláciu z prehliadača.

## Inštalácia HYPHA

Rozhranie HYPHA sa inštaluje ako aplikácia: ikona na domovskej obrazovke, vlastné okno, otvorenie rovno na **Problémy**, odkazy na Problémy a Incidenty (dlhé stlačenie ikony, na Androide a na počítačoch).

### Android

1. Otvorte https://hypha.s33d.fr v Chrome (alebo v Edge, Samsung Internet) a prihláste sa.
2. Ponuka **⋮** › **Nainštalovať aplikáciu** (podľa verzie: **Pridať na plochu**). Tlačidlo **Nainštalovať HYPHA** v **Nastavenia › Profil** robí to isté, keď ho prehliadač ponúka.
3. Otvorte HYPHA z jej ikony.

### iPhone a iPad (iOS 16.4 alebo novší)

Na iPhone a iPade oznámenia fungujú len v aplikácii pridanej na domovskú obrazovku, nie na karte Safari.

1. Otvorte https://hypha.s33d.fr v **Safari**.
2. Tlačidlo **Zdieľať** › **Pridať na plochu** › **Pridať**.
3. Otvorte HYPHA z novej ikony, prihláste sa a potom povoľte oznámenia (pozrite nižšie).

### Počítač

V Chrome alebo Edge sa ikona inštalácie zobrazí na konci adresného riadka (alebo ponuka › **Nainštalovať HYPHA**). Firefox a Safari na počítači prijímajú push oznámenia aj na karte, bez inštalácie.

## Povolenie oznámení na zariadení

V **Nastavenia › Profil**, v bloku **Push oznámenia na tomto zariadení**:

1. **Povoliť oznámenia na tomto zariadení**: prehliadač požiada o oprávnenie; potvrďte ho.
2. **Odoslať test**: v priebehu niekoľkých sekúnd príde skúšobné oznámenie HYPHA.

**Moje zariadenia** uvádza zariadenia prihlásené na odber pre váš účet (posledné úspešné odoslanie, posledná chyba); **Odobrať** odber zariadenia zruší. Najviac desať zariadení na osobu. Zariadenie patrí osobe, nie priestoru: prijíma kanály každého priestoru, ktorý túto osobu uvádza. **Odhlásenie** z HYPHA zruší odber zariadenia, aby zdieľané zariadenie už neprijímalo vaše výstrahy.

Ak boli oznámenia raz odmietnuté, prehliadač sa znova nepýta: povoľte ich v nastaveniach webu (zámok v adresnom riadku, alebo v telefóne Nastavenia › Oznámenia) a potom sa vráťte do svojho profilu.

## Kanál „Push oznámenia“

Správca kanál vytvorí v **Nastavenia › Kanály oznámení** › **Nový kanál**, typ **Push oznámenia**:

- **Všetci členovia priestoru**, alebo **Vybraní členovia**;
- každý príjemca prijíma na zariadeniach, ktoré povolil; člen odobratý z priestoru už nedostane nič;
- kanál pripojte k monitorom (alebo eskaláciám) ako každý iný kanál; **Odoslať test** vám povie, na koľko zariadení test išiel.

## Oznámenie

- **Názov**: stav, priorita a monitor, napríklad výstraha, P1 a monitor zaplneného disku; opakované oznámenie, eskalácia alebo kolísajúci monitor to uvedú na prvom mieste.
- **Text**: hostiteľ a správa monitora (najviac 400 znakov).
- **Klepnutie na oznámenie** otvorí HYPHA na **Problémy**, v priestore daného problému, s **vysvetlením príčiny** od AI S33D (keď je pre priestor zapnuté).
- **Potvrdiť** (Android a počítače) potvrdí problém bez otvorenia aplikácie, reláciou vášho prehliadača: do oznámenia sa nevkladá žiadny token. Potrebujete v priestore aspoň rolu **Člen**. Ak vaša relácia vypršala, oznámenie to uvedie: otvorte HYPHA, prihláste sa znova a potvrďte. iPhone a iPad pri týchto oznámeniach tlačidlá nezobrazujú: klepnite na oznámenie a potvrďte v **Problémoch**.
- Návrat do OK nahradí oznámenie o výstrahe; opakované oznámenie zariadenie znova rozozvučí.

## Súkromie a obmedzenia

- Správa je pre zariadenie zašifrovaná (RFC 8291), skôr než odíde: push služba prehliadača (Google pre Chrome a Android, Apple, Mozilla, Microsoft) ju prenáša, bez toho aby ju mohla prečítať.
- Push služba uchováva správu 24 hodín, kým je zariadenie offline. Ak sa v tom čase stane výstraha aj jej obnovenie, doručí sa len posledný stav.
- Na Androide vyžaduje spoľahlivá pohotovosť, aby šetrenie batérie prehliadač nebrzdilo (Nastavenia › Aplikácie › Chrome › Batéria › Bez obmedzenia).
- Bez siete aplikácia zobrazí stránku o tom, že HYPHA je offline; v zariadení neuchováva žiadne údaje, len súbory rozhrania, obnovované pri každej aktualizácii HYPHA.

## Vlastné hostovanie

Push oznámenia potrebujú kľúč VAPID špecifický pre váš server:

```bash
docker compose exec api python -m hypha vapid-key
```

Vypísaný riadok (`HYPHA_VAPID_PRIVATE_KEY=…`) pridajte do súboru `.env` a potom spustite `docker compose up -d`. Zmena tohto kľúča prinúti všetkých používateľov znova povoliť oznámenia na svojich zariadeniach. `HYPHA_VAPID_SUBJECT` (voliteľné) oznamuje push službám kontakt prevádzkovateľa (`mailto:` alebo `https:`); predvolene verejnú adresu HYPHA.

Rozhranie musí byť poskytované cez HTTPS s certifikátom, ktorému zariadenia dôverujú (certifikát podpísaný sám sebou službe service worker zabráni), a server musí dosiahnuť na push služby prehliadačov cez HTTPS (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
