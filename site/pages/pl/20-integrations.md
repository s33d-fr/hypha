---
id: integrations
path: /pl/docs/integrations/
title: Integracje systemowe, WWW i pocztowe
nav: System, WWW i poczta
section: Integracje
order: 20
updated: 2026-12-02
description: "Integracje agenta HYPHA: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certyfikaty, SMART, czujniki, zegar, aktualizacje, timery systemd, VirtualBox, Btrfs, NFS."
lead: Agent rozpoznaje zainstalowane oprogramowanie i zbiera jego metryki, z nazwami zgodnymi z Datadog. Większość integracji włącza się sama.
---
## Jak to działa

- `enabled: auto`: integracja włącza się po pierwszym udanym odczycie. Oprogramowanie nieobecne: stan „brak”, bez kontroli, nowa próba co 10 minut.
- `enabled: true` wymusza integrację, `enabled: false` ją wyłącza.
- Każda integracja publikuje kontrolę `<name>.can_connect` i nigdy nie psuje agenta, jeśli brakuje narzędzia.
- Stan każdej z nich widać w **Ustawienia › Agenci**.

Ustawienia wpisuje się pod `integrations.<name>` w [konfiguracji](/pl/docs/configuration/). Bazy danych mają własną stronę: [Bazy danych](/pl/docs/databases/).

## Serwery WWW i load balancery

| Integracja | Źródło | Główne metryki | Aktywacja |
|---|---|---|---|
| `nginx` | strona `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` i `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | gniazdo administracyjne (`show stat`) lub strona CSV | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | liczniki wydajności | `iis.requests_per_s`, `iis.current_connections` | auto |

W przypadku nginx udostępnij stronę statusu wyłącznie dla pętli zwrotnej (loopback):

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Logi dostępowe nginx, Apache i HAProxy są parsowane przy wpływie: metoda, ścieżka, kod HTTP, czas trwania, adres klienta. Zobacz [Logi](/pl/docs/logs/#parsowanie-przy-wp-ywie).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn i Supervisor, a także PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper i Ceph mają dedykowane sondy: zobacz [Aplikacje i usługi](/pl/docs/applications-and-services/).

Jenkins, GitHub (i GitHub Enterprise Cloud), rejestr Zot i Odoo: zobacz [CI, forge i aplikacje biznesowe](/pl/docs/ci-forges-and-business-apps/).

## DNS

`bind` czyta kanał statystyk JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`), a w przeciwnym razie `rndc status`. Metryki: `bind.queries` według typu, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` dla każdej strefy, `bind.recursive_clients`.

Pi-hole, AdGuard Home i Unbound, a także Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg i restic mają własną stronę: [Sieć, magazyny i kopie zapasowe](/pl/docs/network-storage-backups/).

Freebox i Livebox (odczyt routera tylko do odczytu) oraz obrona hosta (porty nasłuchujące, nieudane uwierzytelnienia, sondowanie WWW) mają własną stronę: [Routery i obrona](/pl/docs/boxes-and-defense/).

## Poczta

| Integracja | Źródło | Metryki i kontrole |
|---|---|---|
| `postfix` | `postqueue -j` i logi dostarczania | `postfix.queue.size` dla każdej kolejki (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | lokalna strona `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` według akcji, `rspamd.connections` |
| `exchange` (Windows) | liczniki wydajności | `exchange.queue.<state>` dla każdego magazynu transportowego, `exchange.database.mounted` (i kontrola), `exchange.imap.connections`; kontrole wiadomości zatrutych i zawieszonych |

Aby sprawdzić pocztę od końca do końca (baner SMTP, IMAP, wysłanie i pobranie, SPF, DKIM, DMARC, listy blokad), zobacz [testy syntetyczne poczty](/pl/docs/synthetics/#poczta).

## Bezpieczeństwo i dostęp

- `openvpn`: pliki statusu (serwer: połączeni klienci; klient: przepustowość tunelu): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Plik zamrożony przez 10 minut ustawia `openvpn.can_connect` w stan krytyczny.
- `fail2ban`: `fail2ban-client status`, odczytywane co 5 minut: `fail2ban.banned`, `fail2ban.failed` dla każdego jail.
- Logi uwierzytelniania: wiersze `sshd`, `sudo`, `su` i `fail2ban` są analizowane przy wpływie (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Opiera się na nich szablon „Atak brute-force na SSH”.
- `ssh`: dostępność i baner serwerów SSH, bez uwierzytelniania (agent czyta baner, wysyła własny i zamyka połączenie; serwer odnotowuje w logach połączenie zamknięte przed uwierzytelnieniem). Jedna kontrola `ssh.can_connect` na cel: krytyczna, jeśli port nie odpowiada lub nie mówi SSH, ostrzeżenie, jeśli baner nie pasuje do `expect_banner` lub zapowiada protokół 1; metryka `ssh.response_time`. Nieaktywna, dopóki nie podasz celów:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: REST API menedżera Wazuh (port 55000), z kontem API o roli `readonly` (`url`, `username`, `password`, `insecure: true` dla jego certyfikatu samopodpisanego). Demony menedżera (`wazuh.manager.daemons`: krytyczny, jeśli analysisd, remoted, wazuh-db, modulesd… jest zatrzymany), agenci według stanu połączenia (`wazuh.agents`, tag `status`), zdarzenia odebrane, przetworzone i odrzucone, zapisane alerty, zajętość kolejek analysisd i remoted, sesje i bajty remoted.
- `suricata`: plik `eve.json` (domyślnie `/var/log/suricata/eve.json`), śledzony w miarę jego wzrostu: ostatni rekord `stats` (pakiety przechwycone i odrzucone, udział odrzuceń `suricata.capture.drop_rate`, dekodowanie, przepływy, TCP, detekcja, przepływy według protokołu aplikacyjnego, pamięć) oraz alerty liczone według ważności i akcji (`suricata.alerts`). Kontrola `suricata.can_read`: krytyczna, jeśli ostatni rekord `stats` jest starszy niż `stale_after` (5 min; Suricata zatrzymana lub brak `stats` w typach `eve-log`). Przy pierwszym przebiegu czytane są tylko ostatnie 4 MiB pliku.

## Certyfikaty

`x509` obserwuje certyfikaty zainstalowane na hoście: `tls.cert.days_left` i kontrolę `tls.cert.expiry` (ostrzeżenie poniżej 21 dni, stan krytyczny poniżej 7 dni), odczyt co godzinę.

- Ścieżki czytane domyślnie: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Wykrywanie (`discover`, domyślnie włączone): certyfikaty zadeklarowane przez Apache, nginx, Postfix, Dovecot i HAProxy.
- Windows: magazyn komputera (`stores: [My]`), bez certyfikatów zastąpionych nowszym lub wygasłych od ponad 30 dni.

Strona **Certyfikaty** w interfejsie zbiera wszystkie certyfikaty zebrane przez agentów i testy syntetyczne, posortowane według daty wygaśnięcia.

## Sprzęt i system

| Integracja | Źródło | Metryki i kontrole |
|---|---|---|
| `smart` | `smartctl`, co 30 min, bez wybudzania uśpionego dysku | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` lub `ntpq`; `w32tm` w Windows | `ntp.offset`, kontrola `ntp.in_sync` |
| `updates` | pamięć podręczna menedżera pakietów (bez `apt update`), odczyt co godzinę | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: kontrola `windows.updates.pending` |
| `systemd_timers` | `systemctl` | kontrola `systemd.timer`: krytyczna, jeśli ostatnie uruchomienie się nie powiodło, ostrzeżenie, jeśli aktywny timer nie uruchomił się przez dwa okresy |
| `virtualbox` | `VirtualBox.xml` kont i procesy | `virtualbox.vms.running`, `.total`, kontrola `virtualbox.vm.running` dla maszyn wirtualnych z autostartem |
| `btrfs` | `/sys/fs/btrfs` (liczniki błędów: jądro 5.14 i nowsze, w przeciwnym razie `btrfs device stats`) | dla każdego zamontowanego systemu plików: `btrfs.allocated`, `.used`, `.usage` według typu (`usage_type`) i profilu (`replication_type`), `btrfs.unallocated` i `.unallocated.pct`, `btrfs.device.errors`; kontrola `btrfs.health`: krytyczna, jeśli brakuje urządzenia, ostrzeżenie, jeśli liczniki błędów są niezerowe |
| `nfs` | klient: `/proc/1/mountstats`; serwer: `/proc/net/rpc/nfsd` | klient, dla każdego montowania: operacje, bajty odczytane i zapisane, średnie czasy odpowiedzi i wykonania, retransmisje, przekroczenia czasu, użycie; kontrola `nfs.mount` (krytyczna, jeśli `statfs` nie odpowiada w czasie `timeout`, 5 s: zawieszone montowanie). Serwer: wątki nfsd, wywołania RPC i wywołania błędne, bajty, operacje według wersji, eksporty; kontrola `nfs.server` |

Serwer NFS w kontenerze trzyma swoje statystyki we własnej przestrzeni nazw sieci: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` zawęża śledzone montowania (wzorce).

## Procesy, porty i strony

Bez żadnej specjalnej integracji agent może także sprawdzać:

- obecność procesu (`checks.processes`): kontrola `process.up` i metryka `process.count`;
- stronę HTTP (`checks.http`) lub port TCP (`checks.tcp`), z sieci hosta.

## Własne metryki

Agent nasłuchuje StatsD w formacie DogStatsD na `127.0.0.1:8125/udp`, agreguje w 15-sekundowych oknach i wysyła wszystko jako zwykłe metryki:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Dla aplikacji, która już publikuje metryki OpenMetrics, skryptów lub programów kontrolnych (wtyczki) albo logów wysyłanych przez syslog, zobacz [Zbieranie ogólne](/pl/docs/generic-collection/).

Liczniki (`c`) stają się sumami, wskaźniki (`g`) wartościami, timery (`ms`, `h`) rozkładami (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Dla metryk OpenTelemetry zobacz [Ślady](/pl/docs/traces/).
