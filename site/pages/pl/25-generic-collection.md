---
id: generic-collection
path: /pl/docs/generic-collection/
title: "Zbieranie ogólne: OpenMetrics, wtyczki i syslog"
nav: OpenMetrics, wtyczki, syslog
section: Integracje
order: 25
updated: 2026-11-23
description: Czytnik OpenMetrics agenta HYPHA i jego profile, wtyczki (skrypty i programy kontrolne) uruchamiane przez agenta, odbiór syslog z urządzeń sieciowych.
lead: "Trzy silniki do monitorowania tego, co nie ma dedykowanej integracji: dowolne oprogramowanie publikujące metryki w formacie OpenMetrics, Twoje skrypty i programy kontrolne oraz logi wysyłane przez syslog."
---
## Czytnik OpenMetrics

Agent czyta strony `/metrics` w formacie ekspozycji Prometheus (tekst 0.0.4) lub OpenMetrics 1.0 (tekst). Jeden wpis na cel, pod `integrations.openmetrics`:

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

Listy z kilku plików `conf.d` sumują się: jeden plik na aplikację. Inne nagłówki wpisuje się w `headers`; `username` i `password` dają uwierzytelnianie podstawowe. Wartości nagłówków i hasła nigdy nie są pokazywane przez `hypha-agent check-config`.

### Jak tłumaczone są metryki

| Typ Prometheus | Co otrzymuje HYPHA |
|---|---|
| gauge, unknown | wartość bez zmian |
| counter | tempo na sekundę (`byte_per_second` dla `_bytes`), nic przy pierwszym odczycie ani po resecie |
| histogram | `<name>.count` i `<name>.sum` (tempa), `<name>.avg`, percentyle `<name>.p50`, `.p95`, `.p99` szacowane jak `histogram_quantile`; kubełki z `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` i każdy opublikowany kwantyl (`0.5` → `p50`, `0.999` → `p99_9`) |

Nazwa w HYPHA: `<namespace>.<name>` (counter traci przyrostek `_total`) lub `<namespace>.<rename>`. Etykiety Prometheus spoza `labels` są odrzucane, a serie różniące się tylko nimi są **sumowane** (na przykład `node_cpu_seconds_total` bez etykiety `cpu` daje czas wszystkich rdzeni). Każda seria niesie `instance_name` i `endpoint`.

### Ochrona przed kardynalnością

Powyżej `max_series` serii dla celu (domyślnie 2000) agent zachowuje pierwsze w kolejności alfabetycznej, odrzuca resztę, zgłasza to w stanie agenta i w logu oraz publikuje `openmetrics.series.dropped`. Szablon monitora „OpenMetrics series cap reached” ostrzega, gdy stan się utrzymuje.

### Profile wbudowane

Profil wnosi port, ścieżkę, wybrane metryki, ich nazwy i przydatne etykiety. To, co dodaje wpis (`metrics`, `rename`, `labels`, `tags`), uzupełnia profil.

| Profil | Port | Metryki (przestrzeń nazw) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` według trybu, `node.memory.*`, `node.filesystem.*` według punktu montowania, `node.network.*` i `node.disk.*` według urządzenia, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` według kodu, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Dwadzieścia dziewięć kolejnych profili (Consul, Vault, etcd, Traefik, Kafka przez eksporter JMX, GitLab, Argo CD…) opisano w [Oprogramowanie udostępniające Prometheus](/pl/docs/prometheus-software/).

### Kontrola i metryki agenta

- `openmetrics.can_connect`: krytyczna, gdy cel nie odpowiada, odpowiada błędem lub zwraca nieczytelną ekspozycję (format protobuf nie jest czytany).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` dla każdego celu.

## Wtyczki

Wtyczka to program lub skrypt kontrolny: zwraca kod wyjścia (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), wiersz tekstu i, po `|`, dane wydajnościowe. Agent uruchamia ją w regularnych odstępach i zamienia na kontrolę i metryki:

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- Kod wyjścia 0, 1, 2, 3: kontrola `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, oznaczona tagiem `plugin` (nazwa wpisu), z tekstem wtyczki. Każdy inny kod liczy się jako UNKNOWN, przekroczenie czasu jako CRITICAL.
- Dane wydajnościowe (`'label'=value[unit];warn;crit;min;max`): metryka `plugin.perfdata` z tagiem `perf_label`, a także `plugin.perfdata.warn`, `.crit`, `.min`, `.max`, gdy wtyczka je podaje. Konwertowane jednostki: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` je wyłącza.
- `plugin.duration`: czas trwania każdego uruchomienia.

Wtyczki napisane już dla innych narzędzi monitorujących stosują tę konwencję i działają bez zmian. Zwykłe pakiety: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), otwarte repozytorium `centreon-plugins` (Perl, z `libjson-xs-perl`).

### Bezpieczeństwo

- Polecenia pochodzą **wyłącznie** z plików konfiguracyjnych hosta. Serwer HYPHA nie może ich ani wysłać, ani zmienić.
- W Linuksie agent odmawia uruchomienia czegokolwiek, jeśli plik deklarujący wtyczki lub sam plik wykonywalny nie należy do roota albo pozostaje zapisywalny dla swojej grupy lub dla wszystkich (kontrola UNKNOWN to zgłasza).
- Wykonanie bezpośrednie, bez powłoki: `$`, `*`, `|` lub `;` pozostają zwykłymi znakami. Sama nazwa wtyczki jest wyszukiwana w `/usr/lib/hypha/plugins`, potem w katalogach, w których instalują ją powyższe pakiety (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), nigdy w `PATH`.
- Ograniczone środowisko (systemowy `PATH`, `LANG=C`), bez zmiennych agenta; wyjście ograniczone do 64 KiB; po przekroczeniu czasu wtyczka i jej procesy potomne są zatrzymywane; najwyżej cztery wtyczki naraz.
- W Windows: wymagana ścieżka bezwzględna; chroń katalog konfiguracji agenta jego uprawnieniami (tylko administratorzy).

Agenci sprzed wersji 0.14.0 czytają te wpisy pod kluczem `integrations.nagios`; agent nadal go czyta, a serwer zapisuje ich wyniki pod powyższymi nazwami.

## Odbiór syslog

Agent może odbierać logi z Twoich urządzeń (firewalli, przełączników, routerów, NAS-ów, drukarek) i serwerów. **Domyślnie wyłączony.**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- Formaty: RFC 3164 (BSD) i RFC 5424, znaczniki czasu ISO 8601 z rsyslog; przez TCP ramki z prefiksem długości (octet counting, RFC 6587) lub zakończone znakiem nowej linii. Wiersz niepasujący do żadnego formatu zachowuje cały swój tekst.
- Agent nie otwiera żadnego firewalla: otwórz port samodzielnie i tylko dla swoich urządzeń. Port 80 jest odrzucany.
- Każdy wiersz staje się logiem HYPHA: źródło `syslog`, usługa = nazwa aplikacji (w przeciwnym razie `syslog`), status z ważności (0 `emergency` … 7 `debug`), tag `syslog_host` = nazwa hosta z nagłówka, w przeciwnym razie adres nadawcy. Atrybuty: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Zachowywany jest czas odbioru (zegar urządzenia może być błędny).
- Modele parsowania: `parsers` wskazuje, według adresu, sieci lub nazwy hosta, model, który serwer stosuje przy wpływie (atrybut `syslog.parser`). Dostarczany: `kv`, który rozdziela pary `key=value` (`action=deny srcip=203.0.113.9` staje się `@action`, `@srcip`). Zwykłe parsery (sshd, sudo, dostęp HTTP) również obowiązują.
- Metryki: `syslog.messages` według `syslog_host` (0 dla nadawcy widzianego w ostatnich 24 godzinach, który zamilkł), `syslog.dropped` według przyczyny, `syslog.connections`; kontrola `syslog.can_receive`.

Odebrane logi przeszukuje się jak pozostałe: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modele dla firewalli i routerów (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): zobacz [Urządzenia sieciowe i zabezpieczające (syslog)](/pl/docs/syslog-devices/).

## Szablony monitorów i pulpity

Rodzina **Collecte générique** katalogu monitorów: cel OpenMetrics nieosiągalny, osiągnięty limit serii, wtyczka alarmująca, odbiór syslog w błędzie, milczące urządzenie syslog, odrzucone wiersze syslog, poważne błędy odebrane przez syslog.

[Katalog pulpitów](/pl/docs/metrics/#katalog-gotowych-pulpit-w) oferuje „Cibles OpenMetrics”, „node_exporter (système Linux)”, „Serveur Prometheus”, „Greffons” i „Journaux reçus par syslog”.
