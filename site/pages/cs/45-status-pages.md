---
id: status-pages
path: /cs/docs/status-pages/
title: Veřejné stavové stránky
nav: Stavové stránky
section: Výstrahy a akce
order: 45
updated: 2026-11-19
description: "Publikujte stavovou stránku pomocí HYPHA: komponenty odvozené z monitorů, syntetických testů a SLO, 90denní dostupnost, incidenty a výpadky."
lead: Veřejná stránka, která se udržuje sama aktuální a nikdy neukáže název stroje ani interní hodnotu.
---
{{video:6-tableaux-et-statut}}

## Vytvoření stránky

**Nastavení › Stavové stránky** (role Správce):

1. název, popis a krátká adresa (`slug`);
2. komponenty vybrané z monitorů, syntetických testů, SLO a hostitelů, uspořádané do skupin;
3. publikace.

Stránka žije na `https://hypha.s33d.fr/status/?p=<slug>`. Řídí se světlým či tmavým motivem návštěvníka.

## Co zobrazuje

- Celkový banner: v provozu, zhoršený, částečný výpadek, zásadní výpadek, údržba.
- Každá komponenta a její pruh za posledních 90 dní; najetí na den ukáže jeho dostupnost.
- Probíhající incidenty, poté 90denní historie s jejich veřejnými aktualizacemi.
- Aktivní výpadky a výpadky následujících 7 dní. Výpadek, který pokrývá komponentu stránky, si ponechává svůj název; výpadek bez rozsahu (celý prostor) se zobrazí jako „Plánovaná údržba“, jen s časy: jeho název zůstává interní.

## Jak se počítá stav

| Zdroj | Pravidlo |
|---|---|
| Monitor | OK: v provozu · upozornění: zhoršený · výstraha: částečný výpadek, nebo zásadní výpadek při prioritě P1 |
| Aktivní výpadek | údržba |
| Syntetický test | jeho poslední výsledek |
| SLO | cíl nesplněn: částečný výpadek |

Denní dostupnost se počítá jako u SLO monitoru. Stránka je v mezipaměti 30 sekund. Neodhaluje žádný název hostitele, hodnotu ani dotaz: pouze názvy komponent, které jste zvolili.

Počet stránek závisí na tarifu: viz [ceník](/cs/pricing/).
