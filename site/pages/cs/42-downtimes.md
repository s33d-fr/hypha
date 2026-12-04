---
id: downtimes
path: /cs/docs/downtimes/
title: Plánované výpadky
nav: Výpadky
section: Výstrahy a akce
order: 42
updated: 2026-11-19
description: Uvádějte v HYPHA monitory, hostitele nebo štítky do výpadku, jednorázově nebo podle plánu, bez ztráty historie.
lead: Během výpadku HYPHA dál vyhodnocuje a zaznamenává, ale nikoho neoznamuje.
---
## Co výpadek dělá

- Pokryté monitory se vyhodnocují a jejich stavy se zaznamenávají; neodchází žádné oznámení.
- Dotčené skupiny nesou v pohledu Problémy značku „výpadek“.
- Na konci skupina, která stále není OK, oznámí jednou jako obvykle.
- Událost označuje začátek a konec.
- Na stavové stránce to komponenta ve výpadku ukazuje.

## Rozsah

- **Monitory**: seznam, nebo všechny.
- **Štítky**: skupina nebo hostitel musí nést všechny zadané štítky (`env:preprod`, `role:db`).
- **Skupiny**: konkrétní skupiny (`host:web-02`).

## Doba trvání a opakování

- Jednorázově: ihned na dobu (1 h, 4 h, 1 den nebo vlastní) nebo mezi dvěma daty.
- Každý den, každý týden (zvolené dny) nebo každý měsíc (den v měsíci), v daný čas, na dobu, ve zvoleném časovém pásmu, do volitelného data konce.

## Kde to nastavit

- Stránka **Výpadky**: seznam (aktivní první), vytvoření s náhledem dotčených monitorů.
- Stránka hostitele: **Uvést do výpadku** (1 h, 4 h, 1 den, vlastní).
- Stránka monitoru a řádek pohledu Problémy.
- Přes API: `POST /api/v1/downtimes` s `{"duration_s": 3600, …}` začíná okamžitě (viz [API](/cs/docs/api/)).
