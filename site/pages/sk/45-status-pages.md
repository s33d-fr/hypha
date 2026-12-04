---
id: status-pages
path: /sk/docs/status-pages/
title: Verejné stavové stránky
nav: Stavové stránky
section: Výstrahy a akcie
order: 45
updated: 2026-11-19
description: "Publikujte stavovú stránku pomocou HYPHA: komponenty odvodené z monitorov, syntetických testov a SLO, 90-dňová dostupnosť, incidenty a výpadky."
lead: Verejná stránka, ktorá sa udržuje sama aktuálna a nikdy neukáže názov stroja ani internú hodnotu.
---
{{video:6-tableaux-et-statut}}

## Vytvorenie stránky

**Nastavenia › Stavové stránky** (rola Správca):

1. názov, popis a krátka adresa (`slug`);
2. komponenty vybrané z monitorov, syntetických testov, SLO a hostiteľov, usporiadané do skupín;
3. publikácia.

Stránka žije na `https://hypha.s33d.fr/status/?p=<slug>`. Riadi sa svetlou či tmavou témou návštevníka.

## Čo zobrazuje

- Celkový banner: v prevádzke, zhoršený, čiastočný výpadok, zásadný výpadok, údržba.
- Každý komponent a jeho pruh za posledných 90 dní; prejdenie myšou na deň ukáže jeho dostupnosť.
- Prebiehajúce incidenty, potom 90-dňová história s ich verejnými aktualizáciami.
- Aktívne výpadky a výpadky nasledujúcich 7 dní. Výpadok, ktorý pokrýva komponent stránky, si ponecháva svoj názov; výpadok bez rozsahu (celý priestor) sa zobrazí ako „Plánovaná údržba“, len s časmi: jeho názov zostáva interný.

## Ako sa počíta stav

| Zdroj | Pravidlo |
|---|---|
| Monitor | OK: v prevádzke · upozornenie: zhoršený · výstraha: čiastočný výpadok, alebo zásadný výpadok pri priorite P1 |
| Aktívny výpadok | údržba |
| Syntetický test | jeho posledný výsledok |
| SLO | cieľ nesplnený: čiastočný výpadok |

Denná dostupnosť sa počíta ako pri SLO monitore. Stránka je vo vyrovnávacej pamäti 30 sekúnd. Neodhaľuje žiadny názov hostiteľa, hodnotu ani dopyt: iba názvy komponentov, ktoré ste zvolili.

Počet stránok závisí od plánu: pozrite [cenník](/sk/pricing/).
