---
id: synthetics
path: /de/docs/synthetics/
title: Synthetic-Tests
nav: Synthetic-Tests
section: Beobachten
order: 33
updated: 2026-11-19
description: "HYPHA-Synthetic-Tests: HTTP, TCP, TLS, DNS, ICMP, mehrstufige Abläufe, SMTP, IMAP, Mail-Roundtrip und Mail-DNS, von S33D oder von Ihren Agents aus."
lead: HYPHA prüft Ihre Websites, APIs und Ihre Mail in regelmäßigen Abständen, von S33D aus oder aus Ihrem Netzwerk heraus.
---
## Testtypen

| Typ | Was er prüft |
|---|---|
| `http` | erwarteter Status, erwarteter Text, Dauer, Weiterleitungen, Zertifikatsablauf |
| `multistep` | ein Ablauf aus mehreren Anfragen, mit Assertions und von Schritt zu Schritt extrahierten Variablen |
| `tcp` | ein Port ist offen |
| `ssl` | das vorgelegte Zertifikat (Kette, Name, Ablauf), auch hinter STARTTLS (SMTP, IMAP, POP3) |
| `dns` | die Antwort für einen Eintrag (Typ, abgefragter Server, erwarteter Wert) |
| `icmp` | Ping-Antwort |
| `smtp`, `imap` | Banner, Fähigkeiten, STARTTLS oder TLS je nach Port, Zertifikat |
| `mail_roundtrip` | authentifiziertes Senden, dann IMAP-Abruf der Nachricht; oder über ein externes Echo, dessen SPF- und DKIM-Bericht gelesen wird |
| `mail_dns` | MX, SPF (einzeln, abschließender Qualifier, höchstens 10 Lookups), DMARC, DKIM für die angegebenen Selektoren, Sperrlisten |

Intervall: 30 Sekunden bis 24 Stunden; mindestens 5 Minuten für `mail_roundtrip` und `mail_dns`.

## Assertions

`http`-Tests, `ssl`-Tests und jeder Schritt eines `multistep` akzeptieren Assertions:

| Assertion | Beispiel |
|---|---|
| `status` | gleich 200 |
| `header` | `content-type` enthält `json` |
| `body_contains` | der Body enthält `Order confirmed` |
| `json_path` | `$.stock` größer als 0 |
| `latency_ms` | kleiner als 800 |

Operatoren: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Mehrstufige Abläufe

Jeder Schritt kann einen Wert extrahieren (`json_path`, Header oder regulärer Ausdruck) und ihn später als `{{name}}` in Adresse, Headern oder Body wiederverwenden. Beispiel: ein Token holen und dann die API damit aufrufen. Das Ergebnis schlüsselt Dauer, Status und Assertions jedes Schritts auf.

## Standorte

- **S33D**: Der Test läuft von den Servern von S33D aus, nur zu öffentlichen Adressen.
- **Ihre Agents** (privater Standort): Der Test läuft aus dem Netzwerk eines Hosts, interne Adressen eingeschlossen. Schalten Sie `synthetics.enabled: true` am Agent ein; er erhält seine Tests über den Steuerkanal und liefert die Ergebnisse zurück. `max_concurrent` begrenzt gleichzeitige Tests (standardmäßig 4).

Ein Test kann von mehreren Standorten laufen; die Testseite zeigt die Ergebnisse pro Standort, und der Monitor kann erst ab einer bestimmten Zahl fehlschlagender Standorte alarmieren. Die Tests `mail_roundtrip` und `mail_dns` laufen nur von S33D aus.

## Mail

Für Mail, die Ende zu Ende überwacht wird:

1. `smtp` an jedem MX (Port 25) und an der Submission (587);
2. `imap` auf 993;
3. `ssl` mit STARTTLS für den Zertifikatsablauf;
4. `mail_roundtrip`: Ein dediziertes Postfach sendet sich selbst eine Nachricht und ruft sie ab; jeder Lauf löscht nur seine eigene Nachricht;
5. `mail_dns` für jede Ihrer Domains: SPF, DMARC, DKIM und Sperrlisten.

Das Passwort eines Testpostfachs wird von der API maskiert zurückgegeben und nie angezeigt.

## Alarmierung

Die Vorlage **Synthetic-Test schlägt fehl** alarmiert nach N aufeinanderfolgenden Fehlschlägen (standardmäßig 2). Von Tests erfasste Zertifikate erscheinen auch auf der Seite **Zertifikate**.

## Was Tarife zählen

Von S33D aus ausgeführte Tests werden pro Tarif gezählt; von Ihren Agents ausgeführte Tests sind nie begrenzt. Siehe [Preise](/de/pricing/).
