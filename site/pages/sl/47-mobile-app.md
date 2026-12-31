---
id: mobile
path: /sl/docs/mobile-app/
title: "HYPHA na telefonu: namestljiva aplikacija in potisna obvestila"
nav: Mobilna aplikacija
section: Alarmi in ukrepanje
order: 47
updated: 2026-12-30
description: Namestite HYPHA kot aplikacijo v Androidu, na iPhonu (iOS 16.4 ali novejši) ali na računalniku, vklopite potisna obvestila, prejmite alarm, preberite vzrok in ga potrdite iz obvestila.
lead: Aplikacija za dežurstvo, iz trgovin ali neposredno iz brskalnika. HYPHA se namesti iz brskalnika, zazvoni na telefonu, odpre težavo z razlago njenega vzroka in se potrdi z enim dotikom.
---
## Iz trgovine App Store ali Google Play

Aplikacija HYPHA je na voljo v [App Store](https://apps.apple.com/app/id6844237104) (iPhone) in [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Pokaže težave, njihov vzrok in gostitelje, potrdi opozorilo in prejema obvestila, šifrirana samo za vaš telefon. Od različice 1.1 zavihek **Razišči** odpre druge strani vaše HYPHA: metrike, dnevnike, monitorje, incidente, nadzorne plošče in nastavitve.

Ob prvem zagonu pustite hypha.s33d.fr ali tapnite **Drugi strežnik** in vnesite naslov svojega strežnika, nato se prijavite. Preostanek te strani opisuje namestitev iz brskalnika.

## Namestitev HYPHA

Vmesnik HYPHA se namesti kot aplikacija: ikona na začetnem zaslonu, lastno okno, odpiranje neposredno na **Težave**, bližnjici do Težav in Incidentov (dolg pritisk na ikono, v Androidu in na računalnikih).

### Android

1. V Chromu (ali Edgeu, Samsung Internetu) odprite https://hypha.s33d.fr in se prijavite.
2. Meni **⋮** › **Namesti aplikacijo** (glede na različico: **Dodaj na začetni zaslon**). Gumb **Namesti HYPHA** v **Nastavitve › Profil** naredi isto, kadar ga brskalnik ponuja.
3. Odprite HYPHA z njene ikone.

### iPhone in iPad (iOS 16.4 ali novejši)

Na iPhonu in iPadu obvestila delujejo samo v aplikaciji, dodani na začetni zaslon, ne v zavihku Safarija.

1. V **Safariju** odprite https://hypha.s33d.fr.
2. Gumb **Skupna raba** › **Dodaj na začetni zaslon** › **Dodaj**.
3. Odprite HYPHA z nove ikone, se prijavite in nato vklopite obvestila (spodaj).

### Računalnik

V Chromu ali Edgeu se ikona za namestitev prikaže na koncu naslovne vrstice (ali meni › **Namesti HYPHA**). Firefox in Safari na namizju prav tako prejemata potisna obvestila v zavihku, brez namestitve.

## Vklop obvestil na napravi

V **Nastavitve › Profil**, blok **Potisna obvestila na tej napravi**:

1. **Vklopi obvestila na tej napravi**: brskalnik zaprosi za dovoljenje; sprejmite.
2. **Pošlji preizkus**: v nekaj sekundah prispe preizkusno obvestilo HYPHA.

**Moje naprave** našteje naprave, naročene na vaš račun (zadnje uspešno pošiljanje, zadnja napaka); **Odstrani** eno odjavi. Največ deset naprav na osebo. Naprava pripada osebi, ne prostoru: prejema kanale vseh prostorov, ki to osebo imenujejo. **Odjava** iz HYPHA napravo odjavi od obvestil, tako da skupna naprava ne prejema več vaših alarmov.

Če so bila obvestila enkrat zavrnjena, brskalnik ne vpraša znova: dovolite jih v nastavitvah spletnega mesta (ključavnica v naslovni vrstici ali telefonove nastavitve › obvestila), nato se vrnite v svoj profil.

## Kanal „Potisna obvestila“

Skrbnik kanal ustvari v **Nastavitve › Kanali za obveščanje** › **Nov kanal**, vrsta **Potisna obvestila**:

- **Vsi člani prostora** ali **Izbrani člani**;
- vsak prejemnik prejema na napravah, ki jih je vklopil; član, odstranjen iz prostora, ne prejme ničesar več;
- kanal pripnite na monitorje (ali stopnjevanja) kot vsak drug kanal; **Pošlji preizkus** pove, na koliko naprav je šel preizkus.

## Obvestilo

- **Naslov**: stanje, prioriteta in monitor, na primer alarm, P1 in monitor za skoraj poln disk; opomnik, stopnjevanje ali monitor, ki niha, to povedo najprej.
- **Besedilo**: gostitelj in sporočilo monitorja (največ 400 znakov).
- **Dotik obvestila** odpre HYPHA na **Težave**, v prostoru težave, z **razlago vzroka** umetne inteligence družbe S33D (kadar je za prostor vklopljena).
- **Potrdi** (Android in računalniki) potrdi težavo, ne da bi odprli aplikacijo, s sejo vašega brskalnika: v obvestilo ni vstavljen noben žeton. V prostoru potrebujete vsaj vlogo **Član**. Če je vaša seja potekla, obvestilo to pove: odprite HYPHA, se znova prijavite in nato potrdite. iPhone in iPad na teh obvestilih ne prikazujeta gumbov: dotaknite se ga in nato potrdite v **Težave**.
- Vrnitev v OK nadomesti obvestilo o alarmu; opomnik napravo znova zazvoni.

## Zasebnost in omejitve

- Sporočilo je pred odhodom šifrirano za napravo (RFC 8291): storitev potisnih obvestil brskalnika (Google za Chrome in Android, Apple, Mozilla, Microsoft) ga prenese, ne da bi ga lahko prebrala.
- Storitev potisnih obvestil hrani sporočilo 24 ur, medtem ko je naprava brez povezave. Če se v tem času zgodita alarm in njegova ponovna vzpostavitev, je dostavljeno samo zadnje stanje.
- V Androidu zanesljivo dežurstvo zahteva, da varčevanje z baterijo brskalnika ne zadržuje (nastavitve › aplikacije › Chrome › baterija › neomejeno).
- Brez omrežja aplikacija prikaže stran, ki sporoča, da je HYPHA brez povezave; v napravi ne hrani nobenih podatkov, samo datoteke vmesnika, obnovljene ob vsaki posodobitvi HYPHA.

## Lastno gostovanje

Potisna obvestila potrebujejo ključ VAPID, značilen za vaš strežnik:

```bash
docker compose exec api python -m hypha vapid-key
```

Izpisano vrstico (`HYPHA_VAPID_PRIVATE_KEY=…`) dodajte v datoteko `.env`, nato `docker compose up -d`. Sprememba tega ključa prisili vse uporabnike, da na svojih napravah znova vklopijo obvestila. `HYPHA_VAPID_SUBJECT` (neobvezno) storitvam potisnih obvestil sporoči stik upravljavca (`mailto:` ali `https:`); privzeto javni naslov HYPHA.

Vmesnik mora biti postrežen prek HTTPS s potrdilom, ki mu naprave zaupajo (samopodpisano potrdilo prepreči service worker), strežnik pa mora prek HTTPS doseči storitve potisnih obvestil brskalnikov (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
