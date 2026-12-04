---
id: status-pages
path: /sv/docs/status-pages/
title: Offentliga statussidor
nav: Statussidor
section: Larma och agera
order: 45
updated: 2026-11-19
description: Publicera en statussida med HYPHA: komponenter hämtade från övervakare, syntetiska tester och SLO, tillgänglighet över 90 dagar, incidenter och driftstopp.
lead: En offentlig sida som håller sig själv uppdaterad, utan att någonsin visa ett maskinnamn eller ett internt värde.
---
{{video:6-tableaux-et-statut}}

## Skapa en sida

**Inställningar › Statussidor** (rollen administratör):

1. en rubrik, en beskrivning och en kort adress (`slug`);
2. komponenter, valda bland övervakare, syntetiska tester, SLO och värdar, ordnade i grupper;
3. publicering.

Sidan finns på `https://hypha.s33d.fr/status/?p=<slug>`. Den följer besökarens ljusa eller mörka tema.

## Vad den visar

- En övergripande banner: i drift, försämrad, delvis avbrott, allvarligt avbrott, underhåll.
- Varje komponent och dess stapel för de senaste 90 dagarna; när du håller pekaren över en dag får du dess tillgänglighet.
- Pågående incidenter, därefter historiken över 90 dagar, med deras offentliga uppdateringar.
- Aktiva driftstopp och de kommande 7 dagarnas. Ett driftstopp som täcker en komponent på sidan behåller sitt namn; ett driftstopp utan omfång (hela miljön) visas som ”Planerat underhåll”, bara med sina tider: dess namn förblir internt.

## Hur tillståndet beräknas

| Källa | Regel |
|---|---|
| Övervakare | OK: i drift · varning: försämrad · larm: delvis avbrott, eller allvarligt avbrott vid prioritet P1 |
| Aktivt driftstopp | underhåll |
| Syntetiskt test | dess senaste resultat |
| SLO | mål missat: delvis avbrott |

Den dagliga tillgängligheten beräknas som för ett övervakar-SLO. Sidan cachas i 30 sekunder. Den visar inget värdnamn, värde eller fråga: bara de komponentnamn du har valt.

Antalet sidor beror på planen: se [priser](/sv/pricing/).
