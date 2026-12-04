---
id: alerts
path: /it/docs/alerts-and-channels/
title: Avvisi, vista Problemi e canali di notifica
nav: Avvisi e canali
section: Avvisare e agire
order: 41
updated: 2026-11-21
description: La vista Problemi di HYPHA, la presa in carico, le priorità, le escalation e i tredici canali di notifica: email, notifiche push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI.
lead: Un unico elenco di ciò che non va, ordinato per priorità, e notifiche che raggiungono il luogo in cui lavora il team.
---
## La vista Problemi

In cima alla barra laterale, **Problemi** elenca ogni gruppo di monitor del workspace che non è OK, ordinato per priorità poi per anzianità. Il conteggio dei problemi non presi in carico resta visibile nella barra laterale.

Per ogni riga: priorità, stato, monitor, gruppo, host, valore, durata in corso, presa in carico, ultima notifica. Azioni:

- **Prendi in carico**, con un commento: rinotifiche ed escalation si fermano; un ritorno a OK cancella la presa in carico. La selezione multipla prende in carico in blocco.
- **Spiega**: l’IA di S33D descrive la causa probabile (vedi [Spiegare e riparare](/it/docs/explain-and-repair/)).
- **Metti in manutenzione** (vedi [Manutenzioni](/it/docs/downtimes/)).
- **Apri un incidente**, precompilato con il monitor, il gruppo e la loro cronologia (vedi [Incidenti](/it/docs/incidents/)).

Filtri: priorità, stato, preso in carico o no, trattenuto da una manutenzione o da una dipendenza, testo libero.

## Priorità

| Priorità | Colore | Uso suggerito |
|---|---|---|
| P1 | rosso | servizio fuori uso per i clienti |
| P2 | arancione | guasto che peggiora o che colpisce una funzionalità |
| P3 | giallo | degrado da gestire in giornata |
| P4 | blu | da pianificare |
| P5 | grigio | informazione |

## Canali di notifica

**Impostazioni › Canali di notifica** (ruolo amministratore). Ogni canale ha un pulsante **Invia un test**.

| Canale | Impostazioni |
|---|---|
| Email | uno o più indirizzi; messaggio HTML semplice con stato, valore, soglia, link al monitor e alla spiegazione, e le ultime righe di log dell’host |
| Notifiche push | tutti i membri del workspace o membri selezionati; notifica sui telefoni e sui computer che hanno abilitato, con il link al problema e alla sua spiegazione, e un pulsante **Prendi in carico** (vedi [App mobile](/it/docs/mobile-app/)) |
| Webhook | indirizzo e header; body JSON `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | indirizzo del webhook in ingresso |
| Telegram | token del bot e identificatore della chat |
| ntfy | server, topic, token facoltativo |
| PagerDuty | routing key (Events API v2): trigger poi resolve |
| Opsgenie | chiave API e regione (UE o US): creazione poi chiusura |
| GLPI | indirizzo dell’API REST, token dell’applicazione e token API di un utente: ticket aperto all’allarme, risolto al ripristino (vedi sotto) |

Ogni invio ha 10 secondi per riuscire e due tentativi aggiuntivi. I segreti di un canale (token, chiavi, header) non vengono mai più mostrati.

Le notifiche SMS, previste per le formule Pro ed Entreprise (0,10 € IVA esclusa ciascuna), non sono ancora aperte.

### Canale GLPI

Un allarme apre un ticket in [GLPI](https://glpi-project.org) tramite la sua API REST (`apirest.php`); il ripristino lo risolve.

- **Allarme** (ALERT, WARN, nessun dato): viene aperto un ticket, con titolo composto dal monitor e dal gruppo seguiti da un riferimento stabile (`[HYPHA-1a2b3c4d5e]`); la sua urgenza segue la priorità del monitor (da P1 molto alta a P5 molto bassa). Finché quel ticket non è risolto, promemoria, escalation e peggioramenti vi aggiungono un **follow-up** invece di aprire un altro ticket.
- **Ripristino**: un follow-up «ripristinato», poi una **soluzione**: il ticket diventa «Risolto» (la chiusura resta a GLPI e alla sua regola di approvazione).
- **Invia un test**: un ticket aperto e subito risolto.

Impostazioni: l’indirizzo (`https://your-glpi/apirest.php`, oppure l’indirizzo di GLPI, completato automaticamente), il **token dell’applicazione** (Setup › General › API: abilita l’API REST, poi un client API con il suo token) e un **token API utente** (Preferences › Remote access keys), preferibilmente un account di servizio con il profilo Technician (autorizzato a creare ticket e ad aggiungere follow-up e soluzioni). Facoltativi: tipo (incidente o richiesta), entità, categoria ITIL, origine della richiesta (ID numerici di GLPI). L’API è raggiunta solo con i token: nessun login né password. Per ogni invio una sessione viene aperta poi chiusa. Un GLPI su una rete privata viene raggiunto solo quando il workspace consente destinazioni private (self-hosting).

Testato su GLPI 12.0.2 (immagine ufficiale, MariaDB 11.4): ticket aperto con urgenza «molto alta» per un monitor P1, follow-up aggiunto dal promemoria, follow-up e soluzione al ripristino (stato «Risolto»), test del canale, token rifiutato (l’errore `ERROR_GLPI_LOGIN_USER_TOKEN` mostrato così com’è).

## Escalation

Nelle opzioni di un monitor: se un gruppo resta non OK e non preso in carico dopo un ritardo (per esempio 15 minuti), HYPHA notifica altri canali, con un proprio messaggio. Più passaggi possono susseguirsi.

## Report pianificati

**Impostazioni › Report** invia via email, secondo la pianificazione scelta:

- un **riepilogo**: disponibilità degli host, avvisi per priorità, monitor più rumorosi, durata dei problemi, SLO, incidenti, host comparsi o scomparsi, aggiornamenti di sicurezza in sospeso, certificati da rinnovare entro 30 giorni;
- lo **stato degli SLO**;
- una **dashboard** resa come valori e piccoli grafici.

Ogni report ha un’anteprima e un pulsante di invio immediato.
