---
id: faq
kind: page
path: /de/faq/
title: Häufig gestellte Fragen zu HYPHA
updated: 2026-11-19
description: "Antworten auf häufige Fragen zu HYPHA: Preis, Tarife, Datenhosting, Agent, Sicherheit, KI, Selbst-Hosting, Kündigung."
lead: Kurze Antworten auf die Fragen, die uns am häufigsten gestellt werden. Die Dokumentation enthält die Einzelheiten.
---
## Das Produkt

### Was ist HYPHA?

HYPHA ist die Monitoring-Plattform von S33D: Servermetriken, Logs, Traces, Netzwerk, Clouds, Alarme und Statusseiten an einem Ort. Es nennt Ihnen die wahrscheinliche Ursache einer Störung samt Belegen in Ihrer Sprache und schlägt dann die Reparatur vor, die Sie mit einem Klick freigeben.

### Was kann es überwachen?

Linux- und Windows-Server, Docker-Container, Kubernetes-Cluster, Datenbanken (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server …), Web- und Mailserver, Switches, NAS, Drucker und USVs über SNMP, Konten bei AWS, Azure, Google Cloud, OVHcloud und Scaleway, die Hypervisoren vSphere, Proxmox, Hyper-V und KVM, Websites und APIs über Synthetic-Tests sowie Ihre Anwendungen über OpenTelemetry.

### Ersetzt HYPHA unsere bisherigen Werkzeuge?

HYPHA deckt Infrastruktur-Monitoring, Logs, Traces, Synthetic-Tests, Alarme, Incidents und Statusseiten ab. Seine Metriknamen folgen den Konventionen von Datadog, und es empfängt OpenTelemetry und StatsD: Ihre Dashboards und instrumentierten Anwendungen finden schnell ihren Weg.

### In welchen Sprachen?

Die Oberfläche, die Dokumentation und die Störungserklärungen gibt es auf Französisch und Englisch.

## Preise und Tarife

### Ist HYPHA kostenlos?

Ja, auf zwei Arten: der Tarif **Libre** (die Software auf Ihrem Server, ohne Limits) und der Tarif **Découverte** (von S33D gehostet, 5 Hosts, ohne Kreditkarte). Der Tarif **Pro** kostet 2 € zzgl. MwSt. pro Host und Monat oder 1,50 € im Jahrestarif. Siehe [Preise](/de/pricing/).

### Wie werden Hosts gezählt?

Nach tatsächlicher Nutzung, stundenweise, über den Monat, nicht nach Spitzenwert. Ein Server, der zehn von dreißig Tagen läuft, zählt als ein Drittel Host-Monat. Ein SNMP-Gerät oder eine von einem Konnektor gelesene Cloud-Ressource kostet bei Pro 0,50 € zzgl. MwSt. pro Monat.

### Was geschieht, wenn ich ein Limit von Découverte erreiche?

Was darüber hinausgeht, wird abgewiesen, und die Oberfläche sagt es Ihnen: Ein sechster Host wird nicht gespeichert, Logs über 500 MB hinaus werden bis Mitternacht UTC abgewiesen, Erklärungen stehen am 1. des Monats wieder zur Verfügung. Ohne Wechsel zu einem kostenpflichtigen Tarif wird nie etwas berechnet.

### Gibt es eine Bindung?

Nicht im Monatstarif: Sie hören auf, wann Sie wollen, das Abonnement läuft bis zum Ende des laufenden Monats. Der Jahrestarif bindet eine Anzahl Hosts für ein Jahr, im Voraus bezahlt, im Gegenzug für 25 % Rabatt.

### Verstehen sich die Preise mit oder ohne Umsatzsteuer?

Ohne. Die französische Umsatzsteuer von 20 % kommt hinzu; für ein Unternehmen in einem anderen Land der Europäischen Union mit gültiger USt-IdNr. gilt die Steuerschuldnerschaft des Leistungsempfängers (Reverse Charge).

### Gibt es Rabatte?

Ja: −50 % auf Pro für gemeinnützige Organisationen, Bildung und Forschung, mit Nachweis. Gebietskörperschaften zahlen den Pro-Preis und können per französischer öffentlicher Verwaltungsanweisung zahlen.

### Wie bezahle ich?

Per Karte, auf der sicheren Seite von Stripe. S33D sieht nie Ihre Bankdaten. Der Tarif Entreprise akzeptiert Bestellungen und französische öffentliche Verwaltungsanweisungen.

## Daten und Sicherheit

### Wo werden meine Daten gehostet?

Auf der eigenen Infrastruktur von S33D, in Frankreich. KI-Erklärungen werden auf den Servern von S33D geschrieben: Nichts geht an einen KI-Anbieter. Beim Selbst-Hosting verlässt nichts Ihren Server.

### Wie lange werden meine Daten aufbewahrt?

Das hängt vom Tarif ab: bei Découverte Logs und Traces 3 Tage, Metriken 30 Tage; bei Pro Logs und Traces 15 Tage (30 oder 90 Tage als Option), Metriken bis zu 15 Monate in Stundenauflösung. Siehe die [Datenschutzerklärung](/de/privacy/).

### Ist der Agent sicher?

Er öffnet keinen Port: Er sendet seine Daten über HTTPS und fragt den Server selbst ab. Seine Updates sind signiert und geprüft. Konnektoren verwenden schreibgeschützte Konten. Reparaturen sind standardmäßig aus und lassen, wenn sie an sind, nur benannte Aktionen zu, die Sie erlauben. Siehe [Sicherheit](/de/docs/security/).

### Können wir vermeiden, sensible Daten zu senden?

Ja. Die Maskierungsregel `secrets` entfernt standardmäßig Tokens, Passwörter und Schlüssel aus Logs, bevor sie geschrieben werden. Weitere Regeln (Karten, IBANs, E-Mails, Telefonnummern, IP-Adressen, Sozialversicherungsnummern) lassen sich mit einem Klick einschalten. Ausschlussfilter verwerfen ganze Zeilen, und dem Agent kann gesagt werden, bestimmte Zeilen nie zu senden.

### Müssen wir Administratorzugriff auf unsere Clouds geben?

Nein. Jeder Konnektor verlangt die kleinste Leseberechtigung: Rolle Reader bei Azure, `compute.viewer` bei Google, einige `Describe`-Aktionen bei AWS, `GET`-Anfragen bei OVHcloud.

## KI und Reparatur

### Wie funktioniert die Störungserklärung?

Bei einem Alarm, einem Host, einer Logzeile oder einem Trace sammelt HYPHA Logs, Metriken, Prüfungen, Ereignisse und Prozesse, danach beschreibt das Modell von S33D, was geschieht, die wahrscheinliche Ursache samt Belegen, die Behebung und wie sich dem vorbeugen lässt. Rechnen Sie mit 5 bis 30 Sekunden.

### Handelt die KI von selbst auf meinen Servern?

Nein. Sie schlägt eine benannte Aktion vor (zum Beispiel einen Dienst neu starten). Ein Mensch gibt sie mit einem Klick frei, und der Agent führt sie nur aus, wenn die Konfiguration des Hosts es erlaubt.

## Installation

### Wie installiere ich den Agent?

Ein Befehl unter Linux oder Windows, angegeben unter **Einstellungen › Agent installieren**. Es gibt außerdem `.deb`- und `.rpm`-Pakete und ein Docker-Image. Siehe [Erste Schritte](/de/docs/getting-started/).

### Bremst der Agent meine Server aus?

Er zielt auf weniger als ein Prozent eines Kerns und weniger als 60 MB Speicher, läuft mit niedriger Priorität, und systemd begrenzt ihn für den Fall eines Ausreißers.

### Können wir HYPHA selbst hosten?

Ja, mit Docker Compose: Das ist der Tarif Libre, kostenlos und ohne Limits. Siehe [Selbst hosten](/de/docs/self-hosting/).

## Konto

### Wie höre ich auf?

Kehren Sie unter **Einstellungen › Tarif und Abrechnung** zu Découverte zurück: Das Abonnement endet am Ende des Zeitraums. Um Ihr Konto und Ihre Daten zu löschen, schreiben Sie an [contact@s33d.fr](mailto:contact@s33d.fr).

### An wen wende ich mich?

An S33D, unter [contact@s33d.fr](mailto:contact@s33d.fr).
