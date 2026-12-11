---
id: faq
kind: page
path: /hu/faq/
title: HYPHA gyakran ismételt kérdések
updated: 2026-11-19
description: "Válaszok a HYPHA-val kapcsolatos gyakori kérdésekre: ár, csomagok, adattárolás, ügynök, biztonság, MI, saját üzemeltetés, lemondás."
lead: Rövid válaszok a leggyakrabban feltett kérdésekre. A részletek a dokumentációban vannak.
---
## A termék

### Mi a HYPHA?

A HYPHA az S33D megfigyelési platformja: szervermetrikák, naplók, nyomkövetések, hálózat, felhők, riasztások és állapotoldalak egy helyen. Megmondja a leállás valószínű okát a bizonyítékaival együtt, a te nyelveden, majd javasolja a javítást, amelyet egy kattintással jóváhagysz.

### Mit tud megfigyelni?

Linux- és Windows-szervereket, Docker-konténereket, Kubernetes-fürtöket, adatbázisokat (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), web- és levelezőszervereket, SNMP-n keresztül kapcsolókat, NAS-eszközöket, nyomtatókat és szünetmentes tápegységeket, AWS-, Azure-, Google Cloud-, OVHcloud- és Scaleway-fiókokat, vSphere-, Proxmox-, Hyper-V- és KVM-hipervizorokat, webhelyeket és API-kat szintetikus tesztekkel, valamint az alkalmazásaidat OpenTelemetryn keresztül.

### Leváltja a HYPHA a jelenlegi eszközeinket?

A HYPHA lefedi az infrastruktúra-megfigyelést, a naplókat, a nyomkövetéseket, a szintetikus teszteket, a riasztásokat, az incidenseket és az állapotoldalakat. A metrikanevei a Datadog konvencióit követik, és fogadja az OpenTelemetryt és a StatsD-t: az irányítópultjaid és a műszerezett alkalmazásaid gyorsan megtalálják az útjukat.

### Milyen nyelveken?

A felület, a dokumentáció és a leállásmagyarázatok 22 nyelven léteznek.

## Árak és csomagok

### Ingyenes a HYPHA?

Igen, kétféleképpen: a **Libre** csomag (a szoftver a te szervereden, korlátok nélkül) és a **Découverte** csomag (az S33D üzemelteti, 5 gazdagép, bankkártya nélkül). A **Pro** csomag 2 €-ba kerül ÁFA nélkül gazdagépenként és havonta, éves csomagnál 1,50 €-ba. Lásd az [árakat](/hu/pricing/).

### Hogyan számolják a gazdagépeket?

Tényleges használat szerint, óránként, a hónap során, nem a csúcs szerint. A harminc napból tíz napig futó szerver egy gazdagép-hónap egyharmadának számít. Egy SNMP-eszköz vagy egy összekötő által olvasott felhőerőforrás a Pro csomagon havonta 0,50 €-ba kerül ÁFA nélkül.

### Mi történik, ha elérem a Découverte egyik korlátját?

Ami azon túl van, azt elutasítja a rendszer, és a felület szól neked: egy hatodik gazdagépet nem tárol, az 500 MB feletti naplókat éjfélig (UTC) elutasítja, a magyarázatok a hónap 1-jén térnek vissza. Soha semmit nem számláznak fizetős csomagra váltás nélkül.

### Van kötöttség?

A havi csomagnál nincs: akkor hagyod abba, amikor akarod, az előfizetés az aktuális hónap végéig tart. Az éves csomag egy évre vállal egy gazdagépszámot, előre fizetve, 25% kedvezményért cserébe.

### Az árak ÁFÁ-val vagy anélkül értendők?

Anélkül. Hozzáadódik a 20%-os francia ÁFA; az érvényes adószámmal rendelkező, másik európai uniós országbeli vállalkozásra fordított adózás vonatkozik.

### Van kedvezmény?

Igen: −50% a Pro árából nonprofit szervezeteknek, oktatásnak és kutatásnak, igazolással. A helyi hatóságok a Pro árat fizetik, és fizethetnek francia közigazgatási kifizetési megbízással (mandat administratif).

### Hogyan fizetek?

Bankkártyával, a Stripe biztonságos oldalán. Az S33D soha nem látja a bankadataidat. Az Entreprise csomag elfogad megrendeléseket és francia közigazgatási kifizetési megbízásokat (mandat administratif).

## Adatok és biztonság

### Hol tárolják az adataimat?

Az S33D saját infrastruktúráján, Franciaországban. Az MI-magyarázatokat az S33D szerverein írják: semmi sem megy MI-szolgáltatóhoz. Saját üzemeltetésnél semmi sem hagyja el a szerveredet.

### Meddig őrzik az adataimat?

A csomagtól függ: a Découverte csomagon a naplókat és nyomkövetéseket 3 napig, a metrikákat 30 napig; a Pro csomagon a naplókat és nyomkövetéseket 15 napig (opcióként 30 vagy 90 napig), a metrikákat legfeljebb 15 hónapig egyórás felbontásban. Lásd az [adatvédelmi tájékoztatót](/hu/privacy/).

### Biztonságos az ügynök?

Nem nyit portot: HTTPS-en küldi az adatait, és maga kérdezi le a szervert. A frissítései alá vannak írva és ellenőrizve. Az összekötők csak olvasásra szóló fiókokat használnak. A javítások alapértelmezés szerint ki vannak kapcsolva, és bekapcsolva csak a te engedélyezett, megnevezett műveleteidet engedik át. Lásd: [Biztonság](/hu/docs/security/).

### Elkerülhető az érzékeny adatok küldése?

Igen. A `secrets` maszkolási szabály alapértelmezés szerint eltávolítja a tokeneket, jelszavakat és kulcsokat a naplókból, még az írás előtt. A többi szabály (kártyák, IBAN-ok, e-mail-címek, telefonszámok, IP-címek, társadalombiztosítási számok) egy kattintással bekapcsolható. A kizáró szűrők teljes sorokat dobnak el, és az ügynöknek megmondható, hogy bizonyos sorokat soha ne küldjön.

### Rendszergazdai hozzáférést kell adnunk a felhőinkhez?

Nem. Minden összekötő a legkisebb olvasási jogosultságot kéri: Reader szerep az Azure-nál, `compute.viewer` a Google-nél, néhány `Describe` művelet az AWS-nél, `GET` kérések az OVHcloudnál.

## MI és javítás

### Hogyan működik a leállás magyarázata?

Egy riasztáson, gazdagépen, naplósoron vagy nyomkövetésen a HYPHA összegyűjti a naplókat, metrikákat, ellenőrzéseket, eseményeket és folyamatokat, majd az S33D modellje leírja, mi történik, mi a valószínű ok a bizonyítékaival, mi a javítás, és hogyan előzhető meg. Számíts 10–90 másodpercre.

### Magától cselekszik az MI a szervereimen?

Nem. Egy megnevezett műveletet javasol (például egy szolgáltatás újraindítását). Egy ember egy kattintással jóváhagyja, és az ügynök csak akkor futtatja le, ha a gazdagép konfigurációja engedi.

## Telepítés

### Hogyan telepítem az ügynököt?

Egy paranccsal Linuxon vagy Windowson, amelyet a **Beállítások › Ügynök telepítése** oldal ad meg. Vannak `.deb` és `.rpm` csomagok és egy Docker-kép is. Lásd: [Első lépések](/hu/docs/getting-started/).

### Lassítja az ügynök a szervereimet?

Egy mag egy százalékánál és 60 MB memóriánál kevesebbre törekszik, alacsony prioritással fut, és a systemd korlátozza elszabadulás esetén.

### Üzemeltethetjük magunk a HYPHA-t?

Igen, Docker Compose-szal: ez a Libre csomag, ingyenes és korlátok nélkül. Lásd: [Saját üzemeltetés](/hu/docs/self-hosting/).

## Fiók

### Hogyan hagyom abba?

Térj vissza a Découverte-re a **Beállítások › Csomag és számlázás** oldalon: az előfizetés az időszak végén megszűnik. A fiókod és az adataid törléséhez írj a [contact@s33d.fr](mailto:contact@s33d.fr) címre.

### Kihez fordulhatok?

Az S33D-hez, a [contact@s33d.fr](mailto:contact@s33d.fr) címen.
