---
id: logs
path: /de/docs/logs/
title: Logs
nav: Logs
section: Beobachten
order: 31
updated: 2026-11-19
description: "Logs in HYPHA erfassen, durchsuchen und steuern: Suchsyntax, Facetten, Muster, Live-Tail, Ausschlussfilter, Parsing beim Eintreffen, Maskierung, logbasierte Metriken."
lead: Jedes Log der Flotte an einem Ort, in einer Zeile durchsucht, beim Eintreffen geparst und maskiert, mit Kontrolle über ihr Volumen.
---
## Woher Logs kommen

- **Linux**: das systemd-Journal und die in `logs.files` deklarierten Dateien.
- **Windows**: Ereignisprotokolle (standardmäßig System und Anwendung; weitere Kanäle und Filter: siehe [Windows](/de/docs/windows/)).
- **Anwendungen**: OpenTelemetry (`/v1/logs`), direkt oder über das Relay des Agents.
- Eine JSON-Zeile wird vom Agent dekodiert: `message` oder `msg`, `level` oder `severity`, der Rest als Attribute.

Siehe [Log-Konfiguration](/de/docs/configuration/#logs).

{{video:2-journaux}}

## Suche

| Syntax | Wirkung |
|---|---|
| `timeout connection` | Zeilen, die beide Wörter enthalten (implizites UND, Groß-/Kleinschreibung egal) |
| `"exact phrase"` | die Phrase unverändert |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | Gleichheit eines Felds; `service:shop*` für ein Präfix |
| `@http.status_code:502` | Wert eines Attributs |
| `-service:sshd` | Ausschluss |
| `status:error OR status:critical` | das eine oder das andere |

Status: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Die Seite zeigt das Histogramm nach Status und die Facetten: Status, Service, Host, Quelle und, sofern vorhanden, HTTP-Code und Methode. Ein Klick auf einen Wert fügt ihn der Abfrage hinzu.

- **Live**: Neue Zeilen treffen alle 2 Sekunden ein.
- **Kontext**: die Zeilen desselben Hosts und Dienstes um eine Zeile herum.
- **Muster**: ähnliche Nachrichten zu Vorlagen gruppiert (Zahlen, Bezeichner, Adressen, Pfade ersetzt), gezählt, mit ihrem Anteil und ihren Status. Ein Klick filtert nach dem Muster.
- **Ansichten**: Eine Suche kann gespeichert und im Menü Ansichten wiedergefunden werden.
- **Erklären**: In den Details einer Zeile beschreibt die KI von S33D, was gerade geschieht (siehe [Erklären und reparieren](/de/docs/explain-and-repair/)).

## Parsing beim Eintreffen

HYPHA parst gängige Formate in Attribute, ohne ein vorhandenes Attribut zu überschreiben:

- Zugriffslogs von uvicorn, nginx und Apache (Combined-Format), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Eine Info-Zeile mit einem HTTP-Code ab 500 wird zum Fehler, ab 400 zur Warnung. Ein bereits gesetzter schwererer Status wird nie gesenkt.

## Ausschlussfilter und Sampling

Zugriffslogs und Health Probes machen oft den größten Teil des Volumens aus. **Einstellungen › Logs** zeigt das Volumen nach Service und nach Host und legt Filter fest, die beim Eintreffen vor dem Schreiben angewendet werden:

- **Ausschließen**: Zeilen, die zur Abfrage passen, werden verworfen.
- **Sampling**: Ein Anteil der Zeilen wird behalten (zum Beispiel 10 %), stabil ausgewählt.
- Der erste passende Filter entscheidet; ordnen Sie per Ziehen neu.
- Vor dem Speichern nennt die Vorschau die betroffenen Zeilen pro Stunde, ihren Anteil am Gesamtvolumen und fünf Beispiele.
- Fehler und schwerere Zeilen werden vom Sampling nie verworfen, nur durch einen ausdrücklichen Ausschluss nach Status.

Auf der Seite Logs füllt **Diese Zeilen ausschließen** einen Filter mit der aktuellen Abfrage vor. Verworfene Zeilen zählen nicht zu Ihrem Verbrauch.

## Sensible Daten maskieren

Beim Eintreffen vor dem Schreiben auf die Nachricht und Textattribute angewendet. Maskierte Daten werden zu `[masqué:<rule>]`.

| Regel | Was sie maskiert | Zustand in einem neuen Workspace |
|---|---|---|
| `secrets` | Bearer-Tokens, `password=…`, Schlüssel von AWS, GitHub und Slack, HYPHA-Schlüssel, JWTs, private PEM-Schlüssel | an |
| `credit_card` | Kartennummern (Luhn-Prüfung) | angeboten |
| `iban` | IBANs | angeboten |
| `email` | E-Mail-Adressen | angeboten |
| `phone_fr` | französische Telefonnummern | angeboten |
| `ipv4_public` | öffentliche IPv4-Adressen | angeboten |
| `fr_nir` | französische Sozialversicherungsnummern | angeboten |

Ein Administrator schaltet Regeln ein und testet einen Beispieltext unter **Einstellungen › Logs**.

## Logbasierte Metriken

Eine Log-Abfrage kann eine Metrik speisen: eine Zeilenzahl oder die Verteilung eines Attributs (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), nach Gruppe. Diese Metriken werden wie alle anderen grafisch dargestellt und alarmiert und bleiben bestehen, nachdem die Aufbewahrung der Logs endet.

## Anwendungsfehler

Eine Fehlerzeile mit Stacktrace (Python, Java, Go, Node) oder mit den Attributen `error.kind` und `error.stack` speist die Seite **Fehler**, zusammen mit Fehlern aus Traces und Browsern. Siehe [Traces](/de/docs/traces/#fehlerverfolgung).

## Aufbewahrung

Die Aufbewahrung hängt vom Tarif ab: siehe [Preise](/de/pricing/). Beim Selbst-Hosting legen Sie sie selbst fest.
