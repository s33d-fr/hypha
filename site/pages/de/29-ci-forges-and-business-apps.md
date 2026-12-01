---
id: ci-forges
path: /de/docs/ci-forges-and-business-apps/
title: "CI, Forges, Registries und Business-Apps: Jenkins, GitHub, Zot, Odoo"
nav: CI, Forges und Business-Apps
section: Integrationen
order: 29
updated: 2026-11-21
description: "Integrationen des HYPHA-Agents für Jenkins (JSON-API), GitHub und GitHub Enterprise Cloud (schreibgeschützter Konnektor), die OCI-Registry Zot (Metrik-Erweiterung) und Odoo (Zustand, Version, Worker): Einstellungen, Berechtigungen, Metriken, Prüfungen, Monitor-Vorlagen."
lead: Fehlschlagende Builds, wachsende Queues, rote Workflows, die Registry und das ERP, vom Agent schreibgeschützt ausgelesen.
---
## Prinzip

Diese Integrationen folgen den Regeln der übrigen ([Anwendungen und Dienste](/de/docs/applications-and-services/)): Im Modus `auto` schaltet sich eine Sonde ein, deren Software unter der üblichen Adresse antwortet; eine in der Konfiguration gesetzte Adresse oder ein Konto erklärt die Absicht, und Fehler werden ab dem ersten Durchlauf gemeldet. Sobald die Software einmal gesehen wurde, wird ihre Prüfung `<name>.can_connect` kritisch, wenn sie nicht mehr antwortet. Mehrere Ziele werden mit `instances` deklariert ([Konfiguration](/de/docs/configuration/)). Es wird nie etwas geschrieben: kein Build gestartet, kein Workflow neu ausgeführt, kein Image gepusht, keine Odoo-Datenbank geöffnet.

Jede Integration hat ihre [Monitor-Vorlagen](/de/docs/monitors/) (Familien „CI et forges“, „Dépôts et registres“, „Applications métier“) und ihr fertiges Dashboard (**Dashboards › Katalog**).

## Jenkins

Der Agent liest die JSON-API von Jenkins alle 60 Sekunden: `/api/json` (Jobs und ihre letzten Builds, Ordner und Multibranch-Projekte bis zu drei Ebenen tief), `/queue/api/json` (Build-Queue), `/computer/api/json` (Executors und Nodes) und, wenn das Metrics-Plugin installiert ist, dessen Health Checks. Im Modus `auto` schaltet sich die Sonde ein, wenn ein Jenkins auf `127.0.0.1:8080` antwortet (Header `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Berechtigungen des Kontos (Matrix-Strategie): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Optional: **Metrics/HealthCheck** (Metrics-Plugin) für dessen Health Checks; **Agent/Connect** für freien Platz und Antwortzeit der Nodes, die Jenkins nur mit dieser Berechtigung anzeigt. Agent/Connect erlaubt auch, einen Build-Agent zu verbinden: Vergeben Sie sie nur, wenn Ihnen der Datenträgerplatz der Nodes wichtiger ist als dieses Risiko.

| Metrik | Bedeutung |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | verfolgte Jobs, letzter Build fehlgeschlagen, instabil, deaktiviert, laufend |
| `jenkins.job.health` (`job`) | Gesundheit des Jobs (0 bis 100, das Jenkins-Wetter) |
| `jenkins.job.last_build.duration` (`job`) | Dauer des letzten abgeschlossenen Builds, in Sekunden |
| `jenkins.job.last_success.age` (`job`) | Zeit seit dem letzten erfolgreichen Build |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | Build-Queue: wartend, blockiert, bereit, als „stuck“ markiert, Wartezeit des ältesten |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | Executors, ausgelastet, frei, Auslastungsanteil (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | Nodes und Offline-Nodes |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | freier Platz und Antwortzeit der Nodes (Berechtigung Agent/Connect) |
| `jenkins.health_check` (`check`) | Prüfungen des Metrics-Plugins (1 gesund, 0 fehlschlagend) |
| `jenkins.quieting_down` | 1, solange ein Herunterfahren vorbereitet wird |

Prüfungen: `jenkins.can_connect`; `jenkins.job.status` pro Job (CRIT, wenn der letzte Build fehlgeschlagen ist, WARN bei instabil oder abgebrochen; ein nie gebauter oder deaktivierter Job wird nicht bewertet); `jenkins.node.status` pro Node (CRIT offline, WARN von einem Administrator offline genommen); `jenkins.queue` (WARN, wenn Jenkins Builds als „stuck“ markiert, mit dem Grund: „there are no nodes with the label …“); `jenkins.health` (CRIT, wenn eine Prüfung des Metrics-Plugins fehlschlägt, WARN bei vorbereitetem Herunterfahren).

Vorlagen: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Fertiges Dashboard: **Jenkins**.

Getestet auf Jenkins 2.580.2 LTS (Image `jenkins/jenkins:lts-jdk21`, Plugins Folders und Metrics) mit einem Konto, das die oben genannten Berechtigungen besitzt: erfolgreiche, fehlgeschlagene, instabile und verschachtelte Jobs, ein Build, der mangels eines Nodes mit seinem Label hängt, ein nie verbundener Node (CRIT), Jenkins gestoppt (CRIT, dann wieder grün).

## GitHub

Schreibgeschützter Konnektor zu **github.com** oder **GitHub Enterprise Cloud** (`*.ghe.com`), gebaut wie die [Cloud-Konnektoren](/de/docs/cloud/): Ein einzelner Agent fragt ihn ab, und seine Metriken tragen den Namen dieses Agents. Alle `interval` (standardmäßig 5 Minuten), für jedes benannte Repository:

- der Standard-Branch (alle 6 Stunden erneut gelesen);
- die letzten 100 Läufe von GitHub Actions: der letzte abgeschlossene Lauf jedes Workflows auf dem Standard-Branch (Pull Requests und Tags bleiben außen vor), eingereihte und laufende Läufe;
- mit einem Token, der es erlaubt: offene Alarme von Dependabot, Code Scanning und Secret Scanning (höchstens 100 pro Art);
- das API-Kontingent (`/rate_limit`, das nicht auf das Kontingent angerechnet wird).

```yaml
integrations:
  github:
    repositories: [my-org/site, my-org/api]
    token: github_pat_…           # optional for a public repository
    # endpoint: https://api.my-company.ghe.com   # GitHub Enterprise Cloud (data residency)
    interval: 5m
    security: auto                # alerts read when the token allows it; false to skip them
    tags: {forge: github}
```

Ohne Token können nur öffentliche Repositories gelesen werden, und GitHub gewährt der öffentlichen Adresse der Maschine **60 Anfragen pro Stunde** (zwei pro Repository und Abfrage): Das Intervall beträgt dann mindestens 5 Minuten, und der Agent warnt, wenn die benannten Repositories dieses Kontingent überschreiten würden. Mit einem Token (5.000 Anfragen pro Stunde) mindestens eine Minute. Empfohlener Token: ein **Fine-grained Token**, beschränkt auf die verfolgten Repositories, schreibgeschützt: **Actions**, **Metadata** und für Alarme **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Eine Alarmart, die der Token nicht lesen kann, wird übersprungen und in der Nachricht von `github.can_connect` genannt.

| Metrik | Bedeutung |
|---|---|
| `github.workflows.failing` (`repo`) | Workflows, deren letzter Lauf auf dem Standard-Branch fehlgeschlagen ist |
| `github.workflow.run.duration` (`repo`, `workflow`) | Dauer des letzten abgeschlossenen Laufs |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | eingereihte Läufe, laufende Läufe, Wartezeit des ältesten eingereihten Laufs (Sekunden) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | offene Alarme nach Schweregrad (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | offengelegte Secrets, offene Alarme |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | API-Kontingent |

Prüfungen: `github.can_connect`; `github.workflow.status` pro Workflow (CRIT fehlgeschlagen oder Timeout, WARN abgebrochen oder wartet auf eine Aktion); `github.security` pro Repository (CRIT, wenn ein kritischer Alarm oder ein offengelegtes Secret offen ist, WARN bei einem Alarm mit hohem Schweregrad); `github.rate_limit` (WARN unter 10 % des Kontingents, CRIT bei Erschöpfung). Die eigenen Workflows von GitHub (Dependabot, Dependency Graph) werden mit ihrem Pfad benannt (`dependabot/update-graph`).

Vorlagen: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Fertiges Dashboard: **GitHub**.

Getestet auf der öffentlichen API von github.com, ohne Token, mit einem öffentlichen Repository (erfolgreiche Workflows, dynamischer Dependabot-Workflow). Der Token, die Sicherheitsalarme und GitHub Enterprise Cloud folgen der Dokumentation der GitHub-REST-API (Version 2022-11-28) und ihren Antwortformaten, die in den Agent-Tests nachgebildet sind; sie wurden auf einem echten Konto noch nicht gelesen.

## Zot

Die OCI-Registry [Zot](https://zotregistry.dev) veröffentlicht ihre Metriken im Prometheus-Format über ihre Erweiterung `metrics` (vollständiges Image; das „minimal“-Image hat sie nicht). In der `config.json` von Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Dann das Profil `zot` des [OpenMetrics-Readers](/de/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrik | Bedeutung |
|---|---|
| `zot.http.requests` (`code`, `method`) | Anfragen pro Sekunde |
| `zot.http.latency` (`method`) | Latenz (Histogramm: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | Image-Downloads und -Uploads pro Sekunde |
| `zot.repo.storage` (`repo`) | belegter Platz pro Repository, in Bytes |
| `zot.storage.lock_latency` (`locktype`) | Wartezeit auf Speichersperren (Histogramm) |
| `zot.gc.duration` | Garbage Collection des Speichers (Summary) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | Hintergrundaufgaben: Queue, ausgelastete oder freie Worker |

Vorlagen: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Fertiges Dashboard: **Zot**.

Getestet auf Zot v2.1.23 (Image `zot-linux-amd64`, in einem Container): ein Image gepusht und dann gepullt, die Registry gestoppt (`openmetrics.can_connect` CRIT, dann wieder grün).

## Odoo

Der Agent liest Odoo (17 und neuer) alle 30 Sekunden, ohne Konto:

- `/web/health`; seit Odoo 18 prüft `?db_server_status=1` zusätzlich, ob der PostgreSQL-Server antwortet: Sein Ausfall liefert „fail“;
- die Version über XML-RPC (`/xmlrpc/2/common`, Methode `version`), mit Rückfall auf `/web/webclient/version_info`, wenn XML-RPC deaktiviert oder entfernt ist;
- die Antwortzeit jeder dieser Abfragen;
- wenn die URL auf die Maschine selbst zeigt: die Odoo-Prozesse in `/proc` (Master oder Threaded Server, Worker, Gevent-Prozess für Live-Benachrichtigungen) und ihr resident belegter Speicher. Mit installiertem `setproctitle` werden HTTP- und Cron-Worker unterschieden; ohne (offizielles Image) heißen sie „worker“.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrik | Bedeutung |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` oder `version_info`) | Antwortzeit, in Millisekunden |
| `odoo.database.reachable` | 1, wenn der PostgreSQL-Server von Odoo antwortet (Odoo 18 und neuer) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | Prozesse und resident belegter Speicher pro Rolle |
| `odoo.workers` | laufende Worker (Multiprozess-Modus, `workers` > 0) |

Prüfungen: `odoo.can_connect` (mit der Version) und `odoo.health` (CRIT, wenn `/web/health` „fail“ liefert). PostgreSQL selbst wird von der [PostgreSQL-Integration](/de/docs/databases/) verfolgt.

Vorlagen: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Fertiges Dashboard: **Odoo**.

Getestet auf Odoo 19.0 (offizielles Image `odoo:19`, Multiprozess-Modus mit zwei HTTP-Workern und einem Cron, PostgreSQL 17): Version über XML-RPC gelesen, fünf Prozesse gesehen (Master, drei Worker, Gevent), Verbindungen zur Datenbank untersagt (`odoo.health` CRIT, dann wieder grün), Odoo gestoppt (CRIT).
