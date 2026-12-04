---
id: incidents
path: /nb/docs/incidents/
title: Incidenter og etteranalyser
nav: Incidenter
section: Varsle og handle
order: 43
updated: 2026-11-19
description: Erklær og følg en incident i HYPHA, hold tidslinjen, informer publikum, og la deretter S33Ds KI skrive utkast til etteranalysen.
lead: Erklær, følg, løs, lær. Tidslinjen fyller seg selv, og KI-en skriver første utkast til etteranalysen.
---
## Erklær en incident

- Fra problemvisningen: **Åpne en incident** på en alarm. Tittel, alvorlighetsgrad (hentet fra prioriteten) og lenken til overvåkeren fylles ut, og tidslinjen begynner med historikken til gruppen.
- Fra siden **Incidenter**: tittel, alvorlighetsgrad fra 1 til 5, leder, konsekvens for kundene.

Hver incident får et nummer innenfor arbeidsområdet.

## Følg

- **Status** og **alvorlighetsgrad** kan endres; hver endring går inn i tidslinjen.
- **Tidslinje**: notater fra teamet, offentlige oppdateringer og, så lenge incidenten er åpen, hver tilstandsendring hos de koblede overvåkerne.
- **Lenker** til overvåkere, verter, tjenester.
- **Diagrammer** for de koblede overvåkerne over incidentens varighet.
- **Varsler**: opprettelse og statusendringer går til arbeidsområdets incidentkanaler.

## Informer publikum

Koble incidenten til én eller flere [statussider](/nb/docs/status-pages/): tittel, status og offentlige oppdateringer vises der, uten interne data.

## Etteranalysen

Fanen **Etteranalyse**, knappen **Utkast med KI**. HYPHA samler tidslinjen, de koblede alarmene og feilloggene fra de berørte vertene under incidenten, og deretter skriver S33Ds modell i Markdown:

- oppsummering, konsekvens, tidslinje;
- rotårsak;
- hva som fungerte, hva som ikke gjorde det;
- tiltak, som en tabell: tiltak, ansvarlig, frist.

Teksten kan fortsatt redigeres. Utkastet registreres i tidslinjen. Antall KI-utkast avhenger av abonnementet: se [priser](/nb/pricing/).
