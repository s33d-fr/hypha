---
id: accounts
path: /it/docs/accounts-and-roles/
title: Account, ruoli, chiavi e registro di audit
nav: Account e ruoli
section: Amministrare
order: 50
updated: 2026-11-19
description: Gestisci i membri di un workspace HYPHA, i loro ruoli, le chiavi di acquisizione e di applicazione e il registro di audit.
lead: Quattro ruoli, due tipi di chiavi e una traccia di ogni modifica.
---
## Workspace e accesso

- Su hypha.s33d.fr accedi con un account S33D (single sign-on). Un account può appartenere a più workspace; il selettore in cima allo schermo permette di passare dall’uno all’altro.
- In self-hosting gli account sono locali (login e password) e si può aggiungere un accesso OpenID Connect.
- Una sessione dura 7 giorni.

## Ruoli

| Ruolo | Può |
|---|---|
| Sola lettura (`viewer`) | vedere tutto, richiedere una spiegazione |
| Membro (`member`) | inoltre: monitor, dashboard, manutenzioni, incidenti, viste, test sintetici, SLO, report, proporre un’azione |
| Amministratore (`admin`) | inoltre: canali, chiavi, membri, mascheramento dei log, flotta, approvazione delle azioni, pagine di stato, condivisione pubblica delle dashboard |
| Proprietario (`owner`) | tutto; solo un proprietario può nominare un altro proprietario |

## Invitare

**Impostazioni › Membri**: un indirizzo email e un ruolo. L’invito diventa attivo quando la persona accede con quell’indirizzo. Un amministratore può cambiare un ruolo o rimuovere un membro in qualsiasi momento.

## Chiavi

**Impostazioni › Chiavi API**:

| Chiave | Serve a | Header |
|---|---|---|
| Acquisizione | inviare dati: agenti, OpenTelemetry | `X-Hypha-Api-Key` (oppure `Authorization: Bearer` per OTLP) |
| Applicazione | chiamare l’API dell’interfaccia da uno script | `X-Hypha-App-Key` |

- Una chiave inizia con `hph_`, seguito da 40 caratteri. Viene mostrata una sola volta, alla creazione: HYPHA ne conserva solo l’impronta.
- Una chiave di applicazione agisce con il ruolo della persona che l’ha creata.
- Una chiave di acquisizione non apre l’API dell’interfaccia.
- Una chiave si revoca con un clic; gli agenti che la usano vengono rifiutati subito. Per sostituirla, crea la nuova, installala (`HYPHA_FORCE_CONF=1` alla reinstallazione), poi revoca la vecchia.

## Registro di audit

**Impostazioni › Audit** (amministratore): ogni scrittura effettuata tramite l’interfaccia o l’API vi viene registrata: creazione, modifica, eliminazione, presa in carico, manutenzione, approvazione o rifiuto di un’azione, invio di un test, rotazione di una chiave, accesso, disconnessione. Per ciascuna: data, autore, oggetto, riepilogo, stato prima e dopo, indirizzo IP. Filtri per periodo, autore, tipo di oggetto, azione e testo.

Le voci sono conservate per 13 mesi.

## Consumi

**Impostazioni › Consumi** mostra, giorno per giorno, righe di log e relativo volume, punti di metrica, span, eventi RUM e controlli ricevuti, nonché il numero di host, dispositivi e serie, e i servizi più loquaci. Vedi anche [Formule e fatturazione](/it/docs/plans-and-billing/).

## Profilo

**Impostazioni › Profilo**: il tuo account, il tuo workspace, il suo hosting e le tue preferenze di lingua (francese o inglese) e di tema (scuro o chiaro), memorizzate nel browser.
