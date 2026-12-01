---
id: terms
kind: page
path: /de/terms/
title: Verkaufsbedingungen von HYPHA
updated: 2026-11-19
description: "Allgemeine Verkaufsbedingungen des von S33D gehosteten Dienstes HYPHA: Tarife Découverte, Pro und Entreprise, Preise, nutzungsbasierte Abrechnung, Zahlung, Kündigung, Daten, Haftung."
lead: Diese Bedingungen regeln die Nutzung des von S33D auf hypha.s33d.fr gehosteten Dienstes HYPHA. Fassung vom 19. November 2026. Diese deutsche Übersetzung dient der Information; maßgeblich ist die französische Fassung.
---
> Diese Übersetzung dient Ihrer Information. Rechtsverbindlich ist allein die französische Fassung.

## 1. Gegenstand

Diese allgemeinen Verkaufsbedingungen („Bedingungen“) regeln die Bereitstellung des von S33D gehosteten und unter hypha.s33d.fr verfügbaren Monitoring-Dienstes **HYPHA** (der „Dienst“) in den Tarifen **Découverte**, **Pro** und **Entreprise**. Das Anlegen eines Workspace oder das Abonnieren eines Tarifs bedeutet die Annahme der geltenden Bedingungen.

Der Tarif **Libre** (die vom Kunden auf seinen eigenen Servern installierte Software) ist kein von S33D erbrachter Dienst: Er unterliegt den Softwarelizenzen, AGPL v3 für Server und Oberfläche, Apache 2.0 für den Agent, und nicht diesen Bedingungen.

## 2. Anbieter

Der Dienst wird von **S33D** erbracht, einer französischen SARL mit einem Stammkapital von 1.000 €, eingetragen im Handels- und Gesellschaftsregister von Douai unter der Nummer 131 908 329, USt-IdNr. der EU FR16131908329, mit Sitz in 6 Résidence Beauséjour, 59310 Faumont, Frankreich. Kontakt: [contact@s33d.fr](mailto:contact@s33d.fr). Siehe das [Impressum](/de/legal-notice/).

## 3. Kunden

Der Dienst richtet sich an Unternehmen, gemeinnützige Organisationen, Bildungs- und Forschungseinrichtungen, Gebietskörperschaften und Privatpersonen. Die besonderen Bestimmungen für Verbraucher (Abschnitte 10 und 16) gelten nur für einen Kunden, der außerhalb jeder beruflichen Tätigkeit handelt.

## 4. Konto und Workspace

Der Zugang erfolgt über ein S33D-Konto. Die erste Anmeldung legt einen **Workspace** im Tarif Découverte an, dessen Benutzer sein **Eigentümer** ist. Nur der Eigentümer wählt den Tarif und verwaltet die Abrechnung; der Eigentümer haftet für die Mitglieder, die er einlädt. Der Kunde hält seine Zugangsdaten und Schlüssel vertraulich und widerruft jeden kompromittierten Schlüssel.

## 5. Beschreibung des Dienstes

Der Dienst erfasst, speichert und zeigt die Monitoring-Daten an, die der Kunde über seine Agents, Konnektoren und Anwendungen sendet: Metriken, Logs, Traces, Prüfungen, Ereignisse, Inventar. Er wertet Monitore aus, sendet Benachrichtigungen, schreibt Erklärungen und Postmortems mit dem Modell für künstliche Intelligenz von S33D und führt nach Freigabe durch den Kunden Remote-Aktionen aus, die die Konfiguration seiner Agents erlaubt. Der Inhalt jedes Tarifs ist auf der am Tag des Abonnements geltenden Seite [Preise](/de/pricing/) beschrieben.

Als „in Vorbereitung“ oder „in Kürze“ auf der Seite Preise angekündigte Funktionen (SAML-SSO, SMS-Benachrichtigungen) werden erst geschuldet, wenn sie bereitgestellt sind.

## 6. Preise

Preise werden in Euro **zuzüglich Umsatzsteuer** angegeben. Die französische Umsatzsteuer zum geltenden Satz (20 %) kommt hinzu. Einem gewerblichen Kunden, der in einem anderen Mitgliedstaat der Europäischen Union niedergelassen ist und dessen USt-IdNr. bestätigt ist, wird nach dem Mechanismus der Steuerschuldnerschaft des Leistungsempfängers (Reverse Charge) ohne Umsatzsteuer in Rechnung gestellt.

- **Découverte**: kostenlos, ohne Zahlungsmittel. Er ist begrenzt (Anzahl der Hosts und Geräte, Tagesvolumen von Logs und Traces, Synthetic-Tests, KI-Erklärungen, Statusseiten, Aufbewahrungsfristen), wie auf der Seite Preise angegeben. Was ein Limit überschreitet, wird abgewiesen und gemeldet, nie abgerechnet.
- **Pro**: 2 € zzgl. MwSt. pro Host und Monat, ohne Bindung oder Mindestmenge; 1,50 € zzgl. MwSt. pro Host und Monat im Jahrestarif (18 € zzgl. MwSt. pro gebundenem Host und Jahr). Netzwerkgeräte und Cloud-Ressourcen, Log- und Trace-Volumen über das Inbegriffene hinaus, verlängerte Aufbewahrung, Synthetic-Ausführungen über die inbegriffenen Tests hinaus und SMS werden wie auf der Seite Preise angegeben abgerechnet.
- **Entreprise**: der Pro-Preis zuzüglich einer Gebühr von 250 € zzgl. MwSt. pro Monat.
- **Rabatte**: gemeinnützige Organisationen, Bildungs- und Forschungseinrichtungen: −50 % auf Pro-Hosts, mit Nachweis, von S33D angewendet. Gebietskörperschaften: Pro-Preis.

## 7. Berechnung der Nutzung

- Ein Host, ein Gerät oder eine Cloud-Ressource wird für jede Stunde gezählt, in der sie Daten sendet, über den Abrechnungszeitraum, nicht nach Spitzenwert.
- Das Log- und Trace-Volumen ist das vom Dienst empfangene und gespeicherte Volumen, in dezimalen Gigabyte. Inbegriffene Volumen (10 GB Logs und 5 GB Traces pro Host und Monat) werden im Workspace zusammengefasst.
- Die Nutzung des Zeitraums ist jederzeit unter **Einstellungen › Tarif und Abrechnung** mit einer Schätzung der Rechnung einsehbar. Maßgeblich sind die Aufzeichnungen des Dienstes.

## 8. Bestellung und Zahlung

Das Abonnement erfolgt unter **Einstellungen › Tarif und Abrechnung**. Die Zahlung wird von **Stripe** abgewickelt, per Karte oder mit den Mitteln, die Stripe auf der Zahlungsseite anbietet; S33D hat nie Zugriff auf die Bankdaten des Kunden. Der Tarif Entreprise kann per Bestellung oder französischer öffentlicher Verwaltungsanweisung bezahlt werden.

- **Monatlich**: Der Zeitraum läuft vom 1. bis zum letzten Tag des Monats (UTC). Die Nutzung des Zeitraums wird an seinem Ende abgerechnet und dem hinterlegten Zahlungsmittel belastet.
- **Jährlich**: Die gebundene Anzahl Hosts wird für zwölf Monate im Voraus bezahlt. Hosts über die Bindung hinaus werden jeden Monat zum Monatspreis abgerechnet.
- Rechnungen werden von S33D ausgestellt und stehen im Zahlungsportal (**Zahlung und Rechnungen**) bereit.

Schlägt eine Zahlung fehl, legt Stripe sie erneut vor. Schlägt jeder Versuch fehl, kehrt der Workspace bis zur Zahlung zu den Limits von Découverte zurück; fällige Beträge bleiben zahlbar. Jeder Zahlungsverzug eines gewerblichen Kunden löst Verzugszinsen in Höhe des Dreifachen des französischen gesetzlichen Zinssatzes sowie die Beitreibungspauschale von 40 € aus (Artikel L.441-10 des französischen Handelsgesetzbuchs).

## 9. Laufzeit, Tarifwechsel und Kündigung

- Der Monatstarif ist **ohne Bindung** und verlängert sich jeden Monat.
- Der Jahrestarif bindet die gewählte Anzahl Hosts für zwölf Monate.
- Der Wechsel von Pro zu Entreprise wirkt sofort, wobei die Gebühr anteilig für den laufenden Monat berechnet wird; die Rückkehr von Entreprise zu Pro ergibt eine anteilige Gutschrift.
- Der Kunde kündigt jederzeit mit **Zurück zu Découverte**. Das Abonnement endet am Ende des laufenden Zeitraums oder am Ende der jährlichen Bindung. Die Nutzung des Zeitraums bleibt geschuldet; ein im Voraus bezahlter Zeitraum wird nicht erstattet, außer nach Abschnitt 10.
- Nach der Kündigung läuft der Workspace mit seinen Limits und Aufbewahrungsfristen bei Découverte weiter.

## 10. Widerrufsrecht des Verbrauchers

Ein Verbraucher hat ab dem Abonnement eines kostenpflichtigen Tarifs vierzehn Tage Zeit, ohne Angabe von Gründen zu widerrufen, indem er an [contact@s33d.fr](mailto:contact@s33d.fr) schreibt (Artikel L.221-18 ff. des französischen Verbrauchergesetzbuchs). Da der Dienst auf Wunsch des Kunden mit dem Abonnement beginnt, zahlt der Kunde im Falle des Widerrufs den Betrag, der dem bis zur Mitteilung seiner Entscheidung erbrachten Dienst entspricht (Artikel L.221-25). Darüber hinaus im Voraus gezahlte Beträge werden innerhalb von vierzehn Tagen erstattet.

## 11. Pflichten von S33D

S33D setzt angemessene Mittel ein, um die Verfügbarkeit, Sicherheit und Vertraulichkeit des Dienstes zu gewährleisten, den es auf seiner eigenen Infrastruktur in Frankreich hostet. Der Dienst kann für Wartungsarbeiten unterbrochen werden, wenn möglich außerhalb der Geschäftszeiten. Sofern im Tarif Entreprise nichts anderes vereinbart ist (Support auf Französisch mit garantierten Reaktionszeiten, zu den mit dem Kunden vereinbarten Bedingungen), hat S33D eine Mittelverpflichtung.

Erklärungen, Postmortems und von künstlicher Intelligenz vorgeschlagene Aktionen sind Entscheidungshilfen: Sie können unvollständig oder ungenau sein und müssen überprüft werden. Keine Aktion wird ohne Freigabe eines Benutzers und ohne Erlaubnis der Konfiguration des betreffenden Agents ausgeführt.

## 12. Pflichten des Kunden

Der Kunde:

- installiert Agents und verbindet Konnektoren nur auf Systemen und Konten, die zu überwachen er berechtigt ist;
- wählt die Daten, die er sendet, und besitzt die für ihre Verarbeitung erforderlichen Rechte; er nutzt die Filter- und Maskierungswerkzeuge, um fernzuhalten, was er dem Dienst nicht anvertrauen möchte;
- nutzt den Dienst nicht, um Systeme Dritter auszuforschen oder anzugreifen, und nicht für eine rechtswidrige Nutzung;
- nutzt als unbegrenzt angekündigte Funktionen in angemessener Weise; eine eindeutig abnormale Nutzung (zum Beispiel automatisiert zu Zwecken, die mit Monitoring nichts zu tun haben) kann nach Unterrichtung des Kunden begrenzt werden;
- hält seine Rechnungsangaben richtig.

S33D kann einen Workspace sperren, dessen Nutzung den Dienst oder Dritte gefährdet, nach Unterrichtung des Eigentümers, außer in dringenden Fällen.

## 13. Kundendaten

Der Kunde bleibt Eigentümer seiner Daten. S33D verwendet sie nur zur Erbringung des Dienstes und verkauft sie weder noch nutzt es sie zu anderen Zwecken. Für die in Monitoring-Daten enthaltenen personenbezogenen Daten handelt S33D als **Auftragsverarbeiter** des Kunden im Sinne von Artikel 28 der DSGVO:

- Es verarbeitet diese Daten nur auf Weisung des Kunden, die durch dessen Konfiguration und Nutzung des Dienstes zum Ausdruck kommt;
- die Personen, die Zugang zu ihnen haben, sind zur Vertraulichkeit verpflichtet;
- es setzt die in der [Dokumentation](/de/docs/security/) beschriebenen Sicherheitsmaßnahmen um;
- es nimmt einen weiteren Auftragsverarbeiter nur unter den Bedingungen der [Datenschutzerklärung](/de/privacy/) in Anspruch, die ihn aufführt;
- es unterstützt den Kunden bei der Beantwortung von Anfragen betroffener Personen und bei der Erfüllung seiner Sicherheitspflichten;
- es benachrichtigt den Kunden unverzüglich nach Kenntnisnahme von jeder ihn betreffenden Verletzung des Schutzes personenbezogener Daten;
- nach Ende des Dienstes werden die Daten mit Ablauf der Aufbewahrungsfristen gelöscht; der Kunde kann eine frühere Löschung verlangen;
- es stellt die Informationen bereit, die zum Nachweis der Einhaltung dieser Pflichten erforderlich sind.

Der Tarif Entreprise enthält einen unterzeichneten Auftragsverarbeitungsvertrag (AVV), der diese Zusagen im Einzelnen ausführt. Die Verarbeitung personenbezogener Daten durch S33D als Verantwortlicher ist in der [Datenschutzerklärung](/de/privacy/) beschrieben.

## 14. Haftung

S33D haftet nicht für mittelbare Schäden (entgangene Einnahmen, Kunden oder anderswo nicht gesicherte Daten) und nicht für die Folgen eines nicht ausgesprochenen Alarms oder einer vom Kunden freigegebenen Aktion. Gegenüber einem gewerblichen Kunden ist die Gesamthaftung von S33D aus dem Dienst auf die Beträge begrenzt, die der Kunde in den zwölf Monaten vor dem auslösenden Ereignis für den Dienst gezahlt hat. Diese Grenzen gelten nicht bei grober Fahrlässigkeit oder Vorsatz, bei Personenschäden und gegenüber einem Verbraucher über das hinaus, was das Gesetz erlaubt.

## 15. Geistiges Eigentum

Die HYPHA-Software wird unter den Lizenzen AGPL v3 (Server und Oberfläche) und Apache 2.0 (Agent) vertrieben. Die Marken HYPHA und S33D sowie die Texte und Bilder der Website bleiben Eigentum von S33D.

## 16. Beschwerden und Mediation

Jede Beschwerde ist zunächst an [contact@s33d.fr](mailto:contact@s33d.fr) zu richten. Gemäß Artikel L.612-1 des französischen Verbrauchergesetzbuchs kann ein Verbraucher die Angelegenheit danach innerhalb eines Jahres nach seiner schriftlichen Beschwerde kostenlos an den von S33D benannten Verbrauchermediator verweisen, dessen Angaben in den Verkaufsbedingungen von [www.s33d.fr](https://www.s33d.fr/cgv) stehen.

## 17. Änderungen der Bedingungen und Preise

S33D kann die Bedingungen und Preise ändern. Jede nachteilige Änderung wird dem Eigentümer des Workspace mindestens dreißig Tage vor ihrem Inkrafttreten per E-Mail angekündigt; der Kunde kann vor diesem Datum ohne weitere Kosten als die bereits angefallene Nutzung kündigen. Laufende Jahresbindungen behalten ihren Preis bis zu ihrem Ende.

## 18. Höhere Gewalt

Keine Partei haftet für einen Ausfall, der durch ein Ereignis höherer Gewalt im Sinne von Artikel 1218 des französischen Code civil verursacht wurde.

## 19. Anwendbares Recht und Gerichtsstand

Die Bedingungen unterliegen französischem Recht. Mangels gütlicher Einigung und gegebenenfalls nach Anrufung des Mediators fällt jede Streitigkeit mit einem gewerblichen Kunden in die ausschließliche Zuständigkeit des **Handelsgerichts Douai** (Tribunal de commerce de Douai). Ein Verbraucher kann das Gericht seines Wohnorts oder das gesetzlich vorgesehene Gericht anrufen.
