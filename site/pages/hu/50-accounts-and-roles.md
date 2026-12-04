---
id: accounts
path: /hu/docs/accounts-and-roles/
title: Fiókok, szerepek, kulcsok és auditnapló
nav: Fiókok és szerepek
section: Adminisztráció
order: 50
updated: 2026-11-19
description: Kezeld egy HYPHA-munkaterület tagjait, szerepeiket, a betöltési és alkalmazáskulcsokat, valamint az auditnaplót.
lead: Négy szerep, kétféle kulcs, és minden változás nyoma.
---
## Munkaterületek és bejelentkezés

- A hypha.s33d.fr címen S33D-fiókkal jelentkezel be (egyszeri bejelentkezés). Egy fiók több munkaterülethez is tartozhat; a képernyő tetején lévő választó vált közöttük.
- Saját üzemeltetésnél a fiókok helyiek (felhasználónév és jelszó), és hozzáadható OpenID Connect bejelentkezés.
- Egy munkamenet 7 napig tart.

## Szerepek

| Szerep | Mit tehet |
|---|---|
| Olvasó (`viewer`) | mindent láthat, magyarázatot kérhet |
| Tag (`member`) | ezen felül: monitorok, irányítópultok, leállások, incidensek, nézetek, szintetikus tesztek, SLO-k, jelentések, művelet javaslata |
| Rendszergazda (`admin`) | ezen felül: csatornák, kulcsok, tagok, naplók maszkolása, géppark, műveletek jóváhagyása, állapotoldalak, irányítópultok nyilvános megosztása |
| Tulajdonos (`owner`) | mindent; csak egy tulajdonos nevezhet ki másik tulajdonost |

## Meghívás

**Beállítások › Tagok**: egy e-mail-cím és egy szerep. A meghívás akkor lép érvénybe, amikor az illető ezzel a címmel bejelentkezik. Egy rendszergazda bármikor módosíthat egy szerepet vagy eltávolíthat egy tagot.

## Kulcsok

**Beállítások › API-kulcsok**:

| Kulcs | Mire való | Fejléc |
|---|---|---|
| Betöltési | adatok küldése: ügynökök, OpenTelemetry | `X-Hypha-Api-Key` (vagy `Authorization: Bearer` OTLP-hez) |
| Alkalmazás | a felület API-jának hívása szkriptből | `X-Hypha-App-Key` |

- A kulcs `hph_` előtaggal kezdődik, utána 40 karakter áll. Csak egyszer látható, létrehozáskor: a HYPHA csak az ujjlenyomatát őrzi.
- Az alkalmazáskulcs a létrehozója szerepével működik.
- A betöltési kulcs nem nyitja meg a felület API-ját.
- A kulcsot egy kattintással vonhatod vissza; az azt használó ügynököket azonnal elutasítja a rendszer. Cseréhez hozd létre az újat, telepítsd (`HYPHA_FORCE_CONF=1` újratelepítéskor), majd vond vissza a régit.

## Auditnapló

**Beállítások › Audit** (rendszergazda): a felületen vagy az API-n keresztül végzett minden írás bekerül: létrehozás, módosítás, törlés, nyugtázás, leállás, művelet jóváhagyása vagy elutasítása, teszt küldése, kulcscsere, bejelentkezés, kijelentkezés. Mindegyikhez: dátum, szerző, objektum, összefoglaló, az előtti és utáni állapot, IP-cím. Szűrők időszak, szerző, objektumtípus, művelet és szöveg szerint.

A bejegyzéseket 13 hónapig őrzi a rendszer.

## Használat

A **Beállítások › Használat** napról napra mutatja a fogadott naplósorokat és azok mennyiségét, a metrikapontokat, a span-eket, a RUM-eseményeket és az ellenőrzéseket, valamint a gazdagépek, eszközök és adatsorok számát, és a legtöbb adatot küldő szolgáltatásokat. Lásd még: [Csomagok és számlázás](/hu/docs/plans-and-billing/).

## Profil

**Beállítások › Profil**: a fiókod, a munkaterületed, annak üzemeltetése, valamint a nyelv (22 közül választható) és a téma (sötét vagy világos) beállításaid, a böngészőben tárolva.
