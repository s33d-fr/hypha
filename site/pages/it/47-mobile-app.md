---
id: mobile
path: /it/docs/mobile-app/
title: "HYPHA sul tuo telefono: app installabile e notifiche push"
nav: App mobile
section: Avvisare e agire
order: 47
updated: 2026-12-30
description: Installa HYPHA come app su Android, su iPhone (iOS 16.4 o successivo) o su un computer, abilita le notifiche push, ricevi un avviso, leggi la causa e prendi in carico dalla notifica.
lead: Un'app di reperibilità, dagli store o direttamente dal browser. HYPHA si installa dal browser, suona sul tuo telefono, apre il problema con la spiegazione della sua causa e si prende in carico con un tocco.
---
## Dall'App Store o da Google Play

L'app HYPHA è sull'[App Store](https://apps.apple.com/app/id6844237104) (iPhone) e su [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Mostra i problemi, la loro causa e gli host, conferma un avviso e riceve notifiche cifrate solo per il tuo telefono. Dalla versione 1.1, la scheda **Esplora** apre le altre pagine del tuo HYPHA: metriche, log, monitor, incidenti, dashboard e impostazioni.

Al primo avvio, lascia hypha.s33d.fr o tocca **Altro server** per inserire l'indirizzo del tuo server, poi accedi. Il resto di questa pagina descrive l'installazione dal browser.

## Installare HYPHA

L’interfaccia di HYPHA si installa come app: un’icona nella schermata Home, una finestra propria, apertura direttamente su **Problemi**, scorciatoie verso Problemi e Incidenti (pressione prolungata sull’icona, su Android e sui computer).

### Android

1. Apri https://hypha.s33d.fr in Chrome (oppure Edge, Samsung Internet) e accedi.
2. Menu **⋮** › **Installa app** (a seconda della versione: **Aggiungi a schermata Home**). Il pulsante **Installa HYPHA** in **Impostazioni › Profilo** fa lo stesso quando il browser lo propone.
3. Apri HYPHA dalla sua icona.

### iPhone e iPad (iOS 16.4 o successivo)

Su iPhone e iPad le notifiche funzionano solo nell’app aggiunta alla schermata Home, non in una scheda di Safari.

1. Apri https://hypha.s33d.fr in **Safari**.
2. Pulsante **Condividi** › **Aggiungi alla schermata Home** › **Aggiungi**.
3. Apri HYPHA dalla nuova icona, accedi, poi abilita le notifiche (qui sotto).

### Computer

In Chrome o Edge l’icona di installazione compare alla fine della barra degli indirizzi (oppure menu › **Installa HYPHA**). Anche Firefox e Safari su desktop ricevono le notifiche push in una scheda, senza installazione.

## Abilitare le notifiche su un dispositivo

In **Impostazioni › Profilo**, blocco **Notifiche push su questo dispositivo**:

1. **Abilita le notifiche su questo dispositivo**: il browser chiede il permesso; accetta.
2. **Invia un test**: una «HYPHA · notifica di test» arriva in pochi secondi.

**I miei dispositivi** elenca i dispositivi iscritti al tuo account (ultimo invio riuscito, ultimo errore); **Rimuovi** ne annulla l’iscrizione. Al massimo dieci dispositivi per persona. Un dispositivo appartiene a una persona, non a un workspace: riceve i canali di ogni workspace che nomina quella persona. La **disconnessione** da HYPHA annulla l’iscrizione del dispositivo, in modo che un dispositivo condiviso non riceva più i tuoi avvisi.

Se le notifiche sono state rifiutate una volta, il browser non lo richiede più: consentile nelle impostazioni del sito (lucchetto nella barra degli indirizzi, oppure Impostazioni › Notifiche del telefono), poi torna al tuo profilo.

## Il canale «Notifiche push»

Un amministratore crea il canale in **Impostazioni › Canali di notifica** › **Nuovo canale**, tipo **Notifiche push**:

- **Tutti i membri del workspace**, oppure **Membri selezionati**;
- ogni destinatario riceve sui dispositivi che ha abilitato; un membro rimosso dal workspace non riceve più nulla;
- collega il canale ai monitor (o alle escalation) come qualsiasi altro canale; **Invia un test** ti dice a quanti dispositivi è andato il test.

## La notifica

- **Titolo**: stato, priorità e monitor, per esempio «Allarme · P1 · Disco quasi pieno»; un promemoria, un’escalation o un monitor in flapping lo indicano per primi.
- **Testo**: l’host e il messaggio del monitor (al massimo 400 caratteri).
- **Toccando la notifica** si apre HYPHA su **Problemi**, nel workspace del problema, con la **spiegazione della causa** dell’IA di S33D (quando è attiva per il workspace).
- **Prendi in carico** (Android e computer) prende in carico il problema senza aprire l’app, con la sessione del tuo browser: nella notifica non viene inserito alcun token. Serve almeno il ruolo di **membro** nel workspace. Se la tua sessione è scaduta, la notifica lo dice: apri HYPHA, accedi di nuovo, poi prendi in carico. iPhone e iPad non mostrano pulsanti su queste notifiche: toccala, poi prendi in carico in **Problemi**.
- Il ritorno a OK sostituisce la notifica di allarme; un promemoria fa suonare di nuovo il dispositivo.

## Privacy e limiti

- Il messaggio viene cifrato per il dispositivo (RFC 8291) prima di partire: il servizio push del browser (Google per Chrome e Android, Apple, Mozilla, Microsoft) lo trasporta senza poterlo leggere.
- Il servizio push conserva un messaggio per 24 ore mentre il dispositivo è offline. Se un allarme e il suo ripristino avvengono in quel lasso di tempo, viene consegnato solo lo stato più recente.
- Su Android, per una reperibilità affidabile il risparmio energetico non deve trattenere il browser (Impostazioni › App › Chrome › Batteria › Senza restrizioni).
- Senza rete, l’app mostra una pagina «HYPHA è offline»; non conserva alcun dato sul dispositivo, solo i file dell’interfaccia, rinnovati a ogni aggiornamento di HYPHA.

## Self-hosted

Le notifiche push richiedono una chiave VAPID specifica per il tuo server:

```bash
docker compose exec api python -m hypha vapid-key
```

Aggiungi la riga stampata (`HYPHA_VAPID_PRIVATE_KEY=…`) al file `.env`, poi `docker compose up -d`. Cambiare questa chiave costringe ogni utente ad abilitare di nuovo le notifiche sui propri dispositivi. `HYPHA_VAPID_SUBJECT` (facoltativo) fornisce ai servizi push il contatto dell’operatore (`mailto:` o `https:`); per impostazione predefinita, l’indirizzo pubblico di HYPHA.

L’interfaccia deve essere servita in HTTPS con un certificato di cui i dispositivi si fidano (un certificato autofirmato impedisce il service worker) e il server deve raggiungere i servizi push dei browser in HTTPS (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
