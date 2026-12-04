---
id: status-pages
path: /nb/docs/status-pages/
title: Offentlige statussider
nav: Statussider
section: Varsle og handle
order: 45
updated: 2026-11-19
description: Publiser en statusside med HYPHA - komponenter hentet fra overvåkere, syntetiske tester og SLO-er, tilgjengelighet over 90 dager, incidenter og nedetider.
lead: En offentlig side som holder seg oppdatert selv, uten noen gang å vise et maskinnavn eller en intern verdi.
---
{{video:6-tableaux-et-statut}}

## Opprett en side

**Innstillinger › Statussider** (rollen administrator):

1. en tittel, en beskrivelse og en kort adresse (`slug`);
2. komponenter, valgt blant overvåkere, syntetiske tester, SLO-er og verter, ordnet i grupper;
3. publisering.

Siden ligger på `https://hypha.s33d.fr/status/?p=<slug>`. Den følger besøkendes lyse eller mørke tema.

## Hva den viser

- Et samlet banner: i drift, redusert ytelse, delvis avbrudd, større avbrudd, vedlikehold.
- Hver komponent og søylen for de siste 90 dagene; å holde over en dag gir tilgjengeligheten den dagen.
- Pågående incidenter, deretter historikken over 90 dager, med de offentlige oppdateringene.
- Aktive nedetider og de neste 7 dagene. En nedetid som dekker en komponent på siden, beholder navnet sitt; en nedetid uten omfang (hele arbeidsområdet) vises som «Planlagt vedlikehold», bare med tidspunktene: navnet forblir internt.

## Hvordan tilstanden beregnes

| Kilde | Regel |
|---|---|
| Overvåker | OK: i drift · advarsel: redusert ytelse · alarm: delvis avbrudd, eller større avbrudd ved prioritet P1 |
| Aktiv nedetid | vedlikehold |
| Syntetisk test | siste resultat |
| SLO | mål ikke nådd: delvis avbrudd |

Daglig tilgjengelighet beregnes som for en SLO for overvåkere. Siden mellomlagres i 30 sekunder. Den eksponerer ingen vertsnavn, verdi eller spørring: bare komponentnavnene du valgte.

Antall sider avhenger av abonnementet: se [priser](/nb/pricing/).
