---
id: ci-forges
path: /pl/docs/ci-forges-and-business-apps/
title: "CI, forge, rejestry i aplikacje biznesowe: Jenkins, GitHub, Zot, Odoo"
nav: CI, forge i aplikacje biznesowe
section: Integracje
order: 29
updated: 2026-11-21
description: "Integracje agenta HYPHA dla Jenkinsa (API JSON), GitHuba i GitHub Enterprise Cloud (konektor tylko do odczytu), rejestru OCI Zot (rozszerzenie metryk) i Odoo (kondycja, wersja, workery): ustawienia, uprawnienia, metryki, kontrole, szablony monitorów."
lead: Nieudane buildy, rosnące kolejki, czerwone workflow, rejestr i ERP, odczytywane przez agenta tylko do odczytu.
---
## Zasada

Te integracje stosują zasady pozostałych ([Aplikacje i usługi](/pl/docs/applications-and-services/)): w trybie `auto` sonda, której oprogramowanie odpowiada pod zwykłym adresem, włącza się sama; adres lub konto ustawione w konfiguracji wyrażają zamiar, a błędy są zgłaszane od pierwszego uruchomienia. Gdy oprogramowanie zostało już zobaczone, jego kontrola `<name>.can_connect` przechodzi w stan krytyczny, jeśli przestaje odpowiadać. Kilka celów deklaruje się przez `instances` ([Konfiguracja](/pl/docs/configuration/)). Nigdy nic nie jest zapisywane: żaden build nie jest uruchamiany, żaden workflow powtarzany, żaden obraz wypychany, żadna baza Odoo otwierana.

Każda integracja ma swoje [szablony monitorów](/pl/docs/monitors/) (rodziny „CI et forges”, „Dépôts et registres”, „Applications métier”) i gotowy pulpit (**Pulpity › Katalog**).

## Jenkins

Agent czyta API JSON Jenkinsa co 60 sekund: `/api/json` (zadania i ich ostatnie buildy, foldery i projekty multibranch do trzech poziomów), `/queue/api/json` (kolejka buildów), `/computer/api/json` (executory i węzły) oraz, gdy zainstalowano wtyczkę Metrics, jej kontrole kondycji. W trybie `auto` sonda włącza się, gdy Jenkins odpowiada na `127.0.0.1:8080` (nagłówek `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Uprawnienia konta (strategia macierzowa): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Opcjonalnie: **Metrics/HealthCheck** (wtyczka Metrics) dla jej kontroli kondycji; **Agent/Connect** dla wolnego miejsca i czasu odpowiedzi węzła, które Jenkins pokazuje tylko z tym uprawnieniem. Agent/Connect pozwala także podłączyć agenta buildów: nadaj je tylko wtedy, gdy miejsce na dysku węzłów jest dla Ciebie ważniejsze niż to ryzyko.

| Metryka | Znaczenie |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | zadania śledzone, ostatni build nieudany, niestabilny, wyłączone, w toku |
| `jenkins.job.health` (`job`) | kondycja zadania (0 do 100, pogoda Jenkinsa) |
| `jenkins.job.last_build.duration` (`job`) | czas trwania ostatniego zakończonego buildu, w sekundach |
| `jenkins.job.last_success.age` (`job`) | czas od ostatniego udanego buildu |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | kolejka buildów: oczekujące, zablokowane, gotowe, oznaczone jako „stuck”, oczekiwanie najstarszego |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | executory, zajęte, bezczynne, udział zajętych (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | węzły i węzły offline |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | wolne miejsce i czas odpowiedzi węzła (uprawnienie Agent/Connect) |
| `jenkins.health_check` (`check`) | kontrole wtyczki Metrics (1 zdrowa, 0 w błędzie) |
| `jenkins.quieting_down` | 1, gdy przygotowywane jest wyłączenie |

Kontrole: `jenkins.can_connect`; `jenkins.job.status` dla każdego zadania (CRIT, gdy ostatni build się nie powiódł, WARN, gdy niestabilny lub przerwany; zadanie nigdy niebudowane lub wyłączone nie jest oceniane); `jenkins.node.status` dla każdego węzła (CRIT offline, WARN wyłączony przez administratora); `jenkins.queue` (WARN, gdy Jenkins oznacza buildy jako zablokowane, z przyczyną: „there are no nodes with the label…”); `jenkins.health` (CRIT, gdy kontrola wtyczki Metrics się nie powiedzie, WARN podczas przygotowanego wyłączenia).

Szablony: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Gotowy pulpit: **Jenkins**.

Przetestowano na Jenkins 2.580.2 LTS (obraz `jenkins/jenkins:lts-jdk21`, wtyczki Folders i Metrics), z kontem o powyższych uprawnieniach: zadania udane, nieudane, niestabilne i zagnieżdżone, build zablokowany z braku węzła z jego etykietą, węzeł nigdy niepodłączony (CRIT), Jenkins zatrzymany (CRIT, a potem powrót do zieleni).

## GitHub

Konektor tylko do odczytu do **github.com** lub **GitHub Enterprise Cloud** (`*.ghe.com`), zbudowany jak [konektory chmurowe](/pl/docs/cloud/): odpytuje go jeden agent, a jego metryki niosą nazwę tego agenta. Co `interval` (domyślnie 5 minut), dla każdego wymienionego repozytorium:

- domyślna gałąź (odczytywana ponownie co 6 godzin);
- ostatnie 100 uruchomień GitHub Actions: ostatnie zakończone uruchomienie każdego workflow na domyślnej gałęzi (pull requesty i tagi są pomijane), uruchomienia w kolejce i w toku;
- z tokenem, który na to pozwala: otwarte alerty Dependabot, code scanning i secret scanning (najwyżej 100 na rodzaj);
- limit API (`/rate_limit`, który nie liczy się do limitu).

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

Bez tokenu można czytać tylko repozytoria publiczne, a GitHub przyznaje **60 żądań na godzinę** publicznemu adresowi maszyny (dwa na repozytorium i na odpytanie): odstęp wynosi wtedy co najmniej 5 minut, a agent ostrzega, gdy wymienione repozytoria przekroczyłyby ten limit. Z tokenem (5000 żądań na godzinę) co najmniej jedna minuta. Zalecany token: **fine-grained token** ograniczony do śledzonych repozytoriów, tylko do odczytu: **Actions**, **Metadata**, a dla alertów **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Rodzaj alertów, którego token nie może czytać, jest pomijany i wymieniony w komunikacie `github.can_connect`.

| Metryka | Znaczenie |
|---|---|
| `github.workflows.failing` (`repo`) | workflow, których ostatnie uruchomienie na domyślnej gałęzi się nie powiodło |
| `github.workflow.run.duration` (`repo`, `workflow`) | czas trwania ostatniego zakończonego uruchomienia |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | uruchomienia w kolejce, w toku, oczekiwanie najstarszego uruchomienia w kolejce (sekundy) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | otwarte alerty według ważności (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | ujawnione sekrety, otwarte alerty |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | limit API |

Kontrole: `github.can_connect`; `github.workflow.status` dla każdego workflow (CRIT nieudany lub po przekroczeniu czasu, WARN anulowany lub oczekujący na działanie); `github.security` dla każdego repozytorium (CRIT, gdy otwarty jest alert krytyczny lub ujawniony sekret, WARN dla alertu o wysokiej ważności); `github.rate_limit` (WARN poniżej 10 % limitu, CRIT po wyczerpaniu). Własne workflow GitHuba (Dependabot, graf zależności) są nazywane swoją ścieżką (`dependabot/update-graph`).

Szablony: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Gotowy pulpit: **GitHub**.

Przetestowano na publicznym API github.com, bez tokenu, z repozytorium publicznym (workflow udane, dynamiczny workflow Dependabot). Token, alerty bezpieczeństwa i GitHub Enterprise Cloud opierają się na dokumentacji REST API GitHuba (wersja 2022-11-28) i jego formatach odpowiedzi, odtworzonych w testach agenta; nie zostały jeszcze odczytane na prawdziwym koncie.

## Zot

Rejestr OCI [Zot](https://zotregistry.dev) publikuje swoje metryki w formacie Prometheus przez rozszerzenie `metrics` (obraz pełny; obraz „minimal” go nie ma). W `config.json` Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Następnie profil `zot` [czytnika OpenMetrics](/pl/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metryka | Znaczenie |
|---|---|
| `zot.http.requests` (`code`, `method`) | żądania na sekundę |
| `zot.http.latency` (`method`) | opóźnienie (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | pobrania i wysłania obrazów na sekundę |
| `zot.repo.storage` (`repo`) | zajęte miejsce na repozytorium, w bajtach |
| `zot.storage.lock_latency` (`locktype`) | oczekiwanie na blokadę magazynu (histogram) |
| `zot.gc.duration` | odśmiecanie magazynu (summary) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | zadania w tle: kolejka, workery zajęte lub bezczynne |

Szablony: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Gotowy pulpit: **Zot**.

Przetestowano na Zot v2.1.23 (obraz `zot-linux-amd64`, w kontenerze): obraz wysłany, a potem pobrany, rejestr zatrzymany (`openmetrics.can_connect` CRIT, a potem powrót do zieleni).

## Odoo

Agent czyta Odoo (17 i nowsze) co 30 sekund, bez konta:

- `/web/health`; od Odoo 18 `?db_server_status=1` sprawdza także, czy serwer PostgreSQL odpowiada: jego awaria zwraca „fail”;
- wersję przez XML-RPC (`/xmlrpc/2/common`, metoda `version`), z powrotem do `/web/webclient/version_info`, gdy XML-RPC jest wyłączone lub usunięte;
- czas odpowiedzi każdego z nich;
- gdy url wskazuje samą maszynę: procesy Odoo w `/proc` (serwer master lub wielowątkowy, workery, proces gevent dla powiadomień na żywo) i ich pamięć rezydentna. Przy zainstalowanym `setproctitle` workery HTTP i cron są rozróżniane; bez niego (obraz oficjalny) są po prostu „worker”.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metryka | Znaczenie |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` lub `version_info`) | czas odpowiedzi, w milisekundach |
| `odoo.database.reachable` | 1, gdy serwer PostgreSQL Odoo odpowiada (Odoo 18 i nowsze) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | procesy i pamięć rezydentna według roli |
| `odoo.workers` | działające workery (tryb wieloprocesowy, `workers` > 0) |

Kontrole: `odoo.can_connect` (z wersją) i `odoo.health` (CRIT, gdy `/web/health` zwraca „fail”). Sam PostgreSQL śledzi [integracja PostgreSQL](/pl/docs/databases/).

Szablony: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Gotowy pulpit: **Odoo**.

Przetestowano na Odoo 19.0 (oficjalny obraz `odoo:19`, tryb wieloprocesowy z dwoma workerami HTTP i jednym cron, PostgreSQL 17): wersja odczytana przez XML-RPC, widziano pięć procesów (master, trzy workery, gevent), połączenia z bazą danych zabronione (`odoo.health` CRIT, a potem powrót do zieleni), Odoo zatrzymane (CRIT).
