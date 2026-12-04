---
id: terms
kind: page
path: /hu/terms/
title: A HYPHA értékesítési feltételei
updated: 2026-11-19
description: "Az S33D által üzemeltetett HYPHA szolgáltatás általános értékesítési feltételei: Découverte, Pro és Entreprise csomagok, árak, használat szerinti számlázás, fizetés, lemondás, adatok, felelősség."
lead: "Ezek a feltételek szabályozzák az S33D által a hypha.s33d.fr címen üzemeltetett HYPHA szolgáltatás használatát. A 2026. november 19-i változat. Ez a magyar fordítás tájékoztató jellegű; a francia változat az irányadó."
---
> Ez a fordítás tájékoztató jellegű. Kizárólag a francia változat az irányadó.

## 1. Tárgy

Ezek az általános értékesítési feltételek („Feltételek”) szabályozzák az S33D által üzemeltetett, a hypha.s33d.fr címen elérhető **HYPHA** megfigyelési szolgáltatás („Szolgáltatás”) nyújtását a **Découverte**, **Pro** és **Entreprise** csomagjaiban. Munkaterület létrehozása vagy csomagra való előfizetés a hatályos Feltételek elfogadását jelenti.

A **Libre** csomag (az ügyfél által a saját szervereire telepített szoftver) nem az S33D által nyújtott szolgáltatás: erre a szoftverlicencek vonatkoznak, a szerverre és a felületre az AGPL v3, az ügynökre az Apache 2.0, nem pedig ezek a Feltételek.

## 2. Szolgáltató

A Szolgáltatást az **S33D** nyújtja, amely 1000 € jegyzett tőkéjű francia SARL (korlátolt felelősségű társaság), a douai-i kereskedelmi és cégbíróságnál (RCS Douai) a 131 908 329 szám alatt nyilvántartva, közösségi adószáma FR16131908329, székhelye: 6 Résidence Beauséjour, 59310 Faumont, Franciaország. Kapcsolat: [contact@s33d.fr](mailto:contact@s33d.fr). Lásd a [jogi közleményt](/hu/legal-notice/).

## 3. Ügyfelek

A Szolgáltatás vállalkozásoknak, nonprofit szervezeteknek, oktatási és kutatási intézményeknek, helyi hatóságoknak és magánszemélyeknek szól. A fogyasztókra vonatkozó külön rendelkezések (10. és 16. szakasz) csak a szakmai tevékenységén kívül eljáró ügyfélre vonatkoznak.

## 4. Fiók és munkaterület

A hozzáférés S33D-fiókkal történik. Az első bejelentkezés létrehoz egy **munkaterületet** a Découverte csomagon, amelynek felhasználója a **tulajdonosa**. Csak a tulajdonos választ csomagot és kezeli a számlázást; a tulajdonos felel az általa meghívott tagokért. Az ügyfél bizalmasan kezeli a hitelesítő adatait és kulcsait, és visszavon minden kompromittálódott kulcsot.

## 5. A Szolgáltatás leírása

A Szolgáltatás gyűjti, tárolja és megjeleníti a megfigyelési adatokat, amelyeket az ügyfél az ügynökein, összekötőin és alkalmazásain keresztül küld: metrikák, naplók, nyomkövetések, ellenőrzések, események, leltár. Kiértékeli a monitorokat, értesítéseket küld, az S33D mesterséges intelligencia modelljével magyarázatokat és utólagos elemzéseket ír, és az ügyfél jóváhagyása után lefuttatja az ügynökei konfigurációja által engedélyezett távoli műveleteket. Az egyes csomagok tartalmát az előfizetés napján hatályos [Árak](/hu/pricing/) oldal írja le.

Az Árak oldalon „előkészületben” vagy „hamarosan” jelzéssel megjelölt funkciók (SAML SSO, SMS-értesítések) csak a rendelkezésre bocsátásuk után járnak.

## 6. Árak

Az árak euróban, **ÁFA nélkül** értendők. Hozzáadódik a francia ÁFA az alkalmazandó kulccsal (20%). Az egy másik európai uniós tagállamban letelepedett vállalkozó ügyfélnek, akinek az adószámát érvényesítették, ÁFA nélkül számláznak, a fordított adózás mechanizmusa szerint.

- **Découverte**: ingyenes, fizetési mód nélkül. Korlátozott (a gazdagépek és eszközök száma, a naplók és nyomkövetések napi mennyisége, szintetikus tesztek, MI-magyarázatok, állapotoldalak, megőrzési idők), az Árak oldalon feltüntetettek szerint. Ami meghalad egy korlátot, azt elutasítja és jelzi a rendszer, soha nem számláz érte.
- **Pro**: 2 € ÁFA nélkül gazdagépenként és havonta, kötöttség és minimum nélkül; 1,50 € ÁFA nélkül gazdagépenként és havonta éves csomagnál (18 € ÁFA nélkül vállalt gazdagépenként és évente). A hálózati eszközöket és felhőerőforrásokat, a benne foglalt mennyiséget meghaladó napló- és nyomkövetés-mennyiséget, a bővített megőrzést, a benne foglalt teszteken felüli szintetikus futtatásokat és az SMS-eket az Árak oldalon feltüntetettek szerint számlázzák.
- **Entreprise**: a Pro ára, plusz havi 250 € ÁFA nélküli díj.
- **Kedvezmények**: nonprofit szervezetek, oktatási és kutatási intézmények: −50% a Pro gazdagépekre, igazolással, az S33D alkalmazza. Helyi hatóságok: Pro ár.

## 7. A használat kiszámítása

- Egy gazdagépet, eszközt vagy felhőerőforrást minden olyan órára számolnak, amely alatt adatot küld, a számlázási időszak során, nem a csúcs szerint.
- A napló- és nyomkövetés-mennyiség a Szolgáltatás által fogadott és tárolt mennyiség, tizedes gigabájtban. A benne foglalt mennyiségeket (gazdagépenként és havonta 10 GB napló és 5 GB nyomkövetés) a munkaterületen belül összevonják.
- Az időszak használata bármikor látható a **Beállítások › Csomag és számlázás** oldalon, a számla becslésével együtt. A Szolgáltatás nyilvántartásai az irányadók.

## 8. Megrendelés és fizetés

Az előfizetés a **Beállítások › Csomag és számlázás** oldalon történik. A fizetést a **Stripe** dolgozza fel, bankkártyával vagy a Stripe által a fizetési oldalon kínált eszközökkel; az S33D soha nem fér hozzá az ügyfél bankadataihoz. Az Entreprise csomag fizethető megrendeléssel vagy francia közigazgatási kifizetési megbízással (mandat administratif).

- **Havi**: az időszak a hónap 1-jétől az utolsó napjáig tart (UTC). Az időszak használatát a végén számlázzák, és a megadott fizetési módra terhelik.
- **Éves**: a vállalt számú gazdagépet előre kell fizetni tizenkét hónapra. A vállaláson felüli gazdagépeket havonta a havi áron számlázzák.
- A számlákat az S33D állítja ki, és a fizetési portálon (**Fizetés és számlák**) érhetők el.

Ha egy fizetés sikertelen, a Stripe újra bemutatja. Ha minden kísérlet sikertelen, a munkaterület a fizetésig visszatér a Découverte korlátaira; az esedékes összegek továbbra is fizetendők. Vállalkozó ügyfél minden késedelmes fizetése után a francia törvényes kamat háromszorosának megfelelő késedelmi kamat és 40 € átalányösszegű behajtási költség jár (a francia kereskedelmi törvénykönyv L.441-10. cikke).

## 9. Időtartam, csomagváltás és lemondás

- A havi csomag **kötöttség nélküli**, és havonta megújul.
- Az éves csomag a választott számú gazdagépet tizenkét hónapra vállalja.
- A Pro csomagról az Entreprise-ra váltás azonnal hatályos, a díjat az aktuális hónapra arányosítva számlázzák; az Entreprise-ról a Pro-ra visszatérés arányos jóváírást ad.
- Az ügyfél bármikor lemondhat a **Vissza a Découverte-re** funkcióval. Az előfizetés az aktuális időszak végén, vagy az éves vállalás végén szűnik meg. Az időszak használata továbbra is esedékes; az előre kifizetett időszakot nem térítik vissza, a 10. szakasz kivételével.
- A lemondás után a munkaterület a Découverte csomagon folytatódik, annak korlátaival és megőrzési idejeivel.

## 10. A fogyasztó elállási joga

A fogyasztó ügyfélnek a fizetős csomagra való előfizetéstől számított tizennégy napja van indokolás nélküli elállásra, a [contact@s33d.fr](mailto:contact@s33d.fr) címre írva (a francia fogyasztóvédelmi törvénykönyv L.221-18. és köv. cikke). Mivel a Szolgáltatás az ügyfél kérésére az előfizetéssel elindul, az ügyfél elálláskor azt az összeget fizeti, amely a döntése közléséig nyújtott Szolgáltatásnak felel meg (L.221-25. cikk). Az ezen összegen felül előre kifizetett összegeket tizennégy napon belül visszatérítik.

## 11. Az S33D kötelezettségei

Az S33D észszerű eszközöket alkalmaz a Szolgáltatás elérhetőségének, biztonságának és bizalmasságának biztosítására, amelyet a saját franciaországi infrastruktúráján üzemeltet. A Szolgáltatás karbantartás miatt megszakadhat, lehetőség szerint munkaidőn kívül. Ha az Entreprise csomagban másként nem állapodtak meg (francia nyelvű támogatás garantált válaszidőkkel, az ügyféllel egyeztetett feltételek szerint), az S33D eszközbeli kötelezettséget vállal.

A mesterséges intelligencia által javasolt magyarázatok, utólagos elemzések és műveletek döntéstámogató eszközök: hiányosak vagy pontatlanok lehetnek, és ellenőrizni kell őket. Semmilyen műveletet nem futtatnak le a felhasználó jóváhagyása és az érintett ügynök konfigurációjának engedélye nélkül.

## 12. Az ügyfél kötelezettségei

Az ügyfél:

- csak olyan rendszerekre telepít ügynököket, és csak olyan fiókokhoz csatlakoztat összekötőket, amelyeket jogosult megfigyelni;
- maga választja ki a küldött adatokat, és rendelkezik a feldolgozásukhoz szükséges jogokkal; a szűrő- és maszkoló eszközökkel kizárja azt, amit nem kíván a Szolgáltatásra bízni;
- nem használja a Szolgáltatást harmadik felek rendszereinek szondázására vagy megtámadására, sem jogellenes célra;
- észszerűen használja a korlátlanként meghirdetett funkciókat; a nyilvánvalóan rendellenes használat (például a megfigyeléstől független célokra automatizált) az ügyfél tájékoztatása után korlátozható;
- pontosan tartja a számlázási adatait.

Az S33D felfüggesztheti azt a munkaterületet, amelynek használata a Szolgáltatást vagy harmadik feleket veszélyezteti, a tulajdonos tájékoztatása után, sürgős eset kivételével.

## 13. Az ügyfél adatai

Az ügyfél marad az adatai tulajdonosa. Az S33D csak a Szolgáltatás nyújtására használja őket, nem adja el és nem használja őket más célra. A megfigyelési adatokban található személyes adatok tekintetében az S33D az ügyfél **adatfeldolgozójaként** jár el, a GDPR 28. cikke értelmében:

- ezeket az adatokat csak az ügyfél utasításai szerint dolgozza fel, amelyeket az ügyfél a konfigurációjával és a Szolgáltatás használatával fejez ki;
- a hozzáféréssel rendelkező személyeket titoktartás köti;
- alkalmazza a [dokumentációban](/hu/docs/security/) leírt biztonsági intézkedéseket;
- más adatfeldolgozót csak az [adatvédelmi tájékoztató](/hu/privacy/) feltételei szerint vesz igénybe, amely felsorolja őket;
- segíti az ügyfelet az érintettek kéréseinek megválaszolásában és a biztonsági kötelezettségei teljesítésében;
- az ügyfelet érintő minden személyesadat-incidensről indokolatlan késedelem nélkül értesíti, miután tudomást szerzett róla;
- a Szolgáltatás végén az adatokat a megőrzési idők lejártakor törlik; az ügyfél korábbi törlést kérhet;
- rendelkezésre bocsátja azokat az információkat, amelyek e kötelezettségek teljesítésének igazolásához szükségesek.

Az Entreprise csomag tartalmaz egy aláírt adatfeldolgozási megállapodást (DPA), amely részletezi ezeket a vállalásokat. Az S33D adatkezelőként végzett személyesadat-kezelését az [adatvédelmi tájékoztató](/hu/privacy/) írja le.

## 14. Felelősség

Az S33D nem felel közvetett károkért (bevételkiesés, ügyfélvesztés, máshol nem mentett adatok elvesztése), sem ki nem adott riasztás vagy az ügyfél által jóváhagyott művelet következményeiért. Vállalkozó ügyféllel szemben az S33D teljes felelőssége a Szolgáltatás keretében az ügyfél által a kiváltó eseményt megelőző tizenkét hónapban a Szolgáltatásért kifizetett összegekre korlátozódik. Ezek a korlátok nem alkalmazandók súlyos vagy szándékos kötelezettségszegés esetén, testi sérülésre, és fogyasztóval szemben a törvény által megengedetten túl.

## 15. Szellemi tulajdon

A HYPHA szoftvert az AGPL v3 (szerver és felület), illetve az Apache 2.0 (ügynök) licenc alapján terjesztik. A HYPHA és az S33D védjegyek, a webhely szövegei és vizuális elemei az S33D tulajdonában maradnak.

## 16. Panaszok és közvetítés

Minden panaszt először a [contact@s33d.fr](mailto:contact@s33d.fr) címre kell küldeni. A francia fogyasztóvédelmi törvénykönyv L.612-1. cikkének megfelelően a fogyasztó ügyfél ezután díjmentesen az S33D által kijelölt fogyasztói közvetítőhöz fordulhat, akinek adatai a [www.s33d.fr](https://www.s33d.fr/cgv) értékesítési feltételei között szerepelnek, az írásbeli panasza utáni egy éven belül.

## 17. A Feltételek és az árak módosítása

Az S33D módosíthatja a Feltételeket és az árakat. Minden kedvezőtlen módosítást e-mailben jelent be a munkaterület tulajdonosának, legalább harminc nappal a hatálybalépése előtt; az ügyfél ez előtt a dátum előtt díjmentesen lemondhat, a már felmerült használaton kívül. A folyamatban lévő éves vállalások a lejáratukig megtartják az áraikat.

## 18. Vis maior

Egyik fél sem felel a francia polgári törvénykönyv 1218. cikke értelmében vett vis maior esemény okozta teljesítési hibáért.

## 19. Irányadó jog és illetékesség

A Feltételekre a francia jog az irányadó. Békés megegyezés hiányában, és adott esetben a közvetítőhöz fordulás után, a vállalkozó ügyféllel való minden vita a **douai-i kereskedelmi bíróság** (Tribunal de commerce de Douai) kizárólagos illetékességébe tartozik. A fogyasztó ügyfél a lakóhelye szerinti bírósághoz vagy a törvényben előírt bírósághoz fordulhat.
