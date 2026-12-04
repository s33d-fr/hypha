---
id: slos
path: /cs/docs/slos/
title: Cíle úrovně služeb (SLO)
nav: SLO
section: Výstrahy a akce
order: 44
updated: 2026-11-19
description: Definujte v HYPHA SLO z monitoru nebo ze dvou dotazů na metriky a sledujte rozpočet chyb a rychlost spotřeby.
lead: Číselný cíl, rozpočet chyb a výstraha, když se rozpouští příliš rychle.
---
## Dva způsoby měření

- **Z monitoru**: podíl času, po který byl OK. Upozornění nebo chybějící data se počítají jako OK, výstraha jako špatný stav. Čas před vytvořením monitoru se nepočítá.
- **Ze dvou dotazů**: poměr „dobrých“ k „celku“, například požadavků bez chyby ke všem požadavkům. Bez požadavku v okně je SLI 100 %.

Nastavení: cíl (například 99,9 %), volitelná prahová hodnota upozornění, okno 7, 30 nebo 90 dní.

## Co HYPHA počítá

- **SLI**: hodnota naměřená v okně.
- **Zbývající rozpočet chyb**: (SLI − cíl) ÷ (100 − cíl), v procentech.
- **Rychlost spotřeby** za 1 hodinu a 6 hodin: 1 znamená, že rozpočet se vyčerpá přesně na konci okna.
- **Stav**: dobrý, upozornění, cíl nesplněn.

Stránka SLO vykresluje kumulativní SLI s přímkou cíle. Widget řídicího panelu `slo` a sestava „SLO“ tyto hodnoty znovu používají.

## Výstrahy

Monitor `slo` vyvolá výstrahu, když zbývající rozpočet klesne pod prahovou hodnotu nebo když rychlost spotřeby překročí prahovou hodnotu za 1 h nebo 6 h. SLO může být také komponentou [stavové stránky](/cs/docs/status-pages/): nesplněný cíl se tam zobrazí jako „částečný výpadek“.
