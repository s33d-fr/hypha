---
id: slos
path: /it/docs/slos/
title: Service level objective (SLO)
nav: SLO
section: Avvisare e agire
order: 44
updated: 2026-11-19
description: Definisci gli SLO in HYPHA, a partire da un monitor o da due query di metrica, e segui l’error budget e il burn rate.
lead: Un obiettivo numerico, un error budget e un avviso quando si consuma troppo in fretta.
---
## Due modi di misurare

- **Da un monitor**: la quota di tempo in cui era OK. Un avvertimento o l’assenza di dati contano come OK, un allarme come negativo. Il tempo precedente alla creazione del monitor non viene contato.
- **Da due query**: il rapporto tra «buone» e «totali», per esempio richieste senza errori su tutte le richieste. Senza richieste sulla finestra, lo SLI è 100%.

Impostazioni: obiettivo (per esempio 99,9%), soglia di avvertimento facoltativa, finestra di 7, 30 o 90 giorni.

## Cosa calcola HYPHA

- **SLI**: il valore misurato sulla finestra.
- **Error budget residuo**: (SLI − obiettivo) ÷ (100 − obiettivo), in percentuale.
- **Burn rate** su 1 ora e 6 ore: 1 significa che il budget si esaurisce esattamente alla fine della finestra.
- **Stato**: buono, avvertimento, obiettivo mancato.

La pagina di uno SLO traccia lo SLI cumulativo con la linea dell’obiettivo. Il widget di dashboard `slo` e il report «SLO» riutilizzano questi valori.

## Avvisi

Un monitor `slo` genera un avviso quando il budget residuo scende sotto una soglia, o quando il burn rate supera una soglia su 1 h o 6 h. Uno SLO può anche essere un componente di una [pagina di stato](/it/docs/status-pages/): un obiettivo mancato vi compare come «disservizio parziale».
