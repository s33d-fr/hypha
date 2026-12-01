---
id: incidents
path: /it/docs/incidents/
title: Incidenti e postmortem
nav: Incidenti
section: Avvisare e agire
order: 43
updated: 2026-11-19
description: Dichiara e segui un incidente in HYPHA, conserva la sua cronologia, informa il pubblico, poi fai redigere la bozza del postmortem all’IA di S33D.
lead: Dichiarare, seguire, risolvere, imparare. La cronologia si compila da sola e l’IA scrive la prima bozza del postmortem.
---
## Dichiarare un incidente

- Dalla vista Problemi: **Apri un incidente** su un allarme. Il titolo, la gravità (ricavata dalla priorità) e il link al monitor sono compilati e la cronologia parte dallo storico del gruppo.
- Dalla pagina **Incidenti**: titolo, gravità da 1 a 5, responsabile, impatto sui clienti.

Ogni incidente riceve un numero all’interno del workspace.

## Seguire

- **Stato** e **gravità** si possono modificare; ogni modifica entra nella cronologia.
- **Cronologia**: note del team, aggiornamenti pubblici e, finché l’incidente è aperto, ogni cambio di stato dei monitor collegati.
- **Link** a monitor, host, servizi.
- **Grafici** dei monitor collegati sulla durata dell’incidente.
- **Notifiche**: creazione e cambi di stato vanno ai canali di incidente del workspace.

## Informare il pubblico

Collega l’incidente a una o più [pagine di stato](/it/docs/status-pages/): il suo titolo, stato e aggiornamenti pubblici vi compaiono, senza alcun dato interno.

## Il postmortem

Scheda **Postmortem**, pulsante **Bozza con l’IA**. HYPHA raccoglie la cronologia, gli avvisi collegati e i log di errore degli host interessati durante l’incidente, poi il modello di S33D scrive in Markdown:

- riepilogo, impatto, cronologia;
- causa radice;
- cosa ha funzionato, cosa no;
- azioni, in una tabella: azione, responsabile, scadenza.

Il testo resta modificabile. La redazione viene registrata nella cronologia. Il numero di bozze IA dipende dalla formula: vedi i [prezzi](/it/pricing/).
