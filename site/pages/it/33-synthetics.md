---
id: synthetics
path: /it/docs/synthetics/
title: Test sintetici
nav: Test sintetici
section: Osservare
order: 33
updated: 2026-11-19
description: Test sintetici di HYPHA: HTTP, TCP, TLS, DNS, ICMP, percorsi multistep, SMTP, IMAP, round trip della posta e DNS della posta, da S33D o dai tuoi agenti.
lead: HYPHA mette alla prova a intervalli regolari i tuoi siti, le tue API e la tua posta, da S33D o dall’interno della tua rete.
---
## Tipi di test

| Tipo | Cosa verifica |
|---|---|
| `http` | stato atteso, testo atteso, durata, redirect, scadenza del certificato |
| `multistep` | un percorso di più richieste, con asserzioni e variabili estratte da un passaggio al successivo |
| `tcp` | una porta è aperta |
| `ssl` | il certificato presentato (catena, nome, scadenza), anche dietro STARTTLS (SMTP, IMAP, POP3) |
| `dns` | la risposta per un record (tipo, server interrogato, valore atteso) |
| `icmp` | risposta al ping |
| `smtp`, `imap` | banner, capacità, STARTTLS o TLS a seconda della porta, certificato |
| `mail_roundtrip` | invio autenticato, poi recupero IMAP del messaggio; oppure tramite un echo esterno di cui si legge il rapporto SPF e DKIM |
| `mail_dns` | MX, SPF (unico, qualificatore finale, al massimo 10 lookup), DMARC, DKIM per i selector indicati, blocklist |

Intervallo: da 30 secondi a 24 ore; almeno 5 minuti per `mail_roundtrip` e `mail_dns`.

## Asserzioni

I test `http`, `ssl` e ogni passaggio di un `multistep` accettano asserzioni:

| Asserzione | Esempio |
|---|---|
| `status` | uguale a 200 |
| `header` | `content-type` contiene `json` |
| `body_contains` | il body contiene `Order confirmed` |
| `json_path` | `$.stock` maggiore di 0 |
| `latency_ms` | minore di 800 |

Operatori: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Percorsi multistep

Ogni passaggio può estrarre un valore (`json_path`, header o espressione regolare) e riutilizzarlo più avanti come `{{name}}` nell’indirizzo, negli header o nel body. Esempio: ottenere un token, poi chiamare l’API con esso. Il risultato dettaglia durata, stato e asserzioni di ogni passaggio.

## Posizioni

- **S33D**: il test gira dai server di S33D, solo verso indirizzi pubblici.
- **I tuoi agenti** (posizione privata): il test gira dalla rete di un host, indirizzi interni compresi. Attiva `synthetics.enabled: true` sull’agente; riceve i suoi test tramite il canale di controllo e restituisce i risultati. `max_concurrent` limita i test simultanei (4 per impostazione predefinita).

Un test può girare da più posizioni; la pagina del test mostra i risultati per posizione e il monitor può generare un avviso solo a partire da un dato numero di posizioni in errore. I test `mail_roundtrip` e `mail_dns` girano solo da S33D.

## Posta

Per una posta monitorata end to end:

1. `smtp` su ogni MX (porta 25) e sulla submission (587);
2. `imap` sulla 993;
3. `ssl` con STARTTLS per la scadenza dei certificati;
4. `mail_roundtrip`: una casella dedicata invia a sé stessa un messaggio e lo recupera; ogni esecuzione elimina solo il proprio messaggio;
5. `mail_dns` su ciascuno dei tuoi domini: SPF, DMARC, DKIM e blocklist.

La password di una casella di test viene restituita mascherata dall’API e non è mai mostrata.

## Avvisi

Il modello **Test sintetico in errore** genera un avviso dopo N errori consecutivi (2 per impostazione predefinita). I certificati raccolti dai test compaiono anche nella pagina **Certificati**.

## Cosa contano le formule

I test eseguiti da S33D sono conteggiati per formula; i test eseguiti dai tuoi agenti non sono mai limitati. Vedi i [prezzi](/it/pricing/).
