---
id: terms
kind: page
path: /it/terms/
title: Condizioni di vendita di HYPHA
updated: 2026-11-19
description: Condizioni generali di vendita del servizio HYPHA ospitato da S33D: formule Découverte, Pro ed Entreprise, prezzi, fatturazione a consumo, pagamento, disdetta, dati, responsabilità.
lead: "Queste condizioni disciplinano l’uso del servizio HYPHA ospitato da S33D su hypha.s33d.fr. Versione del 19 novembre 2026. Questa traduzione italiana è fornita per comodità; fa fede la versione francese."
---
> Traduzione fornita per comodità. Fa fede soltanto la versione francese.

## 1. Oggetto

Le presenti condizioni generali di vendita («Condizioni») disciplinano la fornitura del servizio di monitoraggio **HYPHA** ospitato da S33D e disponibile su hypha.s33d.fr (il «Servizio»), nelle formule **Découverte**, **Pro** ed **Entreprise**. Creare un workspace o sottoscrivere una formula significa accettare le Condizioni in vigore.

La formula **Libre** (il software installato dal cliente sui propri server) non è un servizio fornito da S33D: è disciplinata dalle licenze del software, AGPL v3 per il server e l’interfaccia, Apache 2.0 per l’agente, e non da queste Condizioni.

## 2. Fornitore

Il Servizio è fornito da **S33D**, SARL francese con capitale sociale di 1.000 €, iscritta al Registro delle imprese di Douai con il numero 131 908 329, partita IVA UE FR16131908329, con sede legale in 6 Résidence Beauséjour, 59310 Faumont, Francia. Contatto: [contact@s33d.fr](mailto:contact@s33d.fr). Vedi le [note legali](/it/legal-notice/).

## 3. Clienti

Il Servizio è rivolto a aziende, organizzazioni non profit, istituti di istruzione e ricerca, enti locali e privati. Le disposizioni specifiche per i consumatori (sezioni 10 e 16) si applicano solo a un cliente che agisce al di fuori di qualsiasi attività professionale.

## 4. Account e workspace

L’accesso avviene tramite un account S33D. Il primo accesso crea un **workspace** con la formula Découverte, di cui l’utente è il **proprietario**. Solo il proprietario sceglie la formula e gestisce la fatturazione; il proprietario risponde dei membri che invita. Il cliente mantiene riservati le proprie credenziali e chiavi e revoca qualsiasi chiave compromessa.

## 5. Descrizione del Servizio

Il Servizio raccoglie, memorizza e mostra i dati di monitoraggio che il cliente invia tramite i propri agenti, connettori e applicazioni: metriche, log, tracce, controlli, eventi, inventario. Valuta i monitor, invia notifiche, redige spiegazioni e postmortem con il modello di intelligenza artificiale di S33D ed esegue, dopo l’approvazione del cliente, azioni remote consentite dalla configurazione dei suoi agenti. Il contenuto di ciascuna formula è descritto nella pagina [Prezzi](/it/pricing/) in vigore alla data della sottoscrizione.

Le funzionalità annunciate come «in preparazione» o «in arrivo» nella pagina Prezzi (SSO SAML, notifiche SMS) sono dovute solo una volta rese disponibili.

## 6. Prezzi

I prezzi sono indicati in euro **IVA esclusa**. Si aggiunge l’IVA francese all’aliquota applicabile (20%). Un cliente professionale stabilito in un altro Stato membro dell’Unione europea, il cui numero di partita IVA sia convalidato, viene fatturato senza IVA con il meccanismo dell’inversione contabile (reverse charge).

- **Découverte**: gratuita, senza metodo di pagamento. È limitata (numero di host e dispositivi, volume giornaliero di log e tracce, test sintetici, spiegazioni IA, pagine di stato, periodi di retention) come indicato nella pagina Prezzi. Ciò che supera un limite viene rifiutato e segnalato, mai fatturato.
- **Pro**: 2 € IVA esclusa per host al mese, senza impegno né minimo; 1,50 € IVA esclusa per host al mese con formula annuale (18 € IVA esclusa per host impegnato all’anno). Dispositivi di rete e risorse cloud, volume di log e tracce oltre la quota inclusa, retention estesa, esecuzioni sintetiche oltre i test inclusi e SMS sono fatturati come indicato nella pagina Prezzi.
- **Entreprise**: il prezzo Pro, più un canone di 250 € IVA esclusa al mese.
- **Sconti**: organizzazioni non profit, istituti di istruzione e ricerca: −50% sugli host Pro, con documentazione, applicato da S33D. Enti locali: prezzo Pro.

## 7. Calcolo dei consumi

- Un host, dispositivo o risorsa cloud viene contato per ogni ora in cui invia dati, sul periodo di fatturazione, non sul picco.
- Il volume di log e tracce è il volume ricevuto e memorizzato dal Servizio, in gigabyte decimali. I volumi inclusi (10 GB di log e 5 GB di tracce per host al mese) sono messi in comune a livello di workspace.
- I consumi del periodo sono visibili in qualsiasi momento in **Impostazioni › Formula e fatturazione**, con una stima della fattura. Fanno fede le registrazioni del Servizio.

## 8. Ordine e pagamento

La sottoscrizione avviene in **Impostazioni › Formula e fatturazione**. Il pagamento è gestito da **Stripe**, con carta o con i mezzi che Stripe offre nella pagina di pagamento; S33D non ha mai accesso ai dati bancari del cliente. La formula Entreprise può essere pagata tramite ordine d’acquisto o mandato amministrativo pubblico francese.

- **Mensile**: il periodo va dal 1º all’ultimo giorno del mese (UTC). I consumi del periodo sono fatturati alla sua fine e addebitati sul metodo di pagamento registrato.
- **Annuale**: il numero impegnato di host è pagato in anticipo per dodici mesi. Gli host oltre l’impegno sono fatturati ogni mese al prezzo mensile.
- Le fatture sono emesse da S33D e disponibili nel portale di pagamento (**Pagamento e fatture**).

In caso di mancato pagamento, Stripe lo ripresenta. Se tutti i tentativi falliscono, il workspace torna ai limiti di Découverte fino al pagamento; gli importi dovuti restano esigibili. Qualsiasi ritardo di pagamento di un cliente professionale comporta penali pari a tre volte il tasso d’interesse legale francese e l’indennità forfettaria di recupero di 40 € (articolo L.441-10 del Codice di commercio francese).

## 9. Durata, cambi di formula e disdetta

- La formula mensile è **senza impegno** e si rinnova ogni mese.
- La formula annuale impegna per dodici mesi il numero di host scelto.
- Il passaggio da Pro a Entreprise ha effetto immediato, con il canone fatturato in proporzione al mese in corso; il ritorno da Entreprise a Pro dà luogo a un accredito proporzionato.
- Il cliente disdice in qualsiasi momento con **Torna a Découverte**. L’abbonamento termina alla fine del periodo corrente, o alla fine dell’impegno annuale. I consumi del periodo restano dovuti; un periodo pagato in anticipo non è rimborsato, salvo quanto previsto dalla sezione 10.
- Dopo la disdetta, il workspace prosegue su Découverte, con i suoi limiti e i suoi periodi di retention.

## 10. Diritto di recesso del consumatore

Un cliente consumatore dispone di quattordici giorni dalla sottoscrizione di una formula a pagamento per recedere, senza fornire motivazioni, scrivendo a [contact@s33d.fr](mailto:contact@s33d.fr) (articoli L.221-18 e seguenti del Codice del consumo francese). Poiché il Servizio inizia alla sottoscrizione su richiesta del cliente, in caso di recesso il cliente paga l’importo corrispondente al Servizio fornito fino alla comunicazione della sua decisione (articolo L.221-25). Gli importi pagati in anticipo oltre tale importo sono rimborsati entro quattordici giorni.

## 11. Obblighi di S33D

S33D adotta mezzi ragionevoli per garantire disponibilità, sicurezza e riservatezza del Servizio, che ospita sulla propria infrastruttura in Francia. Il Servizio può essere interrotto per manutenzione, ove possibile fuori dall’orario lavorativo. Salvo diverso accordo nella formula Entreprise (supporto in francese con tempi di risposta garantiti, alle condizioni concordate con il cliente), S33D ha un’obbligazione di mezzi.

Le spiegazioni, i postmortem e le azioni proposte dall’intelligenza artificiale sono ausili decisionali: possono essere incompleti o inesatti e vanno verificati. Nessuna azione viene eseguita senza l’approvazione di un utente e il permesso della configurazione dell’agente interessato.

## 12. Obblighi del cliente

Il cliente:

- installa agenti e connette connettori solo su sistemi e account che ha il diritto di monitorare;
- sceglie i dati che invia e detiene i diritti necessari per trattarli; utilizza gli strumenti di filtraggio e mascheramento per escludere ciò che non desidera affidare al Servizio;
- non utilizza il Servizio per sondare o attaccare sistemi di terzi, né per alcun uso illecito;
- fa un uso ragionevole delle funzionalità annunciate come illimitate; un uso chiaramente anomalo (per esempio automatizzato per scopi estranei al monitoraggio) può essere limitato dopo aver informato il cliente;
- mantiene esatte le proprie informazioni di fatturazione.

S33D può sospendere un workspace il cui uso metta in pericolo il Servizio o terzi, dopo aver informato il proprietario salvo in caso di urgenza.

## 13. Dati del cliente

Il cliente resta proprietario dei propri dati. S33D li utilizza solo per fornire il Servizio e non li vende né li utilizza per altri scopi. Per i dati personali contenuti nei dati di monitoraggio, S33D agisce come **responsabile del trattamento** per conto del cliente, ai sensi dell’articolo 28 del GDPR:

- tratta questi dati solo su istruzione del cliente, espressa dalla sua configurazione e dal suo uso del Servizio;
- le persone che vi hanno accesso sono vincolate alla riservatezza;
- adotta le misure di sicurezza descritte nella [documentazione](/it/docs/security/);
- ricorre a un altro responsabile solo alle condizioni dell’[informativa sulla privacy](/it/privacy/), che li elenca;
- assiste il cliente nel rispondere alle richieste degli interessati e nell’adempiere ai suoi obblighi di sicurezza;
- notifica al cliente qualsiasi violazione di dati personali che lo riguardi senza ingiustificato ritardo dopo esserne venuto a conoscenza;
- al termine del Servizio, i dati vengono cancellati alla scadenza dei periodi di retention; il cliente può richiedere una cancellazione anticipata;
- mette a disposizione le informazioni necessarie a dimostrare il rispetto di questi obblighi.

La formula Entreprise include un contratto di trattamento dei dati (DPA) firmato che dettaglia questi impegni. Il trattamento dei dati personali da parte di S33D in qualità di titolare è descritto nell’[informativa sulla privacy](/it/privacy/).

## 14. Responsabilità

S33D non è responsabile dei danni indiretti (perdita di ricavi, di clienti o di dati non salvati altrove), né delle conseguenze di un avviso non emesso o di un’azione approvata dal cliente. Nei confronti di un cliente professionale, la responsabilità complessiva di S33D relativa al Servizio è limitata agli importi pagati dal cliente per il Servizio nei dodici mesi precedenti l’evento che l’ha originata. Tali limiti non si applicano in caso di colpa grave o dolo, per danni alla persona, né nei confronti di un consumatore oltre quanto consentito dalla legge.

## 15. Proprietà intellettuale

Il software HYPHA è distribuito con licenze AGPL v3 (server e interfaccia) e Apache 2.0 (agente). I marchi HYPHA e S33D, i testi e le immagini del sito restano di proprietà di S33D.

## 16. Reclami e mediazione

Qualsiasi reclamo va inviato in primo luogo a [contact@s33d.fr](mailto:contact@s33d.fr). In conformità all’articolo L.612-1 del Codice del consumo francese, un cliente consumatore può poi rivolgersi gratuitamente al mediatore del consumo designato da S33D, i cui estremi figurano nelle condizioni di vendita di [www.s33d.fr](https://www.s33d.fr/cgv), entro un anno dal suo reclamo scritto.

## 17. Modifiche alle Condizioni e ai prezzi

S33D può modificare le Condizioni e i prezzi. Qualsiasi modifica sfavorevole viene comunicata via email al proprietario del workspace almeno trenta giorni prima della sua entrata in vigore; il cliente può disdire prima di tale data senza costi diversi dai consumi già maturati. Gli impegni annuali in corso mantengono il loro prezzo fino alla scadenza.

## 18. Forza maggiore

Nessuna delle parti è responsabile di un inadempimento causato da un evento di forza maggiore ai sensi dell’articolo 1218 del Codice civile francese.

## 19. Legge applicabile e foro competente

Le Condizioni sono disciplinate dal diritto francese. In mancanza di un accordo amichevole e, se del caso, dopo il ricorso al mediatore, qualsiasi controversia con un cliente professionale è di competenza esclusiva del **Tribunale di commercio di Douai** (Tribunal de commerce de Douai). Un cliente consumatore può adire il tribunale del suo luogo di residenza o quello previsto dalla legge.
