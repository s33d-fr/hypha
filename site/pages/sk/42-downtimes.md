---
id: downtimes
path: /sk/docs/downtimes/
title: Plánované výpadky
nav: Výpadky
section: Výstrahy a akcie
order: 42
updated: 2026-11-19
description: Uvádzajte v HYPHA monitory, hostiteľov alebo štítky do výpadku, jednorazovo alebo podľa plánu, bez straty histórie.
lead: Počas výpadku HYPHA naďalej vyhodnocuje a zaznamenáva, ale nikoho neoznamuje.
---
## Čo výpadok robí

- Pokryté monitory sa vyhodnocujú a ich stavy sa zaznamenávajú; neodchádza žiadne oznámenie.
- Dotknuté skupiny nesú v pohľade Problémy značku „výpadok“.
- Na konci skupina, ktorá stále nie je OK, oznámi raz ako zvyčajne.
- Udalosť označuje začiatok a koniec.
- Na stavovej stránke to komponent vo výpadku ukazuje.

## Rozsah

- **Monitory**: zoznam, alebo všetky.
- **Štítky**: skupina alebo hostiteľ musí niesť všetky zadané štítky (`env:preprod`, `role:db`).
- **Skupiny**: konkrétne skupiny (`host:web-02`).

## Doba trvania a opakovanie

- Jednorazovo: ihneď na dobu (1 h, 4 h, 1 deň alebo vlastná) alebo medzi dvoma dátumami.
- Každý deň, každý týždeň (zvolené dni) alebo každý mesiac (deň v mesiaci), v daný čas, na dobu, vo zvolenom časovom pásme, do voliteľného dátumu konca.

## Kde to nastaviť

- Stránka **Výpadky**: zoznam (aktívne prvé), vytvorenie s náhľadom dotknutých monitorov.
- Stránka hostiteľa: **Uviesť do výpadku** (1 h, 4 h, 1 deň, vlastná).
- Stránka monitora a riadok pohľadu Problémy.
- Cez API: `POST /api/v1/downtimes` s `{"duration_s": 3600, …}` začína okamžite (pozrite [API](/sk/docs/api/)).
