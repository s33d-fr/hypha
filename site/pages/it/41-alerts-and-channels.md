---
id: alerts
path: /it/docs/alerts-and-channels/
title: Avvisi, vista Problemi e canali di notifica
nav: Avvisi e canali
section: Avvisare e agire
order: 41
updated: 2026-12-19
description: La vista Problemi di HYPHA, la presa in carico, le priorità, le escalation, i canali di notifica (email, notifiche push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) e gli strumenti di ticketing: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine.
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | strumenti di ticketing, collegati in Impostazioni › Gestione dei ticket (vedi sotto) |

Ogni invio ha 10 secondi per riuscire e due tentativi aggiuntivi. I segreti di un canale (token, chiavi, header) non vengono mai più mostrati.

Le notifiche SMS, previste per le formule Pro ed Entreprise (0,10 € IVA esclusa ciascuna), non sono ancora aperte.

### Strumenti di ticketing

Impostazioni › **Gestione dei ticket** collega GLPI, ServiceNow, Jira (Cloud o Data Center, Jira Service Management compreso), iTop, Znuny (o OTRS Community) e Redmine. HYPHA vi apre tre tipi di ticket:

- **Problemi**: lo strumento si aggiunge come canale ai monitor che devono aprire ticket. Un ticket per monitor e per gruppo finché non è risolto. Per impostazione predefinita lo apre solo un allarme; l’impostazione «Avviso e allarme» aggiunge gli avvisi e l’assenza di dati.
- **Incidenti dichiarati**: la casella **Incidenti** di uno strumento vi apre un ticket per ogni incidente dichiarato (vedi [Incidenti](/it/docs/incidents/)), qualunque sia la sua gravità. Ogni cambio di stato vi scrive una nota; l’incidente risolto risolve il ticket. I ticket di un incidente compaiono nella sua pagina.
- **Manutenzioni**: con la casella delle manutenzioni, ogni manutenzione pianificata diventa un **change** (vedi [Manutenzioni](/it/docs/downtimes/)), con la sua finestra. Una modifica vi scrive una nota; la fine della finestra o l’eliminazione della manutenzione lo chiude (ServiceNow e iTop: solo una nota, la chiusura di un change resta al loro processo di gestione dei change). Una manutenzione già finita alla sua creazione non apre nulla; una manutenzione ricorrente apre un solo change.

Il titolo porta un riferimento stabile (`[HYPHA-1a2b3c4d5e]`), scritto anche nel campo di correlazione di ServiceNow e come etichetta Jira. Le notifiche successive (promemoria, escalation, instabilità, richiamo) scrivono una nota sul ticket aperto. Al ripristino, HYPHA risolve il ticket, poi lo rilegge: una risoluzione che lo strumento non ha applicato viene mostrata come errore.

**Verifica periodica**: ogni due minuti HYPHA rilegge ogni ticket aperto. Il numero, lo stato e la persona assegnata vengono mostrati sul problema, sull’incidente e in Impostazioni › Gestione dei ticket. Un ticket chiuso a mano nello strumento non chiude mai l’allarme; un ripristino che non è stato possibile trasmettere viene recuperato a questa rilettura.

Nulla va perso quando lo strumento non è raggiungibile: la richiesta attende nella coda di HYPHA, riprovata dopo 1, 2, 5, 15, 30 poi 60 minuti (o dopo il ritardo chiesto dallo strumento) per 24 ore. Prima di ogni creazione, HYPHA cerca il riferimento nello strumento: un invio interrotto dopo la creazione riprende il ticket esistente invece di aprirne un secondo. **Invia un test** apre un ticket, vi scrive una nota e lo risolve subito.

| Strumento | Accesso | Cosa fa HYPHA |
|---|---|---|
| GLPI | indirizzo dell’API REST (`apirest.php`), token dell’applicazione, token API di un utente (Preferences › Remote access keys), preferibilmente un account di servizio con il profilo Technician | ticket (incidente o richiesta), follow-up, soluzione (stato «Risolto»); manutenzione come change, risolto alla fine. Urgenza in base alla priorità del monitor. Facoltativi: entità, categoria ITIL, origine della richiesta |
| ServiceNow | indirizzo dell’istanza, account e password o client OAuth; ruolo itil | incidente, note di lavoro, stato e codice di risoluzione configurabili (codice vuoto: un codice attivo dell’istanza); manutenzione come richiesta di change (`change_request`, tipo configurabile), nota alla fine |
| Jira | indirizzo del sito, token API (Cloud) o token di accesso personale (Data Center), chiave del progetto | ticket del tipo scelto (tipi facoltativi per incidenti e manutenzioni), commenti, transizione verso uno stato completato |
| iTop | indirizzo, account con il profilo «REST Services User», organizzazione, team e agente | richiesta utente (o incidente, classe configurabile), registro privato; al ripristino, assegnazione al team e all’agente (iTop non risolve una richiesta nuova) poi risoluzione; manutenzione come change normale, nota alla fine, chiusura lasciata al processo di gestione dei change |
| Znuny | indirizzo che termina con `/otrs`, agente e password, utente cliente esistente, servizio web importato dal modello GenericTicketConnectorREST | ticket nella coda scelta con un articolo interno, poi articoli interni, stato di chiusura configurabile («closed successful»); manutenzione come ticket del tipo scelto. Le riletture passano per una sessione Znuny: la password non compare mai in un indirizzo |
| Redmine | indirizzo, chiave API (servizio web REST abilitato), progetto | segnalazione del tracker scelto, note, stato chiuso; manutenzione come segnalazione datata con la finestra |

GLPI, iTop, Znuny e Redmine accettano un indirizzo http per uno strumento della tua rete; ServiceNow e Jira richiedono https. Uno strumento su una rete privata viene raggiunto solo quando il workspace consente destinazioni private (self-hosting).

Provato a dicembre 2026 con Jira Cloud, un’istanza di sviluppo ServiceNow (account con il solo ruolo itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 e Redmine 6.1.7: per ciascuno, test del canale, incidente dichiarato aperto poi risolto, manutenzione aperta come change poi chiusa, assegnazione fatta nello strumento poi riletta. Jira: un vero allarme ha aperto un ticket in 30 secondi, e un ticket chiuso a mano è stato riletto senza chiudere l’allarme. ServiceNow: «Solution provided» non esiste più su quell’istanza; se lasciato vuoto, il codice di risoluzione viene preso tra i codici che l’istanza accetta.

## Escalation

Nelle opzioni di un monitor: se un gruppo resta non OK e non preso in carico dopo un ritardo (per esempio 15 minuti), HYPHA notifica altri canali, con un proprio messaggio. Più passaggi possono susseguirsi.

## Report pianificati

**Impostazioni › Report** invia via email, secondo la pianificazione scelta:

- un **riepilogo**: disponibilità degli host, avvisi per priorità, monitor più rumorosi, durata dei problemi, SLO, incidenti, host comparsi o scomparsi, aggiornamenti di sicurezza in sospeso, certificati da rinnovare entro 30 giorni;
- lo **stato degli SLO**;
- una **dashboard** resa come valori e piccoli grafici.

Ogni report ha un’anteprima e un pulsante di invio immediato.
