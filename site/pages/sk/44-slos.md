---
id: slos
path: /sk/docs/slos/
title: Ciele úrovne služieb (SLO)
nav: SLO
section: Výstrahy a akcie
order: 44
updated: 2026-11-19
description: Definujte v HYPHA SLO z monitora alebo z dvoch dopytov na metriky a sledujte rozpočet chýb a rýchlosť spotreby.
lead: Číselný cieľ, rozpočet chýb a výstraha, keď sa rozpúšťa príliš rýchlo.
---
## Dva spôsoby merania

- **Z monitora**: podiel času, počas ktorého bol OK. Upozornenie alebo chýbajúce údaje sa počítajú ako OK, výstraha ako zlý stav. Čas pred vytvorením monitora sa nepočíta.
- **Z dvoch dopytov**: pomer „dobrých“ k „celku“, napríklad požiadaviek bez chyby ku všetkým požiadavkám. Bez požiadavky v okne je SLI 100 %.

Nastavenia: cieľ (napríklad 99,9 %), voliteľná prahová hodnota upozornenia, okno 7, 30 alebo 90 dní.

## Čo HYPHA počíta

- **SLI**: hodnota nameraná v okne.
- **Zostávajúci rozpočet chýb**: (SLI − cieľ) ÷ (100 − cieľ), v percentách.
- **Rýchlosť spotreby** za 1 hodinu a 6 hodín: 1 znamená, že rozpočet sa vyčerpá presne na konci okna.
- **Stav**: dobrý, upozornenie, cieľ nesplnený.

Stránka SLO vykresľuje kumulatívne SLI s priamkou cieľa. Widget prístrojového panela `slo` a zostava „SLO“ tieto hodnoty znova používajú.

## Výstrahy

Monitor `slo` vyvolá výstrahu, keď zostávajúci rozpočet klesne pod prahovú hodnotu alebo keď rýchlosť spotreby prekročí prahovú hodnotu za 1 h alebo 6 h. SLO môže byť aj komponentom [stavovej stránky](/sk/docs/status-pages/): nesplnený cieľ sa tam zobrazí ako „čiastočný výpadok“.
