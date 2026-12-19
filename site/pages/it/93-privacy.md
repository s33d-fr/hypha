---
id: privacy
kind: page
path: /it/privacy/
title: Informativa sulla privacy di HYPHA
updated: 2026-12-19
description: Come S33D tratta i dati personali nel servizio HYPHA: dati dell’account e di fatturazione, dati di monitoraggio dei clienti, periodi di conservazione, responsabili del trattamento, hosting in Francia, diritti degli interessati.
lead: "HYPHA è ospitato da S33D sulla propria infrastruttura, in Francia. Questa pagina indica quali dati trattiamo, perché, per quanto tempo, con chi e come esercitare i tuoi diritti. Versione dell’17 dicembre 2026. Questa traduzione italiana è fornita per comodità; fa fede la versione francese."
---
> Traduzione fornita per comodità. Fa fede soltanto la versione francese.

## 1. Chi tratta i tuoi dati

**S33D**, SARL francese con capitale sociale di 1.000 €, Registro delle imprese di Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Francia. Contatto per qualsiasi domanda sui tuoi dati: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D agisce in due qualità:

| Dati | Ruolo di S33D |
|---|---|
| Account, membri, fatturazione, supporto, sicurezza e misurazione del sito e dell’interfaccia | **titolare del trattamento** |
| Dati di monitoraggio inviati dai clienti (metriche, log, tracce, inventario, eventi) | **responsabile del trattamento** per il cliente, che è il titolare |

In self-hosting (formula Libre), S33D non riceve alcun dato: tutto resta sul server del cliente.

## 2. Dati per i quali S33D è titolare del trattamento

| Dati | Finalità | Base giuridica | Conservazione |
|---|---|---|---|
| Account: identificatore, indirizzo email, nome, data dell’ultimo accesso | creare e proteggere l’accesso, collegarlo ai workspace | esecuzione del contratto | finché l’account esiste; cancellazione su richiesta, oppure entro 25 ore dall’eliminazione del tuo account S33D |
| Workspace: appartenenza, ruolo, inviti | gestire i diritti all’interno di un workspace | esecuzione del contratto | finché il workspace esiste; la tua appartenenza termina con il tuo account |
| Sessione: cookie `hypha_session`, indirizzo IP e browser della sessione | mantenerti connesso | esecuzione del contratto | 7 giorni |
| Sessione delle app iOS e Android: token di accesso conservato nel portachiavi (iOS) o nella memoria cifrata (Android) del dispositivo, indirizzo IP e versione dell'app | mantenere l'accesso all'app | esecuzione del contratto | 90 giorni, rinnovati finché l'app viene usata; cancellata alla disconnessione |
| Notifiche sul dispositivo: token del dispositivo (app) o indirizzo di sottoscrizione (browser), chiavi di cifratura delle notifiche, lingua | inviare gli avvisi che hai scelto | esecuzione del contratto | finché le notifiche restano attive; cancellati non appena Apple, Google o l'editore del browser segnala che il dispositivo non esiste più |
| Registro di audit: autore, azione, oggetto, data, indirizzo IP, browser | sicurezza, prova delle modifiche | legittimo interesse | 13 mesi; le tue voci perdono il tuo nome, il tuo indirizzo IP e il tuo browser quando elimini il tuo account |
| Fatturazione: ragione sociale, email di fatturazione, paese, partita IVA, abbonamento, consumi, fatture | fatturare le formule a pagamento | esecuzione del contratto, obbligo di legge | 10 anni per le scritture contabili |
| Scambi con il supporto | rispondere alle richieste | esecuzione del contratto, legittimo interesse | 3 anni dopo l’ultimo scambio |
| Log tecnici del server: indirizzo IP, data, pagina richiesta, browser | sicurezza e corretto funzionamento del servizio | legittimo interesse, obbligo di legge | 1 anno al massimo |
| Misurazione dell’interfaccia: visualizzazioni di pagina, tempi di caricamento, errori JavaScript, senza parametri di indirizzo | correggere lentezze ed errori dell’interfaccia | legittimo interesse | 30 giorni |
| Misurazione dell’app iOS e Android, dopo il tuo consenso: schermate aperte, gesti, errori e arresti anomali, chiamate a hypha.s33d.fr (indirizzo senza parametri, stato, durata), numero del tuo account, modello del dispositivo e versione del sistema | correggere i problemi dell’app | consenso, revocabile in qualsiasi momento nelle Impostazioni dell’app | 30 giorni |

L’account S33D serve per accedere a più servizi S33D. Se scegli di accedere con Google, Microsoft, Apple, Facebook o GitHub, S33D riceve da quel provider solo il tuo identificatore, il tuo indirizzo email verificato e il tuo nome; non ha mai accesso alla tua password.

S33D non vende alcun dato e non ne fa alcun uso pubblicitario.

## 3. Dati di monitoraggio

I dati che il cliente invia al Servizio possono contenere dati personali: nomi utente o indirizzi IP nei log, indirizzi email, nomi di macchine, attributi delle tracce, indirizzi delle pagine visualizzate dai visitatori di un sito seguito dal RUM. Per questi dati:

- il **cliente è il titolare del trattamento**: sceglie cosa invia, informa le persone interessate e risponde alle loro richieste;
- **S33D è il responsabile del trattamento**: tratta questi dati solo per fornire il Servizio, secondo la configurazione del cliente, ai sensi della sezione 13 delle [condizioni di vendita](/it/terms/); la formula Entreprise include un contratto di trattamento dei dati firmato;
- spiegazioni e postmortem sono redatti dal modello di IA di S33D, sui suoi server in Francia. I dati inviati al modello non vanno a nessun fornitore di IA e non sono usati per addestrare un modello;
- il cliente dispone di strumenti per limitare ciò che invia: mascheramento all’arrivo (regola `secrets` attiva per impostazione predefinita; carte, IBAN, email, numeri di telefono, indirizzi IP pubblici, numeri di sicurezza sociale a scelta), filtri di esclusione, righe scartate dall’agente prima di qualsiasi invio.

### Periodi di conservazione

Il periodo di visualizzazione dipende dalla formula; i dati vengono poi cancellati quando viene eseguita la regolare pulizia del database, indicata nell’ultima colonna.

| Dati | Découverte | Pro ed Entreprise | Cancellati al più tardi |
|---|---|---|---|
| Log e tracce | 3 giorni | 15 giorni; 30 o 90 giorni con l’opzione di retention estesa | 16 giorni dopo la ricezione; con l’opzione, 31 o 91 giorni |
| Metriche a piena risoluzione | 1 giorno | 15 giorni | 16 giorni |
| Metriche a 5 minuti | 30 giorni | 92 giorni | 93 giorni |
| Metriche a un’ora | non mostrate | 15 mesi | 16 mesi |
| Query dei database (DBM) | 15 giorni | 15 giorni | 16 giorni |
| Eventi RUM dei siti monitorati | 30 giorni | 30 giorni | 31 giorni |
| Sessioni degli utenti dei siti e delle applicazioni monitorati | 30 giorni dopo l’ultima visita | 30 giorni dopo l’ultima visita | 31 giorni dopo l’ultima visita |
| Processi, connessioni di rete, container | 3 giorni | 3 giorni | 4 giorni |
| Risultati dei controlli | 30 giorni | 30 giorni | 31 giorni |
| Risultati dei test sintetici | 92 giorni | 92 giorni | 93 giorni |
| Eventi e cambi di stato degli avvisi | 13 mesi | 13 mesi | 14 mesi |
| Inventario hardware e software | ultimo rapporto di ogni host | ultimo rapporto di ogni host | alla cancellazione dell’host o del workspace |

Le impostazioni del workspace (monitor, dashboard, canali, incidenti) sono conservate finché il workspace esiste. Su richiesta del proprietario, il workspace e i suoi dati vengono cancellati senza attendere queste scadenze, fatte salve le scritture di fatturazione.

Quando elimini il tuo account S33D, HYPHA cancella entro 25 ore in condizioni normali il tuo account e ogni workspace di cui eri l’unico membro, con i suoi dati. Un workspace condiviso resta ai suoi altri membri: se ne eri l’unico owner, l’admin più anziano diventa owner; le chiavi API che hai creato vengono eliminate e il tuo indirizzo è sostituito da una menzione neutra negli incidenti e nel registro di audit. I canali di notifica restano come li ha configurati il workspace. I documenti di fatturazione sono conservati 10 anni, senza ragione sociale, e-mail di fatturazione né partita IVA.

## 4. Destinatari e responsabili del trattamento

I dati sono accessibili solo al personale di S33D che ne ha bisogno per il Servizio e ai membri del workspace secondo il loro ruolo. S33D si avvale dei seguenti responsabili del trattamento:

| Responsabile | Ruolo | Dati | Ubicazione |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | pagamento e fatturazione delle formule a pagamento | identità di fatturazione, email, paese, partita IVA, metodo di pagamento (inserito presso Stripe), importi | Irlanda; possibili trasferimenti verso gli Stati Uniti, coperti dalle clausole contrattuali tipo della Commissione europea |
| OVH SAS | hosting dei due server di relay di posta di S33D | email di notifica e di report (indirizzo del destinatario, contenuto dell’avviso) | Francia |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) e l'editore del browser (Google, Mozilla, Apple, Microsoft) | consegna delle notifiche a iPhone, iPad, telefono Android o browser | token del dispositivo e una notifica cifrata end-to-end che non possono leggere; su iPhone e iPad compare un testo generico («Nuova notifica. Apri HYPHA per leggerla.») se il dispositivo non riesce a decifrarla | Stati Uniti; trasferimenti coperti dalle clausole contrattuali tipo della Commissione europea |

Nessun altro responsabile riceve dati dal Servizio: nessuno strumento di misurazione dell’audience, nessuna rete pubblicitaria, nessun fornitore di IA. Le notifiche SMS, annunciate come in arrivo, comporteranno un aggiornamento di questo elenco prima della loro apertura.

I canali di notifica che il cliente configura (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhook) e i suoi strumenti di ticketing (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) ricevono gli avvisi e, se lo sceglie, i suoi incidenti dichiarati e le sue manutenzioni, su istruzione del cliente; sono fornitori del cliente stesso. HYPHA rilegge inoltre, in questi strumenti di ticketing, lo stato e la persona assegnata dei ticket che ha aperto. Allo stesso modo, i connettori cloud leggono gli account che il cliente indica, dai propri agenti.

S33D può comunicare dati alle autorità che ne facciano richiesta in un quadro legale.

## 5. Hosting e trasferimenti

Il Servizio e i suoi dati sono ospitati sull’infrastruttura di S33D, in Francia. Gli unici trasferimenti possibili al di fuori dell’Unione europea sono quelli di Stripe, descritti sopra, e quelli che il cliente innesca scegliendo un canale di notifica situato fuori dall’Unione.

## 6. Sicurezza

S33D cifra gli scambi (HTTPS), conserva solo l’impronta delle chiavi API, registra ogni modifica nel registro di audit, separa i dati per workspace e applica le misure descritte nella pagina [Sicurezza](/it/docs/security/). Nessuna misura elimina ogni rischio: S33D informa il cliente di qualsiasi violazione di dati personali che lo riguardi senza ingiustificato ritardo.

## 7. Cookie e archiviazione del browser

| Nome | Tipo | Finalità | Durata |
|---|---|---|---|
| `__Host-hypha_session` | cookie, necessario | accesso all’interfaccia | 7 giorni |
| `__Host-hypha_oidc` | cookie, necessario | proteggere l’accesso con l’account S33D | 10 minuti |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | local storage | lingua, tema, menu e aggiornamento scelti | finché non li cancelli |
| `hypha_rum_sid` | session storage | misurazione delle prestazioni dell’interfaccia | 30 minuti di inattività e chiusura della scheda |
| `hypha_sid` | cookie, misurazione dell’audience (dopo il tuo consenso) | collegare le pagine dell’interfaccia che visualizzi alle richieste ricevute dal server | 30 minuti di inattività |

Nessun cookie pubblicitario o di social network. La pagina di pagamento di Stripe imposta i propri cookie, disciplinati dalla politica di Stripe.

Lo script RUM che il cliente inserisce nei propri siti imposta un cookie `hypha_sid`: un identificatore di sessione estratto a caso, cancellato dopo 30 minuti di inattività, che i log di accesso del server del cliente ritrovano (l’opzione `data-cookie="false"` lo rimuove). Registra le pagine visualizzate, i clic (nome dell’elemento, mai un valore digitato) e le chiamate di rete (indirizzo senza parametri, stato, durata), e rimuove per impostazione predefinita i parametri di indirizzo. Gli SDK Android e iOS registrano gli stessi dati nelle applicazioni del cliente. Le sessioni ricostruite a partire dai log di accesso non conservano mai il valore di un cookie: solo un’impronta calcolata con un segreto proprio del workspace. Il cliente informa i propri visitatori di questa misurazione e raccoglie il loro consenso quando la legge lo richiede. Quando il cliente invia i registri di accesso dei suoi server, la pagina Audience conta anche le visite dei suoi siti e la loro provenienza: un'impronta dell'indirizzo e del browser, calcolata con lo stesso segreto, serve a questo per quattro giorni al massimo, poi restano solo numeri giornalieri. S33D conta così le visite di hypha.s33d.fr.

## 8. I tuoi diritti

Hai diritto di accesso, rettifica, cancellazione, limitazione, portabilità e opposizione, e il diritto di dare istruzioni sul destino dei tuoi dati dopo la tua morte. Scrivi a [contact@s33d.fr](mailto:contact@s33d.fr); rispondiamo entro un mese. Può essere richiesto un documento di identità in caso di dubbio sulla tua identità.

Per i dati di monitoraggio, rivolgiti prima al cliente che usa HYPHA: è il titolare del trattamento. S33D inoltra al cliente qualsiasi richiesta che riceve.

Puoi presentare un reclamo alla CNIL, l’autorità francese per la protezione dei dati (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), o all’autorità del tuo paese.

### Eliminare il tuo account

Il tuo account HYPHA è il tuo account S33D. Per eliminarlo, da un browser o dall'app HYPHA (Impostazioni, «Elimina il mio account»):

1. apri [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) ed effettua l'accesso;
2. conferma l'eliminazione.

Entro 25 ore, HYPHA cancella il tuo account, le tue sessioni del browser e delle app, i tuoi dispositivi registrati per le notifiche, le tue chiavi API e ogni workspace di cui eri l'unico membro, con i suoi dati. Restano i documenti di fatturazione, 10 anni, senza ragione sociale, e-mail di fatturazione né partita IVA, e le righe del registro di audit, al massimo 13 mesi, senza il tuo nome, il tuo indirizzo IP né il tuo browser. Per cancellare una parte dei tuoi dati senza eliminare l'account, scrivi a [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Modifiche

Questa informativa può cambiare, in particolare con nuove funzionalità. La data della versione è in cima alla pagina; le modifiche importanti vengono comunicate via email ai proprietari dei workspace.
