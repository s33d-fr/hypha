---
id: status-pages
path: /hu/docs/status-pages/
title: Nyilvános állapotoldalak
nav: Állapotoldalak
section: Riasztás és beavatkozás
order: 45
updated: 2026-11-19
description: "Tegyél közzé állapotoldalt a HYPHA-val: monitorokból, szintetikus tesztekből és SLO-kból épített összetevők, 90 napos elérhetőség, incidensek és leállások."
lead: Egy nyilvános oldal, amely magától naprakész marad, anélkül hogy valaha gépnevet vagy belső értéket mutatna.
---
{{video:6-tableaux-et-statut}}

## Oldal létrehozása

**Beállítások › Állapotoldalak** (rendszergazda szerep):

1. egy cím, egy leírás és egy rövid cím (`slug`);
2. összetevők, amelyeket monitorok, szintetikus tesztek, SLO-k és gazdagépek közül választasz, csoportokba rendezve;
3. közzététel.

Az oldal a `https://hypha.s33d.fr/status/?p=<slug>` címen érhető el. Követi a látogató világos vagy sötét témáját.

## Mit mutat

- Egy összesítő sáv: működik, lassult, részleges kiesés, teljes kiesés, karbantartás.
- Minden összetevő és a sávja az utolsó 90 napra; egy napra rámutatva megjelenik az elérhetősége.
- A folyamatban lévő incidensek, majd a 90 napos előzmények, a nyilvános frissítéseikkel.
- Az aktív leállások és a következő 7 nap leállásai. Az oldal egy összetevőjét érintő leállás megtartja a nevét; a hatókör nélküli leállás (az egész munkaterület) „Ütemezett karbantartásként” jelenik meg, csak az időpontjaival: a neve belső marad.

## Hogyan számítódik az állapot

| Forrás | Szabály |
|---|---|
| Monitor | OK: működik · figyelmeztetés: lassult · riasztás: részleges kiesés, vagy teljes kiesés P1 prioritásnál |
| Aktív leállás | karbantartás |
| Szintetikus teszt | az utolsó eredménye |
| SLO | nem teljesített cél: részleges kiesés |

A napi elérhetőséget úgy számítja ki, mint egy monitor SLO-jánál. Az oldal 30 másodpercig gyorsítótárban van. Nem tesz közzé gazdagépnevet, értéket vagy lekérdezést: csak az általad választott összetevőneveket.

Az oldalak száma a csomagtól függ: lásd: [árak](/hu/pricing/).
