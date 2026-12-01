---
id: explain
path: /de/docs/explain-and-repair/
title: Störungserklärung und Reparatur mit einem Klick
nav: Erklären und reparieren
section: Alarmieren und handeln
order: 46
updated: 2026-11-19
description: Wie HYPHA eine Störung mit ihren Belegen in Ihrer Sprache mit dem KI-Modell von S33D erklärt und dann eine benannte Aktion vorschlägt, die Sie mit einem Klick freigeben und der Agent ausführt.
lead: HYPHA sagt Ihnen, was geschieht, nennt die wahrscheinliche Ursache samt Belegen und die Behebung. Ist die Behebung eine bekannte Aktion, schlägt es sie vor: Ein Mensch gibt sie frei, der Agent führt sie aus.
---
{{video:4-alerte-expliquee}}

## Erklären

Die Schaltfläche **Erklären** sitzt an einem Alarm (Ansicht Probleme, Übersicht, Monitore), auf einer Host-Seite, in den Details einer Logzeile, an einem Trace und an einem Anwendungsfehler.

HYPHA sammelt dann innerhalb des Workspace und für das betroffene Objekt:

- den Host: System, Kerne, Speicher, Tags, letzter Kontakt;
- den Monitor: Abfrage, Schwellenwerte, Zustand, Wert und seine zehn letzten Änderungen;
- die Prüfungen des Hosts, die nicht OK sind;
- seine Logs der letzten 30 Minuten, Fehler zuerst, wiederholte Nachrichten gruppiert;
- seine Ereignisse der letzten 24 Stunden;
- seine Metriken der letzten 30 Minuten, zusammengefasst (CPU, Speicher, Last, Datenträger, Swap, Netzwerk);
- seine anspruchsvollsten Prozesse;
- bei einem Trace die Fehler-Spans und den kritischen Pfad.

Das Modell antwortet in vier Teilen: **Was geschieht**, **Wahrscheinliche Ursache** (mit ihren Belegen: eine Logzeile, ein gemessener Wert), **Behebung** (Befehle für das System des Hosts), **Vorbeugung**. Es darf nichts erfinden; reichen die Belege nicht aus, sagt es das und nennt, was zu prüfen ist. Das Panel zeigt außerdem das verwendete Modell, die Dauer und den gelesenen Kontext.

### Wo das Modell läuft

- **Gehosteter Dienst**: auf den GPU-Servern von S33D, in Frankreich. An das Modell gesendete Daten gehen an keinen Dritten.
- **Selbst gehostet**: auf Ihrem eigenen Modellserver im Stil von Ollama (`HYPHA_LLM_URL`). Ohne Modellserver erscheint die Schaltfläche nicht.

Grenze: 60 Erklärungen pro Stunde und Workspace; die monatliche Anzahl hängt vom Tarif ab (siehe [Preise](/de/pricing/)).

## Reparatur mit einem Klick

HYPHA liest den Teil **Behebung** erneut. Findet es eine ihm bekannte Aktion (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), schlägt es sie als Schaltfläche vor, zum Beispiel „shop-worker.service auf web-01 neu starten“, unter zwei Bedingungen: Der Agent des Hosts akzeptiert diese Aktion, und die Unit oder der Dienst existiert auf dem Host.

1. Ein Klick öffnet eine Bestätigung: Aktion, Host, Grund.
2. Sind Sie Administrator, wird die Aktion im selben Schritt angelegt und freigegeben. Andernfalls wartet sie unter **Einstellungen › Aktionen** auf die Freigabe eines Administrators.
3. Der Agent erhält sie über seinen Steuerkanal, prüft, ob sie erlaubt ist, führt sie aus und liefert dann Exit-Code und Ausgabe zurück.
4. Die Verfolgung läuft live: ausstehend, gesendet, läuft, erfolgreich oder fehlgeschlagen. Der Agent sendet den Zustand der Unit sofort.

Eine nicht freigegebene Aktion läuft nach einer Stunde ab; eine freigegebene Aktion, die der Agent nicht abgeholt hat, läuft nach 10 Minuten ab. Alles geht in das [Audit-Log](/de/docs/accounts-and-roles/#audit-log).

## Was der Agent akzeptiert

Aktionen sind **standardmäßig aus**. Auf jedem Host entscheiden Sie:

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- Kein freier Befehl: nur benannte Aktionen (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Eine Aktion außerhalb der Liste, ein verbotener Dienst oder eine abgelaufene Aktion werden vom Agent mit Angabe des Grundes abgelehnt.
- Der eigene Dienst des Agents wird nie angetastet.
- Ein Skript wird über seinen Namen bezeichnet; sein Pfad stammt aus der Konfiguration des Agents, nie vom Server. Es läuft ohne Argumente, seine Ausgabe ist auf 64 KiB begrenzt.
- In einem Container sind Aktionen auf die Dienste des Hosts nicht verfügbar.

Eine Aktion kann auch von Hand vorgeschlagen werden, über das Vorschlagsformular (Aktion, Unit oder Skript, Grund) oder die [API](/de/docs/api/). Verlauf und ausstehende Aktionen finden Sie unter **Einstellungen › Aktionen**.
