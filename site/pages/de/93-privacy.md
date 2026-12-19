---
id: privacy
kind: page
path: /de/privacy/
title: Datenschutzerklärung von HYPHA
updated: 2026-12-19
description: "Wie S33D personenbezogene Daten im Dienst HYPHA verarbeitet: Konto- und Abrechnungsdaten, Monitoring-Daten der Kunden, Aufbewahrungsfristen, Auftragsverarbeiter, Hosting in Frankreich, Rechte betroffener Personen."
lead: HYPHA wird von S33D auf seiner eigenen Infrastruktur in Frankreich gehostet. Diese Seite sagt, welche Daten wir verarbeiten, warum, wie lange, mit wem und wie Sie Ihre Rechte ausüben. Fassung vom 17. Dezember 2026. Diese deutsche Übersetzung dient der Information; maßgeblich ist die französische Fassung.
---
> Diese Übersetzung dient Ihrer Information. Rechtsverbindlich ist allein die französische Fassung.

## 1. Wer Ihre Daten verarbeitet

**S33D**, eine französische SARL mit einem Stammkapital von 1.000 €, Handels- und Gesellschaftsregister Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Frankreich. Kontakt für jede Frage zu Ihren Daten: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D handelt in zwei Eigenschaften:

| Daten | Rolle von S33D |
|---|---|
| Konten, Mitglieder, Abrechnung, Support, Sicherheit und Messung der Website und der Oberfläche | **Verantwortlicher** |
| Von Kunden gesendete Monitoring-Daten (Metriken, Logs, Traces, Inventar, Ereignisse) | **Auftragsverarbeiter** des Kunden, der Verantwortlicher ist |

Beim Selbst-Hosting (Tarif Libre) erhält S33D keine Daten: Alles bleibt auf dem Server des Kunden.

## 2. Daten, für die S33D Verantwortlicher ist

| Daten | Zweck | Rechtsgrundlage | Aufbewahrung |
|---|---|---|---|
| Konto: Kennung, E-Mail-Adresse, Name, Datum der letzten Anmeldung | Zugang anlegen und absichern, mit Workspaces verknüpfen | Vertragserfüllung | solange das Konto besteht; Löschung auf Anfrage, oder innerhalb von 25 Stunden nach Löschung Ihres S33D-Kontos |
| Workspaces: Mitgliedschaft, Rolle, Einladungen | Rechte innerhalb eines Workspace verwalten | Vertragserfüllung | solange der Workspace besteht; Ihre Mitgliedschaft endet mit Ihrem Konto |
| Sitzung: Cookie `hypha_session`, IP-Adresse und Browser der Sitzung | Sie angemeldet halten | Vertragserfüllung | 7 Tage |
| Sitzung der iOS- und Android-Apps: Anmelde-Token im Schlüsselbund (iOS) oder im verschlüsselten Speicher (Android) des Geräts, IP-Adresse und App-Version | die App angemeldet halten | Vertragserfüllung | 90 Tage, verlängert, solange die App genutzt wird; bei der Abmeldung gelöscht |
| Benachrichtigungen auf dem Gerät: Geräte-Token (App) oder Abonnement-Adresse (Browser), Schlüssel zur Verschlüsselung der Benachrichtigungen, Sprache | die von Ihnen gewählten Alarme senden | Vertragserfüllung | solange die Benachrichtigungen aktiviert bleiben; gelöscht, sobald Apple, Google oder der Browser-Hersteller das Gerät als nicht mehr vorhanden meldet |
| Audit-Log: Urheber, Aktion, Objekt, Datum, IP-Adresse, Browser | Sicherheit, Nachweis von Änderungen | berechtigtes Interesse | 13 Monate; Ihre Einträge verlieren beim Löschen Ihres Kontos Ihren Namen, Ihre IP-Adresse und Ihren Browser |
| Abrechnung: Firmenname, Rechnungs-E-Mail, Land, USt-IdNr., Abonnement, Nutzung, Rechnungen | kostenpflichtige Tarife abrechnen | Vertragserfüllung, rechtliche Verpflichtung | 10 Jahre für Buchhaltungsunterlagen |
| Austausch mit dem Support | Anfragen beantworten | Vertragserfüllung, berechtigtes Interesse | 3 Jahre nach dem letzten Austausch |
| Technische Server-Logs: IP-Adresse, Datum, angeforderte Seite, Browser | Sicherheit und ordnungsgemäßer Betrieb des Dienstes | berechtigtes Interesse, rechtliche Verpflichtung | höchstens 1 Jahr |
| Messung der Oberfläche: Seitenaufrufe, Ladezeiten, JavaScript-Fehler, ohne Adressparameter | Langsamkeit und Fehler der Oberfläche beheben | berechtigtes Interesse | 30 Tage |
| Messung der iOS- und Android-App, nach Ihrer Einwilligung: geöffnete Bildschirme, Gesten, Fehler und Abstürze, Aufrufe an hypha.s33d.fr (Adresse ohne Parameter, Status, Dauer), Ihre Kontonummer, Gerätemodell und Systemversion | Probleme der App beheben | Einwilligung, jederzeit in den Einstellungen der App widerrufbar | 30 Tage |

Das S33D-Konto dient zur Anmeldung bei mehreren S33D-Diensten. Wenn Sie sich für die Anmeldung mit Google, Microsoft, Apple, Facebook oder GitHub entscheiden, erhält S33D von diesem Anbieter nur Ihre Kennung, Ihre verifizierte E-Mail-Adresse und Ihren Namen; es hat nie Zugriff auf Ihr Passwort.

S33D verkauft keine Daten und nutzt sie nicht für Werbung.

## 3. Monitoring-Daten

Die Daten, die der Kunde an den Dienst sendet, können personenbezogene Daten enthalten: Benutzernamen oder IP-Adressen in Logs, E-Mail-Adressen, Maschinennamen, Trace-Attribute, Adressen von Seiten, die Besucher einer von RUM verfolgten Website aufgerufen haben. Für diese Daten gilt:

- der **Kunde ist Verantwortlicher**: Er wählt, was er sendet, informiert die betroffenen Personen und beantwortet deren Anfragen;
- **S33D ist Auftragsverarbeiter**: Es verarbeitet diese Daten nur zur Erbringung des Dienstes, nach der Konfiguration des Kunden, gemäß Abschnitt 13 der [Verkaufsbedingungen](/de/terms/); der Tarif Entreprise enthält einen unterzeichneten Auftragsverarbeitungsvertrag;
- Erklärungen und Postmortems werden vom KI-Modell von S33D auf dessen eigenen Servern in Frankreich geschrieben. An das Modell gesendete Daten gehen an keinen KI-Anbieter und werden nicht zum Training eines Modells verwendet;
- der Kunde hat Werkzeuge, um zu begrenzen, was er sendet: Maskierung beim Eintreffen (Regel `secrets` standardmäßig an; Karten, IBANs, E-Mails, Telefonnummern, öffentliche IP-Adressen, Sozialversicherungsnummern nach Wahl), Ausschlussfilter, vom Agent vor jedem Senden verworfene Zeilen.

### Aufbewahrungsfristen

Die Dauer der Sichtbarkeit hängt vom Tarif ab; die Daten werden danach beim regelmäßigen Bereinigungslauf der Datenbank gelöscht, in der letzten Spalte angegeben.

| Daten | Découverte | Pro und Entreprise | Spätestens gelöscht |
|---|---|---|---|
| Logs und Traces | 3 Tage | 15 Tage; 30 oder 90 Tage mit der Option verlängerte Aufbewahrung | 16 Tage nach Empfang; mit der Option 31 oder 91 Tage |
| Metriken in voller Auflösung | 1 Tag | 15 Tage | 16 Tage |
| 5-Minuten-Metriken | 30 Tage | 92 Tage | 93 Tage |
| Stundenmetriken | nicht angezeigt | 15 Monate | 16 Monate |
| Datenbankabfragen (DBM) | 15 Tage | 15 Tage | 16 Tage |
| RUM-Ereignisse der überwachten Websites | 30 Tage | 30 Tage | 31 Tage |
| Benutzersitzungen der überwachten Websites und Anwendungen | 30 Tage nach dem letzten Besuch | 30 Tage nach dem letzten Besuch | 31 Tage nach dem letzten Besuch |
| Prozesse, Netzwerkverbindungen, Container | 3 Tage | 3 Tage | 4 Tage |
| Prüfergebnisse | 30 Tage | 30 Tage | 31 Tage |
| Ergebnisse von Synthetic-Tests | 92 Tage | 92 Tage | 93 Tage |
| Ereignisse und Zustandswechsel von Alarmen | 13 Monate | 13 Monate | 14 Monate |
| Hardware- und Software-Inventar | letzter Bericht jedes Hosts | letzter Bericht jedes Hosts | beim Löschen des Hosts oder Workspace |

Einstellungen des Workspace (Monitore, Dashboards, Kanäle, Incidents) werden aufbewahrt, solange der Workspace besteht. Auf Verlangen des Eigentümers werden der Workspace und seine Daten gelöscht, ohne diese Fristen abzuwarten, vorbehaltlich der Abrechnungsunterlagen.

Wenn Sie Ihr S33D-Konto löschen, löscht HYPHA unter normalen Bedingungen innerhalb von 25 Stunden Ihr Konto und jeden Workspace, dessen einziges Mitglied Sie waren, mit seinen Daten. Ein geteilter Workspace bleibt seinen anderen Mitgliedern: Waren Sie sein einziger Owner, wird der dienstälteste Admin Owner; die von Ihnen erstellten API-Schlüssel werden gelöscht, und Ihre Adresse wird in den Incidents und im Audit-Log durch einen neutralen Vermerk ersetzt. Die Benachrichtigungskanäle bleiben so, wie der Workspace sie eingerichtet hat. Abrechnungsbelege werden 10 Jahre aufbewahrt, ohne Firmennamen, Rechnungs-E-Mail und USt-IdNr.

## 4. Empfänger und Auftragsverarbeiter

Die Daten sind nur dem Personal von S33D zugänglich, das sie für den Dienst benötigt, und den Mitgliedern des Workspace entsprechend ihrer Rolle. S33D nimmt folgende Auftragsverarbeiter in Anspruch:

| Auftragsverarbeiter | Rolle | Daten | Standort |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | Zahlung und Abrechnung kostenpflichtiger Tarife | Rechnungsidentität, E-Mail, Land, USt-IdNr., Zahlungsmittel (bei Stripe eingegeben), Beträge | Irland; mögliche Übermittlungen in die Vereinigten Staaten, gedeckt durch die Standardvertragsklauseln der Europäischen Kommission |
| OVH SAS | Hosting der beiden Mail-Relay-Server von S33D | Benachrichtigungs- und Berichts-E-Mails (Empfängeradresse, Inhalt des Alarms) | Frankreich |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) und der Browser-Hersteller (Google, Mozilla, Apple, Microsoft) | Zustellung der Benachrichtigungen an iPhone, iPad, Android-Telefon oder Browser | Geräte-Token und eine Ende-zu-Ende-verschlüsselte Benachrichtigung, die sie nicht lesen können; auf iPhone und iPad erscheint ein allgemeiner Text („Neue Benachrichtigung. Öffnen Sie HYPHA, um sie zu lesen.“), wenn das Gerät sie nicht entschlüsseln kann | Vereinigte Staaten; Übermittlungen abgesichert durch die Standardvertragsklauseln der Europäischen Kommission |

Kein anderer Auftragsverarbeiter erhält Daten aus dem Dienst: kein Werkzeug zur Reichweitenmessung, kein Werbenetzwerk, kein KI-Anbieter. SMS-Benachrichtigungen, die als in Kürze verfügbar angekündigt sind, führen vor ihrer Freischaltung zu einer Aktualisierung dieser Liste.

Die vom Kunden konfigurierten Benachrichtigungskanäle (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, Webhooks) und seine Ticket-Tools (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) erhalten Alarme und, wenn er es wünscht, seine gemeldeten Incidents und Wartungsfenster auf Weisung des Kunden; es sind die eigenen Dienstleister des Kunden. HYPHA liest in diesen Ticket-Tools außerdem den Status und die zugewiesene Person der Tickets aus, die es eröffnet hat. Ebenso lesen Cloud-Konnektoren die vom Kunden benannten Konten aus, von dessen eigenen Agents aus.

S33D kann Daten an Behörden weitergeben, die sie im rechtlichen Rahmen anfordern.

## 5. Hosting und Übermittlungen

Der Dienst und seine Daten werden auf der eigenen Infrastruktur von S33D in Frankreich gehostet. Mögliche Übermittlungen außerhalb der Europäischen Union sind nur die von Stripe, oben beschrieben, und diejenigen, die der Kunde durch die Wahl eines außerhalb der Union gelegenen Benachrichtigungskanals auslöst.

## 6. Sicherheit

S33D verschlüsselt den Austausch (HTTPS), bewahrt von API-Schlüsseln nur den Fingerabdruck auf, protokolliert jede Änderung im Audit-Log, trennt Daten nach Workspace und wendet die auf der Seite [Sicherheit](/de/docs/security/) beschriebenen Maßnahmen an. Keine Maßnahme beseitigt jedes Risiko: S33D informiert den Kunden unverzüglich über jede ihn betreffende Verletzung des Schutzes personenbezogener Daten.

## 7. Cookies und Browser-Speicher

| Name | Typ | Zweck | Dauer |
|---|---|---|---|
| `__Host-hypha_session` | Cookie, notwendig | Anmeldung an der Oberfläche | 7 Tage |
| `__Host-hypha_oidc` | Cookie, notwendig | Anmeldung mit dem S33D-Konto absichern | 10 Minuten |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | lokaler Speicher | gewählte Sprache, Theme, Menü und Aktualisierung | bis Sie sie löschen |
| `hypha_rum_sid` | Sitzungsspeicher | Messung der Leistung der Oberfläche | 30 Minuten Inaktivität und Schließen des Tabs |
| `hypha_sid` | Cookie, Reichweitenmessung (nach Ihrer Einwilligung) | die von Ihnen aufgerufenen Seiten der Oberfläche mit den vom Server empfangenen Anfragen verknüpfen | 30 Minuten Inaktivität |

Kein Werbe- oder Social-Network-Cookie. Die Zahlungsseite von Stripe setzt eigene Cookies, die der Richtlinie von Stripe unterliegen.

Das RUM-Skript, das der Kunde auf seinen eigenen Websites einbindet, setzt ein Cookie `hypha_sid`: eine zufällig gezogene Sitzungskennung, die nach 30 Minuten Inaktivität gelöscht wird und die die Zugriffslogs des Servers des Kunden wiederfinden (die Option `data-cookie="false"` entfernt es). Es erfasst die aufgerufenen Seiten, Klicks (Name des Elements, nie ein eingegebener Wert) und Netzwerkaufrufe (Adresse ohne Parameter, Status, Dauer) und entfernt standardmäßig Adressparameter. Die SDKs für Android und iOS erfassen dieselben Daten in den Anwendungen des Kunden. Aus Zugriffslogs rekonstruierte Sitzungen behalten nie den Wert eines Cookies, sondern nur einen Fingerabdruck, der mit einem eigenen Geheimnis des Workspace berechnet wird. Der Kunde informiert seine Besucher über diese Messung und holt ihre Einwilligung ein, wo das Gesetz es verlangt. Wenn der Kunde die Zugriffsprotokolle seiner Server sendet, zählt die Seite Reichweite auch die Besuche seiner Websites und ihre Herkunft: Ein Fingerabdruck von Adresse und Browser, berechnet mit demselben Geheimnis, dient dazu höchstens vier Tage, danach bleiben nur Zahlen pro Tag. S33D zählt so auch die Besuche von hypha.s33d.fr.

## 8. Ihre Rechte

Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung, Übertragbarkeit und Widerspruch sowie das Recht, Anweisungen zum Schicksal Ihrer Daten nach Ihrem Tod zu erteilen. Schreiben Sie an [contact@s33d.fr](mailto:contact@s33d.fr); wir antworten innerhalb eines Monats. Ein Identitätsnachweis kann verlangt werden, wenn Zweifel an Ihrer Identität bestehen.

Für Monitoring-Daten wenden Sie sich zunächst an den Kunden, der HYPHA nutzt: Er ist der Verantwortliche. S33D leitet jede Anfrage, die es erhält, an den Kunden weiter.

Sie können bei der CNIL, der französischen Datenschutzbehörde (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), oder bei der Behörde Ihres Landes Beschwerde einlegen.

### Ihr Konto löschen

Ihr HYPHA-Konto ist Ihr S33D-Konto. So löschen Sie es, im Browser oder in der HYPHA-App (Einstellungen, „Mein Konto löschen“):

1. öffnen Sie [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) und melden Sie sich an;
2. bestätigen Sie die Löschung.

Innerhalb von 25 Stunden löscht HYPHA Ihr Konto, Ihre Browser- und App-Sitzungen, Ihre für Benachrichtigungen registrierten Geräte, Ihre API-Schlüssel und jeden Workspace, dessen einziges Mitglied Sie waren, mit seinen Daten. Bestehen bleiben die Abrechnungsbelege, 10 Jahre, ohne Firmenname, Rechnungs-E-Mail und USt-IdNr., sowie die Zeilen des Audit-Logs, höchstens 13 Monate, ohne Ihren Namen, Ihre IP-Adresse und Ihren Browser. Um einen Teil Ihrer Daten zu löschen, ohne das Konto zu löschen, schreiben Sie an [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Änderungen

Diese Erklärung kann sich ändern, insbesondere mit neuen Funktionen. Das Datum der Fassung steht oben auf der Seite; wichtige Änderungen werden den Eigentümern von Workspaces per E-Mail angekündigt.
