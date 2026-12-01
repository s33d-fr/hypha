---
id: faq
kind: page
path: /it/faq/
title: Domande frequenti su HYPHA
updated: 2026-11-19
description: Risposte alle domande comuni su HYPHA: prezzo, formule, hosting dei dati, agente, sicurezza, IA, self-hosting, disdetta.
lead: Risposte brevi alle domande che ci vengono poste più spesso. La documentazione contiene i dettagli.
---
## Il prodotto

### Cos’è HYPHA?

HYPHA è la piattaforma di monitoraggio di S33D: metriche dei server, log, tracce, rete, cloud, avvisi e pagine di stato, in un unico posto. Ti dice la causa probabile di un guasto con le sue prove, nella tua lingua, poi propone la riparazione, che approvi con un clic.

### Cosa può monitorare?

Server Linux e Windows, container Docker, cluster Kubernetes, database (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), web server e server di posta, switch, NAS, stampanti e UPS via SNMP, account AWS, Azure, Google Cloud, OVHcloud e Scaleway, hypervisor vSphere, Proxmox, Hyper-V e KVM, siti e API tramite test sintetici, e le tue applicazioni tramite OpenTelemetry.

### HYPHA sostituisce i nostri strumenti attuali?

HYPHA copre monitoraggio dell’infrastruttura, log, tracce, test sintetici, avvisi, incidenti e pagine di stato. I nomi delle sue metriche seguono le convenzioni di Datadog e riceve OpenTelemetry e StatsD: le tue dashboard e le applicazioni strumentate trovano rapidamente la loro strada.

### In quali lingue?

L’interfaccia, la documentazione e le spiegazioni dei guasti esistono in francese e in inglese.

## Prezzi e formule

### HYPHA è gratuito?

Sì, in due modi: la formula **Libre** (il software sul tuo server, senza limiti) e la formula **Découverte** (ospitata da S33D, 5 host, senza carta di credito). La formula **Pro** costa 2 € IVA esclusa per host al mese, o 1,50 € con formula annuale. Vedi i [prezzi](/it/pricing/).

### Come vengono contati gli host?

Sul consumo effettivo, a ore, nel mese, non sul picco. Un server attivo dieci giorni su trenta conta come un terzo di host-mese. Un dispositivo SNMP o una risorsa cloud letta da un connettore costa 0,50 € IVA esclusa al mese su Pro.

### Cosa succede quando raggiungo un limite di Découverte?

Ciò che lo supera viene rifiutato e l’interfaccia te lo comunica: un sesto host non viene memorizzato, i log oltre 500 MB vengono rifiutati fino a mezzanotte UTC, le spiegazioni tornano disponibili il 1º del mese. Nulla viene mai fatturato senza passare a una formula a pagamento.

### C’è un impegno?

Non sulla formula mensile: ti fermi quando vuoi, l’abbonamento dura fino alla fine del mese in corso. La formula annuale impegna un numero di host per un anno, pagato in anticipo, in cambio di uno sconto del 25%.

### I prezzi sono IVA inclusa o esclusa?

Esclusa. Si aggiunge l’IVA francese al 20%; un’azienda di un altro paese dell’Unione europea con un numero di partita IVA valido è soggetta a inversione contabile (reverse charge).

### Ci sono sconti?

Sì: −50% su Pro per organizzazioni non profit, istruzione e ricerca, con documentazione. Gli enti locali pagano il prezzo Pro e possono pagare tramite mandato amministrativo pubblico francese.

### Come si paga?

Con carta, sulla pagina sicura di Stripe. S33D non vede mai i tuoi dati bancari. La formula Entreprise accetta ordini d’acquisto e mandati amministrativi pubblici francesi.

## Dati e sicurezza

### Dove sono ospitati i miei dati?

Sull’infrastruttura di S33D, in Francia. Le spiegazioni dell’IA vengono scritte sui server di S33D: nulla va a un fornitore di IA. In self-hosting, nulla lascia il tuo server.

### Per quanto tempo vengono conservati i miei dati?

Dipende dalla formula: su Découverte, log e tracce 3 giorni, metriche 30 giorni; su Pro, log e tracce 15 giorni (30 o 90 giorni come opzione), metriche fino a 15 mesi a risoluzione di un’ora. Vedi l’[informativa sulla privacy](/it/privacy/).

### L’agente è sicuro?

Non apre alcuna porta: invia i suoi dati in HTTPS e interroga lui stesso il server. I suoi aggiornamenti sono firmati e verificati. I connettori usano account in sola lettura. Le riparazioni sono disattivate per impostazione predefinita e, quando sono attive, lasciano passare solo le azioni con nome che autorizzi. Vedi [Sicurezza](/it/docs/security/).

### Possiamo evitare di inviare dati sensibili?

Sì. La regola di mascheramento `secrets` rimuove per impostazione predefinita token, password e chiavi dai log, prima che vengano scritti. Le altre regole (carte, IBAN, email, numeri di telefono, indirizzi IP, numeri di sicurezza sociale) si attivano con un clic. I filtri di esclusione scartano intere righe e si può indicare all’agente di non inviare mai certe righe.

### Dobbiamo concedere l’accesso amministrativo ai nostri cloud?

No. Ogni connettore richiede il più piccolo permesso di lettura: ruolo Reader su Azure, `compute.viewer` su Google, alcune azioni `Describe` su AWS, richieste `GET` su OVHcloud.

## IA e riparazione

### Come funziona la spiegazione di un guasto?

Su un allarme, un host, una riga di log o una traccia, HYPHA raccoglie log, metriche, controlli, eventi e processi, poi il modello di S33D descrive cosa sta succedendo, la causa probabile con le sue prove, la soluzione e come prevenirlo. Calcola da 5 a 30 secondi.

### L’IA agisce da sola sui miei server?

No. Propone un’azione con nome (per esempio, riavviare un servizio). Una persona la approva con un clic e l’agente la esegue solo se la configurazione dell’host lo consente.

## Installazione

### Come installo l’agente?

Un comando su Linux o Windows, indicato in **Impostazioni › Installa l’agente**. Esistono anche pacchetti `.deb` e `.rpm` e un’immagine Docker. Vedi [Iniziare](/it/docs/getting-started/).

### L’agente rallenta i miei server?

Punta a meno dell’uno per cento di un core e a meno di 60 MB di memoria, gira a bassa priorità e systemd lo limita in caso di comportamento anomalo.

### Possiamo ospitare HYPHA da soli?

Sì, con Docker Compose: è la formula Libre, gratuita e senza limiti. Vedi [Self-hosting](/it/docs/self-hosting/).

## Account

### Come mi fermo?

Torna a Découverte da **Impostazioni › Formula e fatturazione**: l’abbonamento termina alla fine del periodo. Per eliminare il tuo account e i tuoi dati, scrivi a [contact@s33d.fr](mailto:contact@s33d.fr).

### Chi contatto?

S33D, a [contact@s33d.fr](mailto:contact@s33d.fr).
