---
id: billing
path: /hu/docs/plans-and-billing/
title: Csomagok, korlátok és számlázás
nav: Csomagok és számlázás
section: Adminisztráció
order: 51
updated: 2026-11-19
description: Válassz és válts HYPHA-csomagot, értsd meg a Découverte korlátait, a Pro használat szerinti számlázását, az éves vállalást, az áfát, a számlákat és a visszatérést a Découverte-re.
lead: A Beállítások › Csomag és számlázás oldal megmutatja a csomagodat, a korlátaidat, a használatodat és az időszak becslését. Az árak az Árak oldalon vannak.
---
{{video:7-formule-et-consommation}}

## Csomagok dióhéjban

| Csomag | Kinek | Ár ÁFA nélkül |
|---|---|---|
| Libre | saját üzemeltetés, korlát nélkül | 0 € |
| Découverte | üzemeltetett szolgáltatás, kipróbáláshoz vagy kis gépparkhoz | 0 €, bankkártya nélkül |
| Pro | üzemeltetett szolgáltatás, használat szerint | 2 € gazdagépenként és havonta, éves csomagnál 1,50 € |
| Entreprise | Pro, garantált támogatással és GDPR-szerződéssel | Pro + 250 € havonta |

Minden csomag részletesen az [Árak](/hu/pricing/) oldalon szerepel, a szerződéses szabályok pedig az [értékesítési feltételekben](/hu/terms/).

## A Csomag és számlázás oldal

A **Beállítások › Csomag és számlázás** megmutatja:

- a csomagodat, az előfizetés állapotát, az aktuális időszakot, az alkalmazott áfát, a választott megőrzést;
- a **Korlátok és használat** részt: az elmúlt órában aktív gazdagépek és eszközök, ma fogadott naplók és nyomkövetések, az S33D-ből futtatott tesztek, állapotoldalak, a havi magyarázatok;
- a korlát miatt az elmúlt 24 órában **elutasított gazdagépeket**;
- az **aktuális időszak becslését**, a számlával azonos módon kiszámítva, Découverte csomagnál pedig azt, hogy a Pro mennyibe kerülne ebben a hónapban a te használatoddal.

Csak a munkaterület **tulajdonosa** választ csomagot és kezeli a számlázást.

## Amikor a Découverte egyik korlátját eléri

A HYPHA sosem számláz csendben: az elért korlát elutasítja, ami azon túl van, jelzi, és nem számláz semmit.

| Korlát | Mi történik |
|---|---|
| 5 aktív gazdagép | a már jelen lévő gazdagépek megtartják a helyüket; egy további gazdagépet elutasít a rendszer, és az adatait nem tárolja. Az egy órán át néma gazdagép felszabadítja a helyét. |
| 10 eszköz vagy felhőerőforrás | ugyanaz a szabály |
| naponta 500 MB napló és nyomkövetés | a küldéseket éjfélig (UTC) elutasítja a rendszer; az elutasított sorokat megszámolja |
| 10 az S33D-ből futtatott teszt, legfeljebb 5 percenként | egy további teszt létrehozását elutasítja; az ügynökeid által futtatott tesztet nem korlátozza |
| havonta 30 MI-magyarázat | a hónap 1-jén újra elérhető |
| 1 állapotoldal | egy további oldal létrehozását elutasítja |

A felületen egy szalag, valamint az ügynöknek visszaküldött üzenet megmondja, melyik korlátot érted el. Az ügynök ilyenkor tárolás nélkül eldobja az elutasított küldést, hogy ne töltse meg a pufferét.

Megőrzés a Découverte csomagon: a naplók és nyomkövetések 3 napig láthatók, a metrikák 1 napig teljes felbontásban és 30 napig 5 perces felbontásban.

## A szolgáltatást védő korlátok

A csomagkorlátokon felül a Découverte csomagú munkaterületnek napi korlátjai vannak (UTC-nap), amelyek a közös szolgáltatást védik: a mért legnagyobb munkaterületnél legalább tízszer magasabbra vannak állítva, és a normál használat meg sem közelíti őket. A gazdagépenként fizetett Pro és Entreprise csomagnak nincs ilyen, ahogy az S33D belső csomagjának és a saját üzemeltetésnek sincs.

| Jel | Korlát naponta |
|---|---|
| Metrikapontok | 450 millió |
| Ellenőrzési eredmények | 30 millió |
| Események | 1 millió |
| Folyamatsorok | 30 millió |
| Hálózati kapcsolat sorok | 50 millió |
| Konténersorok | 20 millió |
| Leltári csomagok | 5 millió |
| Adatbázis-lekérdezések (DBM) | 2 millió |
| RUM-események | 20 millió munkaterületenként, 5 millió alkalmazásonként |
| Aktív metrika-adatsorok (24 órán belül látva) | 200 000 |

Az elért korlát éjfélig (UTC) elutasítja az adott jel küldéseit (402-es válasz, amelyet az ügynök eldob), megszámolja őket, eseményt ír a munkaterületen, és szalagot mutat a **Beállítások › Csomag és számlázás** alatt. Az adatsor-korlátnál csak az új adatsorokat utasítja el: az ismert adatsorok mennek tovább. Csomagtól függetlenül minden betöltési kulcs percenként és szolgáltatásfolyamatonként 6000 kérésre is korlátozott (429-es válasz, amelyet az ügynök később újra elküld). Írj a [contact@s33d.fr](mailto:contact@s33d.fr) címre, ha egy korlát akadályozza a normál használatot.

## Váltás Pro-ra

1. **Beállítások › Csomag és számlázás › Pro választása**.
2. Válassz havi számlázást (vállalás nélkül) vagy éves számlázást (vállalt gazdagépek száma, előre fizetve).
3. Add meg a számlázási e-mail-címet, az országot, vállalkozásnál pedig a cégnevet és az uniós adószámot.
4. A fizetés a Stripe biztonságos oldalán történik. A csomag azonnal bekapcsol, amint a Stripe megerősíti a fizetést.

## Hogyan számláz a Pro

- **A gazdagépek tényleges használat szerint**, óránként számolva, nem a csúcs szerint: a hónap felében jelen lévő gazdagép fél gazdagép-hónapnak számít.
- **Hálózati eszközök és felhőerőforrások**: egyenként 0,50 € ÁFA nélkül havonta, ezek is óránként számolva.
- **Naplók és nyomkövetések**: gazdagépenként és havonta 10 GB napló és 5 GB nyomkövetés benne van, a munkaterületen belül összevonva; fölötte 0,10 € ÁFA nélkül a fogadott gigabájtonként.
- **Bővített megőrzés** (opció): 30 nap (+0,05 € ÁFA nélkül a fogadott gigabájtonként) vagy 90 nap (+0,15 € ÁFA nélkül a fogadott gigabájtonként), a választás napjától fogadott naplókra és nyomkövetésekre.
- **Az S33D-ből futtatott tesztek**: 50 teszt benne van; fölötte 1 € ÁFA nélkül 10 000 futtatásonként.
- A havi időszak a hónap 1-jétől az utolsó napjáig tart. A használatot óránként elküldi a Stripe-nak a rendszer; a hónap számlája az összeget veszi át.
- **Éves**: a vállalt gazdagépeket előre kell fizetni (18 € ÁFA nélkül gazdagépenként és évente); a vállalást meghaladó órákra a havi ár vonatkozik.

## ÁFA és számlák

- Az árak ÁFA nélkül értendők. Francia ÁFA 20%-kal.
- Egy másik európai uniós országbeli vállalkozás érvényes adószámmal (a Stripe ellenőrzi a VIES-sel): fordított adózás, a számla alján feltüntetve.
- Számlák és fizetési mód: a **Fizetés és számlák** gomb, amely megnyitja a Stripe portálját.
- A HYPHA soha nem látja a bankadataidat.

## Kedvezmények

- Nonprofit szervezetek, oktatás, kutatás: −50% a Pro gazdagépekre, igazolással, az S33D-nél kérésre; az S33D alkalmazza a kedvezményt a munkaterületeden.
- Helyi hatóságok: Pro ár, francia közigazgatási kifizetési megbízással (mandat administratif) is fizethetnek.

## Váltás vagy leállítás

- **Váltás Entreprise-ra**: hozzáadódik a havi 250 € ÁFA nélküli díj, az aktuális hónapra arányosítva. A **Vissza Pro-ra** arányos jóváírással törli.
- **Vissza a Découverte-re**: az előfizetés az aktuális időszak (vagy az éves vállalás) végén megszűnik. Az időszak használatát még számlázza a rendszer, majd a Découverte korlátai érvényesek.
