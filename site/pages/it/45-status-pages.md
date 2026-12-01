---
id: status-pages
path: /it/docs/status-pages/
title: Pagine di stato pubbliche
nav: Pagine di stato
section: Avvisare e agire
order: 45
updated: 2026-11-19
description: Pubblica una pagina di stato con HYPHA: componenti ricavati da monitor, test sintetici e SLO, disponibilità a 90 giorni, incidenti e manutenzioni.
lead: Una pagina pubblica che si mantiene aggiornata da sola, senza mai mostrare il nome di una macchina o un valore interno.
---
{{video:6-tableaux-et-statut}}

## Creare una pagina

**Impostazioni › Pagine di stato** (ruolo amministratore):

1. un titolo, una descrizione e un indirizzo breve (`slug`);
2. componenti, scelti tra monitor, test sintetici, SLO e host, organizzati in gruppi;
3. pubblicazione.

La pagina risiede in `https://hypha.s33d.fr/status/?p=<slug>`. Segue il tema chiaro o scuro del visitatore.

## Cosa mostra

- Un banner generale: operativo, degradato, disservizio parziale, disservizio grave, manutenzione.
- Ogni componente e la sua barra degli ultimi 90 giorni; passando sopra un giorno si ottiene la sua disponibilità.
- Incidenti in corso, poi lo storico a 90 giorni, con i loro aggiornamenti pubblici.
- Manutenzioni attive e quelle dei prossimi 7 giorni.

## Come viene calcolato lo stato

| Sorgente | Regola |
|---|---|
| Monitor | OK: operativo · avvertimento: degradato · allarme: disservizio parziale, o disservizio grave con priorità P1 |
| Manutenzione attiva | manutenzione |
| Test sintetico | il suo ultimo risultato |
| SLO | obiettivo mancato: disservizio parziale |

La disponibilità giornaliera è calcolata come lo SLO di un monitor. La pagina è in cache per 30 secondi. Non espone alcun nome di host, valore o query: solo i nomi dei componenti che hai scelto.

Il numero di pagine dipende dalla formula: vedi i [prezzi](/it/pricing/).
