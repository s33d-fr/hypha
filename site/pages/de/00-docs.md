---
id: docs
path: /de/docs/
title: HYPHA-Dokumentation
nav: Übersicht
section: Erste Schritte
order: 1
updated: 2026-11-20
description: Dokumentation zu HYPHA, der Monitoring-Plattform von S33D. Agent installieren, Integrationen anbinden, Metriken, Logs und Traces verfolgen, alarmieren und beheben.
lead: HYPHA überwacht Server, Anwendungen, Netzwerke und Clouds. Es nennt Ihnen die Ursache einer Störung in Ihrer Sprache und schlägt dann die Reparatur vor, die Sie mit einem Klick freigeben.
---
## Wo Sie beginnen

<div class="cards">
<a class="card" href="/de/docs/getting-started/"><b>Erste Schritte</b><span>Konto anlegen, den ersten Agent installieren, den ersten Alarm erhalten.</span></a>
<a class="card" href="/de/docs/videos/"><b>Videos</b><span>Sieben kurze Demos, aufgenommen in der echten Oberfläche.</span></a>
<a class="card" href="/de/docs/agent-linux/"><b>Agent installieren</b><span>Linux, Windows, Docker und Kubernetes.</span></a>
<a class="card" href="/de/docs/integrations/"><b>Integrationen</b><span>Datenbanken, Mail, Webserver, SNMP, Clouds und Hypervisoren.</span></a>
<a class="card" href="/de/docs/monitors/"><b>Monitore</b><span>Schwellenwerte, Anomalien, Prognosen und mehr als 90 fertige Vorlagen.</span></a>
<a class="card" href="/de/docs/explain-and-repair/"><b>Erklären und reparieren</b><span>Die Ursache einer Störung, ihre Belege, dann die Aktion, die Sie mit einem Klick freigeben.</span></a>
<a class="card" href="/de/docs/api/"><b>API</b><span>Schlüssel, Dateneingang, OpenTelemetry, Automatisierung.</span></a>
<a class="card" href="/de/docs/self-hosting/"><b>Selbst hosten</b><span>Dieselbe Software auf Ihrem Server, Ihre Daten bleiben bei Ihnen.</span></a>
</div>

## Was HYPHA leistet

- **Infrastruktur**: Linux- und Windows-Hosts, Prozesse, Netzwerk, Container, Hardware- und Software-Inventar, Zertifikate.
- **Logs**: Erfassung, Volltextsuche, Facetten, Muster, Ausschlussfilter, Maskierung sensibler Daten.
- **Traces**: OpenTelemetry, Service-Map, Fehlerverfolgung, Real User Monitoring (RUM).
- **Netzwerk und Clouds**: SNMP-Geräte, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alarme**: Monitore, Ansicht Probleme, zwölf Kanaltypen einschließlich Push-Benachrichtigungen auf Ihr Smartphone, Wartungsfenster, Eskalationen, Incidents, SLOs, Statusseiten.
- **Erklären und reparieren**: Die KI von S33D beschreibt die wahrscheinliche Ursache samt Belegen; eine benannte Aktion geben Sie mit einem Klick frei, und der Agent führt sie aus.

## Zwei Betriebsarten

| | Gehosteter Dienst | Selbst gehostet |
|---|---|---|
| Wo die Daten liegen | auf der eigenen Infrastruktur von S33D, in Frankreich | auf Ihrem Server |
| Tarife | Découverte (kostenlos), Pro, Entreprise | Libre (kostenlos) |
| Einstieg | ein S33D-Konto, dann der Agent | `docker compose up -d`, dann der Agent |

Tarife und Preise finden Sie auf der Seite [Preise](/de/pricing/). Der Server steht unter der Lizenz AGPL v3, der Agent unter der Lizenz Apache 2.0.

## HYPHA-Begriffe

- **Workspace**: Ihre Organisation in HYPHA. Mitglieder, Schlüssel, Monitore und Daten gehören zu einem Workspace.
- **Agent**: das Programm `hypha-agent`, das auf jeder Maschine installiert wird. Es sendet Metriken, Logs und Prüfungen und fragt die Geräte und APIs ab, die Sie ihm nennen.
- **Host**: eine überwachte Maschine. Ein SNMP-Gerät oder eine Cloud-Ressource erscheint ebenfalls als Host.
- **Monitor**: eine Regel, die Daten auswertet und ihren Zustand ändert (OK, Warnung, Alarm, keine Daten).
- **Gruppe**: eine Zeile eines Monitors, zum Beispiel `host:web-02` bei einem nach Host gruppierten Monitor.
