---
id: fleet
path: /it/docs/fleet/
title: Flotta di agenti e aggiornamenti firmati
nav: Flotta e aggiornamenti
section: Installare l’agente
order: 15
updated: 2026-11-19
description: Segui la versione e lo stato di ogni agente, aggiorna un’intera flotta dall’interfaccia, con binari firmati e verificati.
lead: Scegli una versione di destinazione nell’interfaccia e ogni agente si aggiorna da solo dopo aver verificato la firma del binario.
---
## La pagina Agenti

**Impostazioni › Agenti** elenca ogni agente: host, versione (colorata se in ritardo), sistema, ultimo contatto, stato di ogni collector e integrazione, funzionalità (azioni, test sintetici privati, aggiornamento automatico, dispositivi SNMP) e ultimo errore.

## Il canale di controllo

L’agente interroga il server ogni 30 secondi (`control.interval`). Legge la sua versione di destinazione, le azioni approvate e i test sintetici che gli sono assegnati. Il server non si connette mai all’agente: sulle tue macchine non viene aperta alcuna porta.

## Aggiornare una flotta

1. Imposta `auto_update: true` nella configurazione degli agenti interessati.
2. In **Impostazioni › Agenti**, seleziona un agente, più agenti o l’intera flotta di un sistema, poi scegli la versione di destinazione.
3. Segui lo stato in tempo reale: download, verifica, installazione, poi la nuova versione al contatto successivo.

A ogni aggiornamento, l’agente:

1. scarica `SHA256SUMS` e la sua firma `SHA256SUMS.sig` da `<url>/install/`;
2. verifica la firma **ed25519** con la chiave pubblica integrata nell’agente;
3. scarica il binario per la sua piattaforma e ne verifica la somma SHA-256;
4. esegue il nuovo binario per verificarne la versione e la configurazione corrente;
5. lo installa, poi si riavvia: su Linux tramite systemd, su Windows tramite un processo separato.

Una firma assente o errata blocca tutto: l’agente conserva il proprio binario e segnala il fallimento. Un fallimento viene ritentato un’ora dopo, al massimo tre volte. L’agente non torna mai a una versione precedente, a meno che tu non lo scelga esplicitamente.

Su Linux `/usr` resta in sola lettura per l’agente: prepara il binario verificato sotto `/var/lib/hypha` e al prossimo avvio l’unit verifica di nuovo la firma e lo installa.

In un container l’agente non si aggiorna mai da solo: cambia la versione dell’immagine.

## Self-hosting

Il kit di self-hosting serve i binari firmati e la loro firma sotto `/install/` sul tuo server: i tuoi agenti si aggiornano dai tuoi locali, senza raggiungere S33D.
