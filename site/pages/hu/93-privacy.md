---
id: privacy
kind: page
path: /hu/privacy/
title: A HYPHA adatvédelmi tájékoztatója
updated: 2026-12-19
description: "Hogyan kezeli az S33D a személyes adatokat a HYPHA szolgáltatásban: fiók- és számlázási adatok, az ügyfelek megfigyelési adatai, megőrzési idők, adatfeldolgozók, franciaországi üzemeltetés, az érintettek jogai."
lead: "A HYPHA-t az S33D a saját infrastruktúráján üzemelteti, Franciaországban. Ez az oldal megmondja, milyen adatokat kezelünk, miért, mennyi ideig, kikkel, és hogyan gyakorolhatod a jogaidat. A 2026. december 17-i változat. Ez a magyar fordítás tájékoztató jellegű; a francia változat az irányadó."
---
> Ez a fordítás tájékoztató jellegű. Kizárólag a francia változat az irányadó.

## 1. Ki kezeli az adataidat

Az **S33D**, 1000 € jegyzett tőkéjű francia SARL (korlátolt felelősségű társaság), douai-i kereskedelmi és cégjegyzék (RCS Douai) 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Franciaország. Kapcsolat az adataiddal kapcsolatos bármely kérdéssel: [contact@s33d.fr](mailto:contact@s33d.fr).

Az S33D két minőségben jár el:

| Adatok | Az S33D szerepe |
|---|---|
| Fiókok, tagok, számlázás, támogatás, biztonság, a webhely és a felület mérése | **adatkezelő** |
| Az ügyfelek által küldött megfigyelési adatok (metrikák, naplók, nyomkövetések, leltár, események) | **adatfeldolgozó** az ügyfél számára, aki az adatkezelő |

Saját üzemeltetésnél (Libre csomag) az S33D semmilyen adatot nem kap: minden az ügyfél szerverén marad.

## 2. Azok az adatok, amelyeknek az S33D az adatkezelője

| Adatok | Cél | Jogalap | Megőrzés |
|---|---|---|---|
| Fiók: azonosító, e-mail-cím, név, az utolsó bejelentkezés dátuma | a hozzáférés létrehozása és védelme, összekapcsolás a munkaterületekkel | szerződés teljesítése | amíg a fiók létezik; kérésre törlés, vagy az S33D-fiókod törlése után 25 órán belül |
| Munkaterületek: tagság, szerep, meghívások | a jogok kezelése egy munkaterületen belül | szerződés teljesítése | amíg a munkaterület létezik; a tagságod a fiókoddal együtt megszűnik |
| Munkamenet: `__Host-hypha_session` süti, a munkamenet IP-címe és böngészője | bejelentkezve tartani | szerződés teljesítése | 7 nap |
| Az iOS- és Android-alkalmazások munkamenete: bejelentkezési token az eszköz kulcskarikájában (iOS) vagy titkosított tárhelyén (Android), IP-cím és alkalmazásverzió | az alkalmazás bejelentkezve tartása | szerződés teljesítése | 90 nap, megújul, amíg az alkalmazást használod; kijelentkezéskor törlődik |
| Értesítések az eszközön: eszköztoken (alkalmazás) vagy feliratkozási cím (böngésző), az értesítések titkosítási kulcsai, nyelv | az általad választott riasztások küldése | szerződés teljesítése | amíg az értesítések be vannak kapcsolva; törlődnek, amint az Apple, a Google vagy a böngésző kiadója jelzi, hogy az eszköz megszűnt |
| Auditnapló: szerző, művelet, objektum, dátum, IP-cím, böngésző | biztonság, a módosítások bizonyítása | jogos érdek | 13 hónap; a fiókod törlésekor a bejegyzéseidből törlődik a neved, az IP-címed és a böngésződ |
| Számlázás: cégnév, számlázási e-mail-cím, ország, adószám, előfizetés, használat, számlák | a fizetős csomagok számlázása | szerződés teljesítése, jogi kötelezettség | 10 év a számviteli bizonylatokra |
| Kapcsolattartás a támogatással | a kérések megválaszolása | szerződés teljesítése, jogos érdek | 3 év az utolsó kapcsolattartás után |
| A szerver műszaki naplói: IP-cím, dátum, kért oldal, böngésző | a szolgáltatás biztonsága és megfelelő működése | jogos érdek, jogi kötelezettség | legfeljebb 1 év |
| A felület mérése: oldalmegtekintések, betöltési idők, JavaScript-hibák, címparaméterek nélkül | a felület lassúságainak és hibáinak javítása | jogos érdek | 30 nap |
| Az iOS- és Android-alkalmazás mérése, a hozzájárulásod után: megnyitott képernyők, mozdulatok, hibák és összeomlások, hívások a hypha.s33d.fr felé (cím paraméterek nélkül, állapot, időtartam), a fiókod száma, az eszköz típusa és a rendszer verziója | az alkalmazás hibáinak javítása | hozzájárulás, amelyet bármikor visszavonhatsz az alkalmazás Beállításaiban | 30 nap |

Az S33D-fiók több S33D-szolgáltatásba való bejelentkezésre szolgál. Ha a Google-lal, a Microsofttal, az Apple-lel, a Facebookkal vagy a GitHubbal jelentkezel be, az S33D csak az azonosítódat, az ellenőrzött e-mail-címedet és a nevedet kapja meg attól a szolgáltatótól; a jelszavadhoz soha nem fér hozzá.

Az S33D nem ad el adatot, és nem használja fel azokat reklámcélra.

## 3. Megfigyelési adatok

A Szolgáltatásnak az ügyfél által küldött adatok személyes adatokat tartalmazhatnak: felhasználónevek vagy IP-címek a naplókban, e-mail-címek, gépnevek, nyomkövetési attribútumok, a RUM-mal követett webhely látogatói által megtekintett oldalak címei. Ezekre az adatokra:

- az **ügyfél az adatkezelő**: ő választja ki, mit küld, ő tájékoztatja az érintetteket, és ő válaszol a kéréseikre;
- az **S33D az adatfeldolgozó**: ezeket az adatokat csak a Szolgáltatás nyújtásához dolgozza fel, az ügyfél konfigurációja szerint, az [értékesítési feltételek](/hu/terms/) 13. szakasza alapján; az Entreprise csomag tartalmaz egy aláírt adatfeldolgozási megállapodást;
- a magyarázatokat és az utólagos elemzéseket az S33D MI-modellje írja, a saját franciaországi szervereken. A modellnek küldött adatok egyetlen MI-szolgáltatóhoz sem kerülnek, és nem használják őket modell tanítására;
- az ügyfélnek vannak eszközei a küldött adatok korlátozására: maszkolás érkezéskor (a `secrets` szabály alapértelmezés szerint be van kapcsolva; kártyák, IBAN-ok, e-mail-címek, telefonszámok, nyilvános IP-címek, társadalombiztosítási számok választás szerint), kizáró szűrők, az ügynök által küldés előtt eldobott sorok.

### Megőrzési idők

A megtekinthetőség ideje a csomagtól függ; az adatokat ezután az adatbázis rendszeres tisztítása törli, az utolsó oszlopban feltüntetettek szerint.

| Adatok | Découverte | Pro és Entreprise | Legkésőbb törölve |
|---|---|---|---|
| Naplók és nyomkövetések | 3 nap | 15 nap; 30 vagy 90 nap a bővített megőrzés opcióval | a fogadás után 16 nappal; az opcióval 31 vagy 91 nappal |
| Teljes felbontású metrikák | 1 nap | 15 nap | 16 nap |
| 5 perces metrikák | 30 nap | 92 nap | 93 nap |
| Egyórás metrikák | nem látható | 15 hónap | 16 hónap |
| Adatbázis-lekérdezések (DBM) | 15 nap | 15 nap | 16 nap |
| A megfigyelt webhelyek RUM-eseményei | 30 nap | 30 nap | 31 nap |
| A megfigyelt webhelyek és alkalmazások felhasználói munkamenetei | az utolsó látogatás után 30 nap | az utolsó látogatás után 30 nap | az utolsó látogatás után 31 nap |
| Folyamatok, hálózati kapcsolatok, konténerek | 3 nap | 3 nap | 4 nap |
| Ellenőrzési eredmények | 30 nap | 30 nap | 31 nap |
| Szintetikus tesztek eredményei | 92 nap | 92 nap | 93 nap |
| Események és riasztásállapot-változások | 13 hónap | 13 hónap | 14 hónap |
| Hardver- és szoftverleltár | minden gazdagép legutóbbi jelentése | minden gazdagép legutóbbi jelentése | a gazdagép vagy a munkaterület törlésekor |

A munkaterület beállításait (monitorok, irányítópultok, csatornák, incidensek) addig őrzik, amíg a munkaterület létezik. A tulajdonos kérésére a munkaterületet és adatait ezeknek a határidőknek a megvárása nélkül törlik, a számlázási bizonylatok kivételével.

Amikor törlöd az S33D-fiókodat, a HYPHA normál körülmények között 25 órán belül törli a fiókodat és minden olyan munkaterületet, amelynek egyedüli tagja voltál, az adataival együtt. A megosztott munkaterület a többi tagnál marad: ha te voltál az egyetlen tulajdonosa, a legrégebbi adminisztrátor lesz a tulajdonos; az általad létrehozott API-kulcsok törlődnek, a címed pedig az incidensekben és az auditnaplóban semleges jelölésre cserélődik. Az értesítési csatornák úgy maradnak, ahogy a munkaterület beállította őket. A számlázási bizonylatokat 10 évig őrizzük, cégnév, számlázási e-mail-cím és adószám nélkül.

## 4. Címzettek és adatfeldolgozók

Az adatok csak azoknak az S33D-munkatársaknak érhetők el, akiknek a Szolgáltatáshoz szükségük van rájuk, és a munkaterület tagjainak a szerepük szerint. Az S33D a következő adatfeldolgozókat veszi igénybe:

| Adatfeldolgozó | Szerep | Adatok | Hely |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | a fizetős csomagok fizetése és számlázása | számlázási azonosító, e-mail-cím, ország, adószám, fizetési mód (a Stripe-nál megadva), összegek | Írország; lehetséges átadások az Egyesült Államokba, az Európai Bizottság által elfogadott általános adatvédelmi kikötésekkel fedezve |
| OVH SAS | az S33D két levelezési továbbító szerverének üzemeltetése | értesítő és jelentés e-mailek (címzett címe, a riasztás tartalma) | Franciaország |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) és a böngésző kiadója (Google, Mozilla, Apple, Microsoft) | az értesítések kézbesítése iPhone-ra, iPadre, androidos telefonra vagy böngészőbe | eszköztoken és végponttól végpontig titkosított értesítés, amelyet nem tudnak elolvasni; iPhone-on és iPaden általános szöveg („Új értesítés. Nyisd meg a HYPHA-t az elolvasásához.”) jelenik meg, ha az eszköz nem tudja visszafejteni | Egyesült Államok; az Európai Bizottság által elfogadott általános adatvédelmi kikötésekkel fedezett adattovábbítások |

Más adatfeldolgozó nem kap adatot a Szolgáltatástól: nincs közönségmérő eszköz, nincs hirdetési hálózat, nincs MI-szolgáltató. Az SMS-értesítések, amelyeket „hamarosan” jelzéssel hirdettek meg, megnyitásuk előtt e lista frissítését vonják maguk után.

Az ügyfél által beállított értesítési csatornák (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhookok) és jegykezelő eszközei (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) az ügyfél utasítására kapnak riasztásokat, és ha az ügyfél így dönt, a bejelentett incidenseit és karbantartásait is; ezek az ügyfél saját szolgáltatói. A HYPHA ezekben a jegykezelő eszközökben az általa nyitott jegyek állapotát és felelős személyét is újraolvassa. Hasonlóképpen a felhőösszekötők az ügyfél által kijelölt fiókokat olvassák, az ő saját ügynökeiről.

Az S33D törvényes keretek között kért adatokat kiadhat az azt kérő hatóságoknak.

## 5. Tárhely és adattovábbítás

A Szolgáltatást és adatait az S33D saját infrastruktúráján üzemeltetik, Franciaországban. Az egyetlen lehetséges, az Európai Unión kívüli adattovábbítás a Stripe fent leírt továbbítása, és azok, amelyeket az ügyfél az Unión kívül elhelyezkedő értesítési csatorna választásával vált ki.

## 6. Biztonság

Az S33D titkosítja a kommunikációt (HTTPS), az API-kulcsoknak csak az ujjlenyomatát őrzi, minden módosítást rögzít az auditnaplóban, munkaterületenként elkülöníti az adatokat, és alkalmazza a [Biztonság](/hu/docs/security/) oldalon leírt intézkedéseket. Egyetlen intézkedés sem szünteti meg az összes kockázatot: az S33D az ügyfelet érintő minden személyesadat-incidensről indokolatlan késedelem nélkül tájékoztatja.

## 7. Sütik és böngészőtárolás

| Név | Típus | Cél | Időtartam |
|---|---|---|---|
| `__Host-hypha_session` (`hypha_session` HTTPS nélküli, saját üzemeltetésű szerveren) | süti, szükséges | bejelentkezés a felületre | 7 nap |
| `__Host-hypha_oidc` (`hypha_oidc` HTTPS nélkül) | süti, szükséges | az S33D-fiókkal való bejelentkezés védelme | 10 perc |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | helyi tároló | a választott nyelv, téma, menü és frissítés | amíg ki nem törlöd őket |
| `hypha_rum_sid` | munkamenet-tároló | a felület teljesítményének mérése | 30 perc inaktivitás, és a lap bezárása |
| `hypha_sid` | süti, közönségmérés (a hozzájárulásod után) | a felület általad megtekintett oldalainak összekapcsolása a szerver által fogadott kérésekkel | 30 perc inaktivitás |

Nincs reklám- vagy közösségi hálózati süti. A Stripe fizetési oldala saját sütiket állít be, a Stripe szabályzata szerint.

A RUM-szkript, amelyet az ügyfél a saját webhelyeire helyez, beállít egy `hypha_sid` sütit: egy véletlenszerűen generált munkamenet-azonosítót, amely 30 perc inaktivitás után törlődik, és amelyet az ügyfél szerverének hozzáférési naplói újra megtalálnak (a `data-cookie="false"` beállítás kikapcsolja). Rögzíti a megtekintett oldalakat, a kattintásokat (az elem neve, soha nem egy beírt érték) és a hálózati hívásokat (cím paraméterek nélkül, állapot, időtartam), és alapértelmezés szerint eltávolítja a címparamétereket. Az Android és iOS SDK-k ugyanezeket az adatokat rögzítik az ügyfél alkalmazásaiban. A hozzáférési naplókból újraépített munkamenetek soha nem őrzik meg egy süti értékét: csak egy, a munkaterületre jellemző titokkal kiszámított ujjlenyomatot. Az ügyfél tájékoztatja a látogatóit erről a mérésről, és beszerzi a hozzájárulásukat, ahol a jogszabály előírja. Ha az ügyfél elküldi szerverei hozzáférési naplóit, a látogatottsági oldal a webhelyei látogatásait és azok forrását is számolja: a cím és a böngésző ugyanazzal a titokkal számított ujjlenyomata erre legfeljebb négy napig szolgál, utána csak napi számok maradnak. Az S33D így számolja a hypha.s33d.fr látogatásait is.

## 8. A jogaid

Jogod van a hozzáféréshez, a helyesbítéshez, a törléshez, a korlátozáshoz, az adathordozhatósághoz és a tiltakozáshoz, valamint ahhoz, hogy rendelkezz az adataid sorsáról a halálod után. Írj a [contact@s33d.fr](mailto:contact@s33d.fr) címre; egy hónapon belül válaszolunk. Személyazonosságod igazolása kérhető, ha kétség merül fel a kilétedet illetően.

A megfigyelési adatok esetén először a HYPHA-t használó ügyfelet keresd: ő az adatkezelő. Az S33D minden kapott kérést továbbít az ügyfélnek.

Panaszt tehetsz a CNIL-nél, a francia adatvédelmi hatóságnál (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), vagy a saját országod hatóságánál.

### A fiókod törlése

A HYPHA-fiókod az S33D-fiókod. Így törölheted, böngészőből vagy a HYPHA alkalmazásból (Beállítások, „Fiókom törlése”):

1. nyisd meg a [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) oldalt, és jelentkezz be;
2. erősítsd meg a törlést.

A HYPHA 25 órán belül törli a fiókodat, a böngészős és alkalmazásbeli munkameneteidet, az értesítésekre regisztrált eszközeidet, az API-kulcsaidat és minden munkaterületet, amelynek egyedüli tagja voltál, az adataival együtt. Megmaradnak a számlázási bizonylatok, 10 évig, cégnév, számlázási e-mail-cím és adószám nélkül, valamint az auditnapló sorai, legfeljebb 13 hónapig, a neved, az IP-címed és a böngésződ nélkül. Ha az adataid egy részét a fiók törlése nélkül szeretnéd törölni, írj a [contact@s33d.fr](mailto:contact@s33d.fr) címre.

## 9. Módosítások

Ez a tájékoztató változhat, különösen új funkciókkal. A változat dátuma az oldal tetején áll; a fontos módosításokat e-mailben jelentik be a munkaterületek tulajdonosainak.
