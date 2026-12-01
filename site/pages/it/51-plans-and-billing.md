---
id: billing
path: /it/docs/plans-and-billing/
title: Formule, limiti e fatturazione
nav: Formule e fatturazione
section: Amministrare
order: 51
updated: 2026-11-19
description: Scegli e cambia una formula HYPHA, comprendi i limiti di Découverte, la fatturazione a consumo di Pro, l’impegno annuale, l’IVA, le fatture e il ritorno a Découverte.
lead: La pagina Impostazioni › Formula e fatturazione mostra la tua formula, i tuoi limiti, i tuoi consumi e la stima per il periodo. I prezzi sono nella pagina Prezzi.
---
{{video:7-formule-et-consommation}}

## Le formule in sintesi

| Formula | Per chi | Prezzo IVA esclusa |
|---|---|---|
| Libre | self-hosting, nessun limite | 0 € |
| Découverte | servizio ospitato, per provare o per una piccola flotta | 0 €, senza carta di credito |
| Pro | servizio ospitato, a consumo | 2 € per host al mese, 1,50 € con formula annuale |
| Entreprise | Pro con supporto garantito e contratto GDPR | Pro + 250 € al mese |

Ogni formula è descritta nella pagina [Prezzi](/it/pricing/) e le regole contrattuali nelle [condizioni di vendita](/it/terms/).

## La pagina Formula e fatturazione

**Impostazioni › Formula e fatturazione** mostra:

- la tua formula, lo stato dell’abbonamento, il periodo corrente, l’IVA applicata, la retention scelta;
- **Limiti e consumi**: host e dispositivi attivi nell’ultima ora, log e tracce ricevuti oggi, test eseguiti da S33D, pagine di stato, spiegazioni del mese;
- gli **host rifiutati** da un limite nelle ultime 24 ore;
- la **stima per il periodo corrente**, calcolata come la fattura e, su Découverte, quanto costerebbe Pro questo mese con i tuoi consumi.

Solo il **proprietario** del workspace sceglie la formula e gestisce la fatturazione.

## Quando si raggiunge un limite di Découverte

HYPHA non addebita mai in silenzio: un limite raggiunto rifiuta ciò che lo supera, lo segnala e non fattura nulla.

| Limite | Cosa succede |
|---|---|
| 5 host attivi | gli host già presenti mantengono il loro posto; un host in più viene rifiutato e i suoi dati non sono memorizzati. Un host silenzioso per un’ora libera il suo posto. |
| 10 dispositivi o risorse cloud | stessa regola |
| 500 MB di log e tracce al giorno | gli invii vengono rifiutati fino a mezzanotte UTC; le righe rifiutate sono contate |
| 10 test eseguiti da S33D, ogni 5 minuti al massimo | la creazione di un test in più viene rifiutata; un test eseguito dai tuoi agenti non è limitato |
| 30 spiegazioni IA al mese | di nuovo disponibili il 1º del mese |
| 1 pagina di stato | la creazione di una pagina in più viene rifiutata |

Un banner nell’interfaccia e il messaggio restituito all’agente indicano quale limite è raggiunto. L’agente scarta allora l’invio rifiutato senza memorizzarlo, per non riempire il suo buffer.

Retention su Découverte: log e tracce visibili per 3 giorni, metriche 1 giorno a piena risoluzione e 30 giorni a risoluzione di 5 minuti.

## Passare a Pro

1. **Impostazioni › Formula e fatturazione › Scegli Pro**.
2. Scegli la fatturazione mensile (nessun impegno) o annuale (un numero di host impegnati, pagati in anticipo).
3. Inserisci l’email di fatturazione, il paese e, per un’azienda, la ragione sociale e il numero di partita IVA UE.
4. Il pagamento avviene sulla pagina sicura di Stripe. La formula si attiva non appena Stripe conferma il pagamento.

## Come viene fatturato Pro

- **Host a consumo effettivo**, contati a ore, non sul picco: un host presente metà mese conta come mezzo host-mese.
- **Dispositivi di rete e risorse cloud**: 0,50 € IVA esclusa ciascuno al mese, contati anch’essi a ore.
- **Log e tracce**: 10 GB di log e 5 GB di tracce inclusi per host al mese, messi in comune a livello di workspace; oltre, 0,10 € IVA esclusa per GB ricevuto.
- **Retention estesa** (opzione): 30 giorni (+0,05 € IVA esclusa per GB ricevuto) o 90 giorni (+0,15 € IVA esclusa per GB ricevuto), per i log e le tracce ricevuti dal giorno della scelta.
- **Test eseguiti da S33D**: 50 test inclusi; oltre, 1 € IVA esclusa ogni 10.000 esecuzioni.
- Il periodo mensile va dal 1º all’ultimo giorno del mese. I consumi vengono inviati a Stripe ogni ora; la fattura del mese riporta il totale.
- **Annuale**: gli host impegnati sono pagati in anticipo (18 € IVA esclusa per host all’anno); le ore oltre l’impegno seguono il prezzo mensile.

## IVA e fatture

- I prezzi sono IVA esclusa. IVA francese al 20%.
- Un’azienda di un altro paese dell’Unione europea con un numero di partita IVA valido (verificato da Stripe tramite VIES): inversione contabile (reverse charge), indicata in calce alla fattura.
- Fatture e metodo di pagamento: il pulsante **Pagamento e fatture**, che apre il portale di Stripe.
- HYPHA non vede mai i tuoi dati bancari.

## Sconti

- Organizzazioni non profit, istruzione, ricerca: −50% sugli host Pro, su richiesta a S33D con documentazione; S33D applica lo sconto al tuo workspace.
- Enti locali: prezzo Pro, pagamento tramite mandato amministrativo pubblico francese possibile.

## Cambiare o interrompere

- **Passare a Entreprise**: si aggiunge il canone mensile di 250 € IVA esclusa, proporzionato al mese in corso. **Tornare a Pro** lo rimuove con un accredito proporzionato.
- **Tornare a Découverte**: l’abbonamento termina alla fine del periodo corrente (o dell’impegno annuale). I consumi del periodo vengono comunque fatturati, poi si applicano i limiti di Découverte.
