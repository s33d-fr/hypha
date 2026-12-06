---
id: configuration
path: /pl/docs/configuration/
title: Opis konfiguracji agenta
nav: Konfiguracja agenta
section: Instalacja agenta
order: 14
updated: 2026-12-04
description: "Każdy klucz hypha.yaml i conf.d: klucz, serwer, tagi, logi, procesy, sieć, kontrole, integracje, SNMP, działania, aktualizacje."
lead: Jeden plik główny, uzupełnienia w conf.d i polecenie, które sprawdza wszystko przed restartem.
---
## Gdzie mieszka konfiguracja

| System | Plik główny | Uzupełnienia |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` w kontenerze | zamontowany `/etc/hypha/conf.d/` |

Zasady odczytu:

- Pliki `conf.d/*.yaml` są czytane po pliku głównym, w kolejności alfabetycznej, i scalane klucz po kluczu: obiekt jest scalany, lista zastępuje listę, brakujący klucz zachowuje swoją wartość.
- Zmienne `HYPHA_API_KEY` i `HYPHA_URL` mają pierwszeństwo przed plikami.
- Nieczytelny lub nieprawidłowy plik zatrzymuje agenta: nigdy konfiguracja wczytana połowicznie. Nieznany klucz to tylko ostrzeżenie.

Przed każdym restartem:

```bash
sudo hypha-agent check-config
```

Polecenie pokazuje scaloną konfigurację z zamaskowanymi sekretami i wskazuje plik źródłowy każdego błędu.

## Klucze ogólne

| Klucz | Domyślnie | Przeznaczenie |
|---|---|---|
| `api_key` | (wymagany) | klucz przyjmowania danych, `hph_` i 40 znaków |
| `url` | `https://hypha.s33d.fr` | serwer przyjmujący dane; przy własnym hostingu Twój własny adres |
| `hostname` | nazwa systemowa | nazwa hosta w HYPHA |
| `language` | `fr` | Język lokalnego dziennika, `hypha-agent status` i innych poleceń: jeden z 22 kodów interfejsu (`en`, `de`, `ja`…); `HYPHA_LANG` go nadpisuje. Teksty wysyłane do HYPHA są w języku każdego użytkownika |
| `tags` | `{}` | tagi dodawane do wszystkiego, co wysyła agent; klucze `a-z 0-9 _ . - /` |
| `interval` | `15s` | odstęp między metrykami i kontrolami (minimum 1 s) |
| `tls_skip_verify` | `false` | wyłączaj sprawdzanie certyfikatów tylko dla serwera na własnym hostingu z certyfikatem wewnętrznym |
| `proxy` | (puste) | proxy HTTP; puste = zmienne `HTTPS_PROXY` i `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | bufor na dysku dla nieudanych wysyłek; po przekroczeniu limitu najstarsze są usuwane |

## Logi

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

Wiersz JSON jest dekodowany: `message` lub `msg` staje się komunikatem, `level` lub `severity` statusem, reszta trafia do atrybutów. Komunikat jest obcinany przy 32 KiB. Aby zmniejszyć wolumen po stronie serwera, zobacz także [filtry wykluczeń](/pl/docs/logs/#filtry-wyklucze-i-pr-bkowanie).

## Procesy, sieć, kontenery

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## Kontrole

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

Kontrole HTTP i TCP startują z hosta: widzą adresy wewnętrzne. Dla zaplanowanych testów z historią i asercjami zobacz [testy syntetyczne](/pl/docs/synthetics/).

## Integracje

Każda integracja włącza się sama po wykryciu swojego oprogramowania (`enabled: auto`), jest wymuszana (`true`) lub wyłączana (`false`). Jej stan widać w **Ustawienia › Agenci**: ok, brak, wyłączona albo napotkany błąd. Każdą opisano na stronach [Integracje](/pl/docs/integrations/), [Bazy danych](/pl/docs/databases/), [SNMP](/pl/docs/snmp/), [Chmury](/pl/docs/cloud/), [Wirtualizacja](/pl/docs/virtualization/), [Kubernetes](/pl/docs/kubernetes/), [AI i GPU](/pl/docs/ai-and-gpu/) oraz [Zbieranie ogólne](/pl/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: listy, które również sumują się między plikami `conf.d`).

### Kilka instancji

Aby odczytywać kilka celów jednej integracji (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata), podaj listę `instances`. Każdy wpis ma `name` (małe litery, cyfry, `-` i `_`), startuje od wartości domyślnych integracji i sumuje się między plikami `conf.d`. Jego dane niosą tag `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Metryki aplikacji i ślady

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Nasłuch poza pętlą zwrotną (loopback) wywołuje ostrzeżenie: otwiera port na sieć.

Odbiór syslog (`syslog:`, domyślnie wyłączony) opisano w [Zbieranie ogólne](/pl/docs/generic-collection/#odbi-r-syslog).

## Kanał sterowania, aktualizacje, działania

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

Działania są domyślnie wyłączone. Usługa samego agenta nigdy nie jest ruszana, niezależnie od listy. Nazwany skrypt musi mieć ścieżkę bezwzględną, należeć do roota i nie być zapisywalny ani dla grupy, ani dla innych; uruchamia się bez argumentów, a jego wyjście jest ograniczone do 64 KiB. Zobacz [Wyjaśnij i napraw](/pl/docs/explain-and-repair/) oraz [Flota i aktualizacje](/pl/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Wersje, profile i ustawienia SNMPv3 znajdziesz na stronie [SNMP](/pl/docs/snmp/). Sekrety SNMP zostają w konfiguracji agenta: nigdy nie trafiają na serwer.
