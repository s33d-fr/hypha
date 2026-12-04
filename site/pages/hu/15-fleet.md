---
id: fleet
path: /hu/docs/fleet/
title: Ügynök-géppark és aláírt frissítések
nav: Géppark és frissítések
section: Az ügynök telepítése
order: 15
updated: 2026-11-19
description: Kövesd minden ügynök verzióját és állapotát, és frissíts egy egész gépparkot a felületről, aláírt és ellenőrzött binárisokkal.
lead: Válassz célverziót a felületen, és minden ügynök maga frissíti magát, miután ellenőrizte a bináris aláírását.
---
## Az Ügynökök oldal

A **Beállítások › Ügynökök** oldal minden ügynököt felsorol: gazdagép, verzió (színezve, ha le van maradva), rendszer, utolsó kapcsolatfelvétel, az egyes gyűjtők és integrációk állapota, képességek (műveletek, privát szintetikus tesztek, automatikus frissítés, SNMP-eszközök) és az utolsó hiba.

## A vezérlőcsatorna

Az ügynök 30 másodpercenként lekérdezi a szervert (`control.interval`). Beolvassa a célverzióját, a jóváhagyott műveleteket és a hozzá rendelt szintetikus teszteket. A szerver soha nem csatlakozik az ügynökhöz: a gépeiden nem nyílik meg port.

## Egy géppark frissítése

1. Állítsd be az `auto_update: true` értéket az érintett ügynökök konfigurációjában.
2. A **Beállítások › Ügynökök** oldalon jelölj ki egy ügynököt, többet, vagy egy rendszer teljes gépparkját, majd válaszd ki a célverziót.
3. Kövesd élőben az állapotot: letöltés, ellenőrzés, telepítés, majd az új verzió a következő kapcsolatfelvételkor.

Minden frissítéskor az ügynök:

1. letölti a `SHA256SUMS` fájlt és annak `SHA256SUMS.sig` aláírását a `<url>/install/` címről;
2. ellenőrzi az **ed25519** aláírást az ügynökbe épített nyilvános kulccsal;
3. letölti a platformjához való binárist, és ellenőrzi az SHA-256 összegét;
4. lefuttatja az új binárist, hogy ellenőrizze a verzióját és az aktuális konfigurációt;
5. telepíti, majd újraindul: Linuxon a systemden keresztül, Windowson különálló folyamaton keresztül.

A hiányzó vagy hibás aláírás mindent leállít: az ügynök megtartja a binárisát, és jelzi a hibát. Az aláírt `SHA256SUMS` fájlnak fel kell sorolnia a `version.txt` fájlt: az ilyen sor nélküli kiadást elutasítja a rendszer. A sikertelen kísérletet egy óra múlva megismétli, legfeljebb háromszor.

Az automatikus frissítések soha nem lépnek vissza régebbi verzióra: a futó verziónál alacsonyabb célverziót elutasítja a rendszer („downgrade refused” a Frissítés oszlopban). A visszalépéshez javasold és hagyd jóvá az **Ügynök frissítése** műveletet az adott verzióra.

A célverzió beállításához a felületen megnyitott munkamenet kell: az alkalmazáskulcsot elutasítja a rendszer (403).

Linuxon az `/usr` csak olvasható marad az ügynök számára: az ellenőrzött binárist a `/var/lib/hypha` alatt készíti elő, az egység következő indításakor pedig újra ellenőrzi az aláírást, és telepíti.

Konténerben az ügynök soha nem frissíti magát: módosítsd a képfájl verzióját.

## Víruskereső és automatikus frissítések

Egy új verzió telepítése előtt az ügynök egyszer lefuttatja a letöltött binárist (`version`, majd `check-config`). Egyes víruskeresők feltartják egy ismeretlen futtatható fájl első indítását (a Norton 360 nagyjából egy percre), megtagadják („Hozzáférés megtagadva”), vagy karanténba teszik a fájlt.

Az ügynök legfeljebb 3 percet vár. Ennél tovább, vagy ha az indítást megtagadják, megtartja a binárisát, és a **blokkolta a víruskereső** állapotot jelzi (kódja `blocked_by_security_software`), a teljes üzenettel. Az Ügynökök oldal ezt legfelül mutatja, az érintett ügynökök listájával.

Megoldás, az alábbiak egyike:

1. engedélyezd a `C:\ProgramData\Hypha\update\` mappát a víruskeresőben (Linuxon a `/var/lib/hypha/update/` mappát: `noexec` csatolás, SELinux vagy fapolicyd);
2. vagy futtasd az új binárist egyszer rendszergazdaként, hogy a víruskereső megismerje.

Ezután indítsd újra a **HyphaAgent** szolgáltatást: a következő kapcsolatfelvételkor új kísérlet indul, az egy óra kivárása nélkül. Egyébként az ügynök egy óra múlva újra próbálkozik, legfeljebb háromszor.

## Minden ügynök saját azonossága

Az első kapcsolatfelvételkor minden ügynök kap a szervertől egy kizárólag hozzá tartozó titkot. Az állapotmappájában őrzi (`/var/lib/hypha/agent_secret`, csak a root olvashatja; Windowson `C:\ProgramData\Hypha\agent_secret`, csak a SYSTEM és a Rendszergazdák), és minden kéréssel bemutatja. A szerver csak az ujjlenyomatát tárolja. Miután az ügynök bemutatta, a szerver elutasít minden, az azonosítóját viselő kérést, amely nem hozza a titkot: egy másik gép, amelynek birtokában van a betöltési kulcs, többé nem adhatja ki magát helyette, és nem veheti át a műveleteit. Az ügynök a titka bemutatása nélkül már nem vált szervezetet.

Az újratelepített, állapotmappáját elvesztett ügynököt elutasítja a rendszer („agent identity refused” az utolsó hibájában). Jelöld ki az Ügynökök oldalon, majd **Azonosító visszaállítása** (rendszergazda, nyitott munkamenet): a következő kapcsolatfelvételkor új titkot kap.

A 0.15-ös és régebbi ügynököknek nincs saját titkuk, és a régi módon működnek tovább.

## Saját üzemeltetés

A saját üzemeltetési csomag az aláírt binárisokat és az aláírásukat a szervereden, az `/install/` alatt szolgálja ki: az ügynökeid a saját telephelyedről frissülnek, az S33D elérése nélkül.
