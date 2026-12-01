---
id: billing
path: /de/docs/plans-and-billing/
title: Tarife, Limits und Abrechnung
nav: Tarife und Abrechnung
section: Verwalten
order: 51
updated: 2026-11-19
description: Einen HYPHA-Tarif wählen und wechseln, die Limits von Découverte, die nutzungsbasierte Abrechnung von Pro, die jährliche Bindung, Umsatzsteuer, Rechnungen und die Rückkehr zu Découverte verstehen.
lead: Die Seite Einstellungen › Tarif und Abrechnung zeigt Ihren Tarif, Ihre Limits, Ihren Verbrauch und die Schätzung für den Zeitraum. Die Preise stehen auf der Seite Preise.
---
{{video:7-formule-et-consommation}}

## Tarife auf einen Blick

| Tarif | Für | Preis zzgl. MwSt. |
|---|---|---|
| Libre | Selbst-Hosting, ohne Limit | 0 € |
| Découverte | gehosteter Dienst, zum Ausprobieren oder für eine kleine Flotte | 0 €, ohne Kreditkarte |
| Pro | gehosteter Dienst, nutzungsbasiert | 2 € pro Host und Monat, 1,50 € im Jahrestarif |
| Entreprise | Pro mit garantiertem Support und einem DSGVO-Vertrag | Pro + 250 € pro Monat |

Jeder Tarif ist auf der Seite [Preise](/de/pricing/) im Einzelnen beschrieben, die vertraglichen Regeln in den [Verkaufsbedingungen](/de/terms/).

## Die Seite Tarif und Abrechnung

**Einstellungen › Tarif und Abrechnung** zeigt:

- Ihren Tarif, den Zustand des Abonnements, den laufenden Zeitraum, die angewendete Umsatzsteuer, die gewählte Aufbewahrung;
- **Limits und Verbrauch**: in der letzten Stunde aktive Hosts und Geräte, heute empfangene Logs und Traces, von S33D aus ausgeführte Tests, Statusseiten, Erklärungen dieses Monats;
- **abgewiesene Hosts** wegen eines Limits in den letzten 24 Stunden;
- die **Schätzung für den laufenden Zeitraum**, wie die Rechnung berechnet, und bei Découverte, was Pro in diesem Monat bei Ihrem Verbrauch kosten würde.

Nur der **Eigentümer** des Workspace wählt den Tarif und verwaltet die Abrechnung.

## Wenn ein Limit von Découverte erreicht ist

HYPHA berechnet nie stillschweigend: Ein erreichtes Limit weist ab, was darüber hinausgeht, meldet es und berechnet nichts.

| Limit | Was geschieht |
|---|---|
| 5 aktive Hosts | bereits vorhandene Hosts behalten ihren Platz; ein weiterer Host wird abgewiesen, und seine Daten werden nicht gespeichert. Ein Host, der eine Stunde lang schweigt, gibt seinen Platz frei. |
| 10 Geräte oder Cloud-Ressourcen | gleiche Regel |
| 500 MB Logs und Traces pro Tag | Sendungen werden bis Mitternacht UTC abgewiesen; abgewiesene Zeilen werden gezählt |
| 10 von S33D aus ausgeführte Tests, höchstens alle 5 Minuten | Das Anlegen eines weiteren Tests wird abgewiesen; ein von Ihren Agents ausgeführter Test ist nicht begrenzt |
| 30 KI-Erklärungen pro Monat | am 1. des Monats wieder verfügbar |
| 1 Statusseite | Das Anlegen einer weiteren Seite wird abgewiesen |

Ein Banner in der Oberfläche und die an den Agent zurückgegebene Meldung nennen, welches Limit erreicht ist. Der Agent verwirft dann die abgewiesene Sendung, ohne sie zu speichern, damit sein Puffer nicht volläuft.

Aufbewahrung bei Découverte: Logs und Traces 3 Tage sichtbar, Metriken 1 Tag in voller Auflösung und 30 Tage in 5-Minuten-Auflösung.

## Zu Pro wechseln

1. **Einstellungen › Tarif und Abrechnung › Pro wählen**.
2. Wählen Sie monatliche Abrechnung (ohne Bindung) oder jährliche Abrechnung (eine Anzahl gebundener Hosts, im Voraus bezahlt).
3. Geben Sie die Rechnungs-E-Mail, das Land und, für ein Unternehmen, den Firmennamen und die EU-Umsatzsteuer-Identifikationsnummer ein.
4. Die Zahlung erfolgt auf der sicheren Seite von Stripe. Der Tarif wird aktiv, sobald Stripe die Zahlung bestätigt.

## Wie Pro abgerechnet wird

- **Hosts nach tatsächlicher Nutzung**, stundenweise gezählt, nicht nach Spitzenwert: Ein Host, der einen halben Monat vorhanden ist, zählt als halber Host-Monat.
- **Netzwerkgeräte und Cloud-Ressourcen**: je 0,50 € zzgl. MwSt. pro Monat, ebenfalls stundenweise gezählt.
- **Logs und Traces**: 10 GB Logs und 5 GB Traces pro Host und Monat inbegriffen, im Workspace zusammengefasst; darüber hinaus 0,10 € zzgl. MwSt. pro empfangenem GB.
- **Verlängerte Aufbewahrung** (Option): 30 Tage (+0,05 € zzgl. MwSt. pro empfangenem GB) oder 90 Tage (+0,15 € zzgl. MwSt. pro empfangenem GB), für Logs und Traces, die ab dem Tag der Wahl empfangen werden.
- **Von S33D aus ausgeführte Tests**: 50 Tests inbegriffen; darüber hinaus 1 € zzgl. MwSt. pro 10.000 Ausführungen.
- Der monatliche Zeitraum läuft vom 1. bis zum letzten Tag des Monats. Der Verbrauch wird jede Stunde an Stripe gesendet; die Rechnung des Monats übernimmt die Summe.
- **Jährlich**: gebundene Hosts werden im Voraus bezahlt (18 € zzgl. MwSt. pro Host und Jahr); Stunden über die Bindung hinaus folgen dem Monatspreis.

## Umsatzsteuer und Rechnungen

- Preise verstehen sich zzgl. MwSt. Französische Umsatzsteuer zu 20 %.
- Ein Unternehmen in einem anderen Land der Europäischen Union mit gültiger USt-IdNr. (von Stripe über VIES geprüft): Steuerschuldnerschaft des Leistungsempfängers (Reverse Charge), am Ende der Rechnung vermerkt.
- Rechnungen und Zahlungsmittel: die Schaltfläche **Zahlung und Rechnungen**, die das Portal von Stripe öffnet.
- HYPHA sieht nie Ihre Bankdaten.

## Rabatte

- Gemeinnützige Organisationen, Bildung, Forschung: −50 % auf Pro-Hosts, auf Anfrage bei S33D mit Nachweis; S33D wendet den Rabatt auf Ihren Workspace an.
- Gebietskörperschaften: Pro-Preis, Zahlung per französischer öffentlicher Verwaltungsanweisung möglich.

## Wechseln oder beenden

- **Zu Entreprise wechseln**: Die monatliche Gebühr von 250 € zzgl. MwSt. kommt hinzu, anteilig für den laufenden Monat. **Zurück zu Pro** entfernt sie mit anteiliger Gutschrift.
- **Zurück zu Découverte**: Das Abonnement endet am Ende des laufenden Zeitraums (oder der jährlichen Bindung). Der Verbrauch des Zeitraums wird weiterhin abgerechnet, danach gelten die Limits von Découverte.
