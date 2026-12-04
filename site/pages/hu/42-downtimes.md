---
id: downtimes
path: /hu/docs/downtimes/
title: Ütemezett leállások
nav: Leállások
section: Riasztás és beavatkozás
order: 42
updated: 2026-11-19
description: Helyezz monitorokat, gazdagépeket vagy címkéket leállásba a HYPHA-ban, egyszer vagy ütemezve, az előzmények elvesztése nélkül.
lead: Leállás alatt a HYPHA tovább értékel és rögzít, de senkit nem értesít.
---
## Mit csinál egy leállás

- Az érintett monitorokat kiértékeli és az állapotukat rögzíti; értesítés nem megy ki.
- Az érintett csoportok a Problémák nézetben a „leállás” jelölést viselik.
- A végén az a csoport, amely még nem OK, a szokásos módon, egyszer értesít.
- Egy esemény jelzi az elejét és a végét.
- Egy állapotoldalon a leállásban lévő összetevő ezt mutatja.

## Hatókör

- **Monitorok**: egy lista, vagy mindegyik.
- **Címkék**: a csoportnak vagy a gazdagépnek az összes megadott címkét viselnie kell (`env:preprod`, `role:db`).
- **Csoportok**: meghatározott csoportok (`host:web-02`).

## Időtartam és ismétlődés

- Egyszeri: most, egy időtartamra (1 óra, 4 óra, 1 nap vagy egyéni), vagy két dátum között.
- Naponta, hetente (a választott napokon) vagy havonta (a hónap egy napján), adott időpontban, egy időtartamra, a választott időzónában, egy opcionális befejező dátumig.

## Hol állítható be

- **Leállások** oldal: lista (az aktívak elöl), létrehozás az érintett monitorok előnézetével.
- Egy gazdagép oldala: **Leállásba helyezés** (1 óra, 4 óra, 1 nap, egyéni).
- Egy monitor oldala, és a Problémák nézet egy sora.
- Az API-n keresztül: a `POST /api/v1/downtimes` hívás a `{"duration_s": 3600, …}` törzzsel azonnal elindul (lásd: [API](/hu/docs/api/)).
