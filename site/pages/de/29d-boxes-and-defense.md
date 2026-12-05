---
id: boxes-defense
path: /de/docs/boxes-and-defense/
title: "Internet-Router und Host-Abwehr: Freebox, Livebox, offene Ports, Authentifizierungsfehler, Web-Sondierungen"
nav: Router und Abwehr
section: Integrationen
order: 29
updated: 2026-12-04
description: HYPHA liest die Freebox oder Livebox schreibgeschützt aus (Leitung, Durchsatz, Geräte, alles, was der Router zum Internet öffnet) und überwacht den Host - lauschende Ports, Serien von Authentifizierungsfehlern, Web-Sondierungen, Suricata-Alarme.
lead: Wissen, was Ihr Router zum Internet öffnet und worauf Ihre Server lauschen, gewarnt werden, wenn sich das ändert, Serien fehlgeschlagener Anmeldungen und Web-Sondierungen sehen. Nur Erkennung, nichts wird blockiert.
---
## Auf einen Blick

| Teil | Was der Agent liest | Was an HYPHA geht |
|---|---|---|
| Router | Die lokale Schnittstelle des Routers, über HTTPS | Leitung, Durchsatz, Temperaturen, Anzahl der Geräte, Liste dessen, was der Router öffnet |
| Lauschende Ports | Die Sockets des Hosts | Ports, die auf einer Netzwerkadresse lauschen, mit ihrem Prozess |
| Authentifizierung | Bereits erfasste Logs | Fehlerzahlen, Adressen über dem Schwellenwert, Konto einer Anmeldung, die direkt nach einer Serie gelingt |
| Web-Sondierungen | Zugriffslogs, vor Ort gelesen | Anzahl der Sondierungen, Adressen über dem Schwellenwert, drei Beispielanfragen |

Die Abwehr ist auf jedem Agent ab 0.17.0 standardmäßig aktiv. Ein Router wird in der Konfiguration deklariert.

## Internet-Router

HYPHA liest die **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution, und die Pro, wenn ihre lokale Schnittstelle offen ist) und die **Livebox** (geprüft an einer Livebox 7). Router von Bouygues Telecom und SFR werden noch nicht unterstützt. Der Agent läuft auf einem Rechner im Netz des Routers: Er wird nicht im Router installiert.

Gelesen wird über HTTPS. Das Zertifikat des Routers ist von keiner öffentlichen Stelle signiert: Beim ersten Kontakt merkt sich der Agent den Schlüssel der signierenden Stelle (oder des Zertifikats selbst) und dessen Namen und lehnt danach jedes andere Zertifikat ab. Ein Ereignis „Zertifikat des Routers gemerkt" meldet das.

Was Ihr Netz verlässt: Leitungszustand, Durchsatz, Temperaturen, die **Anzahl** verbundener und aktiver Geräte und die Liste dessen, was der Router zum Internet öffnet, für jede Öffnung mit Port, angesteuerter lokaler Adresse und Beschreibung der Regel. Niemals die öffentliche Adresse des Routers, noch die Liste der verbundenen Geräte: Ihre Namen, Adressen und MAC-Adressen bleiben bei Ihnen. Um ein bereits gesehenes Gerät wiederzuerkennen, behält der Agent auf dem Host einen gesalzenen Hash jeder MAC-Adresse (Datei `appareils-<box>.json` im Zustandsverzeichnis, nach 180 Tagen ohne das Gerät vergessen): Der Hash einer MAC-Adresse ist nicht anonym und verlässt den Host nie. Gesendet wird nur die Anzahl nie gesehener Geräte (`box.devices.new`).

**Freebox.** Fordern Sie ein Lese-Token an und bestätigen Sie es am Router (rechter Pfeil am Display oder Bildschirm der Freebox):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

Lassen Sie in Freebox OS (Einstellungen › Zugriffsverwaltung › Anwendungen) das Recht „Änderung der Freebox-Einstellungen" ausgeschaltet: Lesen genügt.

**Livebox.** Das Konto `admin` der Oberfläche, sein Passwort in einer Datei mit den Rechten 600. Nach einem abgelehnten Passwort wartet der Agent 15 Minuten vor dem nächsten Versuch: Die Livebox sperrt ihre Oberfläche nach mehreren Fehlversuchen.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

Was der Agent als zum Internet offen zählt: jede aktive Portweiterleitung, jede UPnP-Freigabe, UPnP selbst (jedes Gerät im Netz kann dann einen Port öffnen), den exponierten Host (DMZ), den Fernzugriff auf die Router-Oberfläche, aus dem Internet erreichbare Dienste des Routers (Freebox: Fernzugriff, FTP, VPN, BitTorrent), die IPv6-Freigaben der Livebox und eine abgeschaltete IPv6-Firewall.

| Metrik oder Prüfung | Bedeutung |
|---|---|
| `box.can_connect` | Router gelesen (kritisch: Router nicht erreichbar, Passwort oder Token abgelehnt, Zertifikat geändert) |
| `box.wan`, `box.wan.up` | Internetleitung in Betrieb |
| `box.wan.rate_in`, `box.wan.rate_out` | Durchsatz in Byte pro Sekunde (Freebox) |
| `box.temperature`, `box.fan.speed` | Sensoren des Routers (Freebox) |
| `box.devices.total`, `box.devices.active` | Anzahl der Geräte, alle 5 Minuten gelesen |
| `box.devices.new` | Geräte, die der Agent nie gesehen hatte, eine Stunde lang ab ihrem ersten Auftauchen gezählt; die erste Abfrage legt die Liste an, ohne etwas zu zählen, und ein Gerät, das der Router vergisst und neu lernt, zählt nicht (Agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Was der Router öffnet, und was außerhalb der akzeptierten Referenz liegt |

## Host-Abwehr

Nur Erkennung: Der Agent blockiert nichts und ändert keine Firewall.

**Lauschende Ports.** TCP-Ports im Zustand LISTEN und offene UDP-Ports auf einer Netzwerkadresse des Hosts, mit ihrem Prozess. Loopback (127.0.0.1, ::1) zählt nicht. Ein UDP-Port im ephemeren Bereich ist ein Client (DNS-Auflösung, NTP): ignoriert. Ein TCP-Port im ephemeren Bereich wechselt bei jedem Start (RPC, NFS, Windows-Dienste): Er wird über seinen Prozessnamen verfolgt. „Lauscht im Netz" heißt nicht „aus dem Internet erreichbar": Die Firewall des Hosts oder der Router können ihn schließen. Die Client-Ports von DHCP (68) und DHCPv6 (546) werden ebenfalls ignoriert. Der ephemere Bereich ist der des Systems: `ip_local_port_range` unter Linux, die TCP- und UDP-Einstellungen unter Windows, die ihn weit unter 49152 beginnen lassen können; auf einem solchen Host zählt ein neuer Port eines bereits lauschenden Prozesses nicht, nur ein neuer lauschender Prozess. Unter Windows wechseln die beiden reservierten UDP-Ports (512 bis 1023), die der NFS-Client als System öffnet, bei jedem Start: Sie werden als variabler Port von System verfolgt. Eine von den Agenten 0.17.0 bis 0.17.2 gesetzte Referenz geht bei der ersten Abfrage des Agenten 0.17.3 auf diese Regeln über, ohne dass etwas gemeldet wird.

**Authentifizierungsfehler.** Gelesen in den Logs, die der Agent bereits erfasst: SSH, authentifiziertes SMTP von Postfix, IMAP und POP von Dovecot und unter Windows die Anmeldungen des Kanals Security (4625 fehlgeschlagen, 4624 erfolgreich). Der Agent liest diese beiden Ereignisse standardmäßig auf dem Host: Keine dieser Zeilen wird gesendet. Um sie auch in HYPHA zu finden, führen Sie den Kanal selbst auf (Beispiel unten). Fehlschläge, die Exchange ohne Quelladresse protokolliert (authentifiziertes SMTP, IMAP und POP), zählen zum globalen Schwellenwert. Warnung, wenn eine Adresse den Schwellenwert im Zeitfenster überschreitet oder alle zusammen den globalen Schwellenwert (verteilter Angriff). Kritisch, wenn eine Anmeldung von einer Adresse gelingt, die gerade erst gescheitert war. Unter macOS zählt der Agent keine Authentifizierungsfehler: Er liest das vereinheitlichte Log nicht.

**Web-Sondierungen.** Der Agent liest die Zugriffslogs von nginx und Apache vor Ort (Formate common, combined und vhost_combined): Keine Zeile wird gesendet. Eine Anfrage gilt als Sondierung, wenn sie auf eine sensible Datei (`.env`, `.git`, Konfigurationssicherungen) oder eine Systemdatei (`etc/passwd`) zielt, nach den öffentlichen Listen des OWASP Core Rule Set, oder wenn sie im Verzeichnisbaum nach oben geht (`../`, kodiert oder nicht). Beim Start beginnt das Lesen am Ende jedes Logs. `max_read_mb` begrenzt, wie viel ein Durchlauf liest.

**Suricata.** Läuft Suricata auf dem Host, wird jeder Alarm hoher Schwere zu einem HYPHA-Ereignis, gruppiert nach Signatur, nach dem Host, der den Fluss geöffnet hat, und nach Ziel, höchstens einmal pro Stunde. Festgehalten wird der Host, der den Fluss geöffnet hat, nicht der Absender des alarmierten Pakets: Ein Server, der auf Ihre Anfragen antwortet, wird nie als Ursprung genannt.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## Expositionsreferenz

Beim ersten Auslesen legt der Agent eine Referenz fest: Alles Offene wird akzeptiert, und ein Ereignis nennt die vollständige Liste, damit nichts bereits Offene unbemerkt bleibt. Danach setzt jedes offene Element außerhalb der Referenz die Prüfung (`box.exposure` oder `defense.listeners`) auf Warnung. Der Alarm erlischt, sobald das Element geschlossen wird oder wenn Sie es auf dem Host des Agenten akzeptieren:

```bash
sudo hypha-agent exposition                     # was offen ist; „+" = außerhalb der Referenz
sudo hypha-agent exposition accepter listeners  # akzeptiert die Ports des Hosts
sudo hypha-agent exposition accepter box-freebox
```

## Fertige Monitore und Dashboards

Monitor-Vorlagen: „Router nicht erreichbar oder Lesen abgelehnt", „Internetleitung des Routers unterbrochen", „Der Router öffnet etwas Neues zum Internet", „Router zu heiß", „Neues Gerät am Router", „Neuer lauschender Port im Netz", „Serie von Authentifizierungsfehlern", „Serie von Web-Sondierungen". Fertige Dashboards: „Internet-Router" und „Host-Abwehr". Siehe auch [Sicherheit](/de/docs/security/).

## Grenzen

An echten Routern gelesen: Freebox Delta (Freebox OS 4.13) und Livebox 7. Noch nicht an einem echten Router getestet: eine erfasste UPnP-Freigabe (UPnP ist auf unseren Routern aus), die Freebox Pop, Ultra und Pro sowie der Befehl `freebox-autoriser`, der einen Druck am Router verlangt (gegen einen simulierten Router getestet). Die Abwehr meldet; sie garantiert nicht, dass kein Angriff durchkommt.
