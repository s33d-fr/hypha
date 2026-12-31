---
id: mobile
path: /hu/docs/mobile-app/
title: "A HYPHA a telefonodon: telepíthető alkalmazás és push-értesítések"
nav: Mobilalkalmazás
section: Riasztás és beavatkozás
order: 47
updated: 2026-12-30
description: Telepítsd a HYPHA-t alkalmazásként Androidra, iPhone-ra (iOS 16.4 vagy újabb) vagy számítógépre, kapcsold be a push-értesítéseket, fogadj riasztást, olvasd el az okát, és nyugtázd az értesítésből.
lead: Ügyeleti alkalmazás, az áruházakból vagy közvetlenül a böngészőből. A HYPHA a böngészőből települ, megszólal a telefonodon, megnyitja a problémát az ok magyarázatával, és egyetlen érintéssel nyugtázható.
---
## Az App Store-ból vagy a Google Playről

A HYPHA alkalmazás elérhető az [App Store](https://apps.apple.com/app/id6844237104) (iPhone) és a [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android) kínálatában. Megmutatja a problémákat, azok okát és a gazdagépeket, nyugtázza a riasztást, és csak a te telefonodnak titkosított értesítéseket fogad. Az 1.1-es verziótól a **Felfedezés** lap megnyitja a HYPHA többi oldalát: metrikák, naplók, monitorok, incidensek, irányítópultok és beállítások.

Az első indításkor hagyd meg a hypha.s33d.fr címet, vagy a **Egyéb szerver** gombbal add meg a saját szervered címét, majd jelentkezz be. Az oldal további része a böngészőből való telepítést írja le.

## A HYPHA telepítése

A HYPHA felülete alkalmazásként települ: ikon a kezdőképernyőn, saját ablak, amely közvetlenül a **Problémák** nézetre nyílik, gyorsparancsok a Problémákhoz és az Incidensekhez (hosszú nyomás az ikonon, Androidon és számítógépeken).

### Android

1. Nyisd meg a https://hypha.s33d.fr címet Chrome-ban (vagy Edge-ben, Samsung Internetben), és jelentkezz be.
2. Menü **⋮** › **Alkalmazás telepítése** (a verziótól függően: **Hozzáadás a kezdőképernyőhöz**). A **Beállítások › Profil** alatti **HYPHA telepítése** gomb ugyanezt teszi, ha a böngésző felajánlja.
3. Nyisd meg a HYPHA-t az ikonjáról.

### iPhone és iPad (iOS 16.4 vagy újabb)

iPhone-on és iPaden az értesítések csak a kezdőképernyőhöz adott alkalmazásban működnek, a Safari egyik lapján nem.

1. Nyisd meg a https://hypha.s33d.fr címet a **Safari** böngészőben.
2. **Megosztás** gomb › **Főképernyőhöz adás** › **Hozzáadás**.
3. Nyisd meg a HYPHA-t az új ikonról, jelentkezz be, majd kapcsold be az értesítéseket (lent).

### Számítógép

Chrome-ban vagy Edge-ben a telepítés ikonja a címsor végén jelenik meg (vagy menü › **HYPHA telepítése**). A Firefox és az asztali Safari telepítés nélkül, egy lapon is fogad push-értesítéseket.

## Értesítések bekapcsolása egy eszközön

A **Beállítások › Profil** alatt, a **Push-értesítések ezen az eszközön** blokkban:

1. **Értesítések bekapcsolása ezen az eszközön**: a böngésző engedélyt kér; fogadd el.
2. **Teszt küldése**: néhány másodpercen belül megérkezik egy „HYPHA · tesztértesítés”.

Az **Eszközeim** felsorolja a fiókodra feliratkozott eszközöket (utolsó sikeres küldés, utolsó hiba); az **Eltávolítás** leiratkoztat egyet. Személyenként legfeljebb tíz eszköz. Egy eszköz egy személyhez tartozik, nem egy munkaterülethez: minden olyan munkaterület csatornáit megkapja, amely megnevezi az illetőt. A HYPHA-ból való **kijelentkezés** leiratkoztatja az eszközt, hogy a megosztott eszköz többé ne kapja a riasztásaidat.

Ha az értesítéseket egyszer elutasítottad, a böngésző nem kérdez újra: engedélyezd őket az oldal beállításaiban (lakat a címsorban, vagy a telefon Beállítások › Értesítések menüje), majd térj vissza a profilodhoz.

## A „Push-értesítések” csatorna

Egy rendszergazda hozza létre a csatornát a **Beállítások › Értesítési csatornák** › **Új csatorna** alatt, **Push-értesítések** típussal:

- **A munkaterület összes tagja**, vagy **Kiválasztott tagok**;
- minden címzett azokon az eszközökön kapja meg, amelyeken bekapcsolta; a munkaterületről eltávolított tag többé semmit sem kap;
- a csatornát monitorokhoz (vagy eszkalációkhoz) csatolod, mint bármely másikat; a **Teszt küldése** megmondja, hány eszközre ment a teszt.

## Az értesítés

- **Cím**: állapot, prioritás és monitor, például „Riasztás · P1 · A lemez majdnem megtelt”; az emlékeztető, az eszkaláció vagy az ingadozó monitor ezt elsőként jelzi.
- **Szöveg**: a gazdagép és a monitor üzenete (legfeljebb 400 karakter).
- **Az értesítésre koppintva** a HYPHA a **Problémák** nézetre nyílik, a probléma munkaterületén, az S33D MI-jének **az ok magyarázatával** (ha be van kapcsolva a munkaterületen).
- A **Nyugtázás** (Android és számítógépek) az alkalmazás megnyitása nélkül nyugtázza a problémát, a böngésződ munkamenetével: az értesítésbe nem kerül token. Legalább **tag** szerep kell a munkaterületen. Ha a munkameneted lejárt, az értesítés ezt mondja: nyisd meg a HYPHA-t, jelentkezz be újra, majd nyugtázz. Az iPhone és az iPad nem mutat gombokat ezeken az értesítéseken: koppints rá, majd nyugtázz a **Problémák** nézetben.
- Az OK-hoz való visszatérés felváltja a riasztási értesítést; egy emlékeztető újra megszólaltatja az eszközt.

## Adatvédelem és korlátok

- Az üzenetet az eszköznek titkosítja a rendszer (RFC 8291), mielőtt elhagyná a szervert: a böngésző push-szolgáltatása (Google a Chrome-hoz és az Androidhoz, Apple, Mozilla, Microsoft) továbbítja, de nem tudja elolvasni.
- A push-szolgáltatás 24 óráig őriz egy üzenetet, amíg az eszköz offline. Ha ezalatt egy riasztás és a helyreállása is megtörténik, csak a legutóbbi állapot érkezik meg.
- Androidon a megbízható ügyelethez az kell, hogy az akkumulátor-takarékosság ne tartsa vissza a böngészőt (Beállítások › Alkalmazások › Chrome › Akkumulátor › Korlátlan).
- Hálózat nélkül az alkalmazás egy „A HYPHA offline” oldalt mutat; nem tárol adatot az eszközön, csak a felület fájljait, amelyek a HYPHA minden frissítésekor megújulnak.

## Saját üzemeltetés

A push-értesítésekhez a szerveredre jellemző VAPID-kulcs kell:

```bash
docker compose exec api python -m hypha vapid-key
```

Add a kiírt sort (`HYPHA_VAPID_PRIVATE_KEY=…`) a `.env` fájlhoz, majd futtasd: `docker compose up -d`. A kulcs módosítása arra kényszerít minden felhasználót, hogy újra bekapcsolja az értesítéseket az eszközein. A `HYPHA_VAPID_SUBJECT` (opcionális) megadja az üzemeltető elérhetőségét a push-szolgáltatásoknak (`mailto:` vagy `https:`); alapértelmezés szerint a HYPHA nyilvános címe.

A felületet HTTPS-en kell kiszolgálni, olyan tanúsítvánnyal, amelyben az eszközök megbíznak (az önaláírt tanúsítvány megakadályozza a service workert), és a szervernek HTTPS-en el kell érnie a böngészők push-szolgáltatásait (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
