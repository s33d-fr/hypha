---
id: downtimes
path: /it/docs/downtimes/
title: Manutenzioni pianificate
nav: Manutenzioni
section: Avvisare e agire
order: 42
updated: 2026-11-19
description: Metti in manutenzione monitor, host o tag in HYPHA, una volta o con una pianificazione, senza perdere lo storico.
lead: Durante una manutenzione, HYPHA continua a valutare e a registrare, ma non notifica nessuno.
---
## Cosa fa una manutenzione

- I monitor coperti vengono valutati e i loro stati registrati; non esce alcuna notifica.
- I gruppi interessati portano il contrassegno «manutenzione» nella vista Problemi.
- Alla fine, un gruppo ancora non OK notifica normalmente, una sola volta.
- Un evento segna l’inizio e la fine.
- In una pagina di stato, un componente in manutenzione lo mostra.

## Ambito

- **Monitor**: un elenco, oppure tutti.
- **Tag**: il gruppo o l’host deve portare tutti i tag indicati (`env:preprod`, `role:db`).
- **Gruppi**: gruppi specifici (`host:web-02`).

## Durata e ricorrenza

- Una volta: subito per una durata (1 h, 4 h, 1 giorno, o personalizzata), oppure tra due date.
- Ogni giorno, ogni settimana (giorni scelti) o ogni mese (giorno del mese), a un orario dato, per una durata, nel fuso orario scelto, fino a una data di fine facoltativa.

## Dove impostarla

- Pagina **Manutenzioni**: elenco (prima quelle attive), creazione con anteprima dei monitor interessati.
- La pagina di un host: **Metti in manutenzione** (1 h, 4 h, 1 giorno, personalizzata).
- La pagina di un monitor e una riga della vista Problemi.
- Tramite l’API: `POST /api/v1/downtimes` con `{"duration_s": 3600, …}` parte subito (vedi [API](/it/docs/api/)).
