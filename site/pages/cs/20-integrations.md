---
id: integrations
path: /cs/docs/integrations/
title: Integrace systému, webu a pošty
nav: Systém, web a pošta
section: Integrace
order: 20
updated: 2026-12-02
description: "Integrace agenta HYPHA: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certifikáty, SMART, senzory, hodiny, aktualizace, časovače systemd, VirtualBox, Btrfs, NFS."
lead: Agent rozpozná nainstalovaný software a sbírá jeho metriky s názvy kompatibilními s Datadogem. Většina integrací se zapne sama.
---
## Jak to funguje

- `enabled: auto`: integrace se zapne po prvním úspěšném čtení. Software chybí: stav „nepřítomná“, žádná kontrola, nový pokus každých 10 minut.
- `enabled: true` integraci vynutí, `enabled: false` ji vypne.
- Každá integrace publikuje kontrolu `<name>.can_connect` a nikdy agenta nerozbije, pokud nástroj chybí.
- Stav každé z nich se zobrazuje v **Nastavení › Agenti**.

Nastavení patří pod `integrations.<name>` v [konfiguraci](/cs/docs/configuration/). Databáze mají vlastní stránku: [Databáze](/cs/docs/databases/).

## Webové servery a vyvažovače zátěže

| Integrace | Zdroj | Hlavní metriky | Aktivace |
|---|---|---|---|
| `nginx` | stránka `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` a `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | administrační socket (`show stat`) nebo stránka CSV | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | čítače výkonu | `iis.requests_per_s`, `iis.current_connections` | auto |

U nginxu zpřístupněte stavovou stránku jen na loopbacku:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Přístupové záznamy nginxu, Apache a HAProxy se zpracovávají při příchodu: metoda, cesta, kód HTTP, doba trvání, adresa klienta. Viz [Záznamy](/cs/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn a Supervisor, stejně jako PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper a Ceph, mají vlastní sondy: viz [Aplikace a služby](/cs/docs/applications-and-services/).

Jenkins, GitHub (a GitHub Enterprise Cloud), registr Zot a Odoo: viz [CI, forge a podnikové aplikace](/cs/docs/ci-forges-and-business-apps/).

## DNS

`bind` čte statistický kanál JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`), jinak `rndc status`. Metriky: `bind.queries` podle typu, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` podle zóny, `bind.recursive_clients`.

Pi-hole, AdGuard Home a Unbound, stejně jako Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg a restic, mají vlastní stránku: [Síť, úložiště a zálohy](/cs/docs/network-storage-backups/).

Freebox a Livebox (čtení routeru jen pro čtení) a obrana hostitele (naslouchající porty, selhání ověření, sondování webu) mají vlastní stránku: [Routery a obrana](/cs/docs/boxes-and-defense/).

## Pošta

| Integrace | Zdroj | Metriky a kontroly |
|---|---|---|
| `postfix` | `postqueue -j` a záznamy o doručení | `postfix.queue.size` podle fronty (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | místní stránka `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` podle akce, `rspamd.connections` |
| `exchange` (Windows) | čítače výkonu | `exchange.queue.<state>` podle transportního úložiště, `exchange.database.mounted` (a kontrola), `exchange.imap.connections`; kontroly otrávených a pozastavených zpráv |

Chcete-li ověřit poštu od začátku do konce (banner SMTP, IMAP, odeslání a následné vyzvednutí, SPF, DKIM, DMARC, blocklisty), viz [syntetické testy pošty](/cs/docs/synthetics/#mail).

## Zabezpečení a přístup

- `openvpn`: stavové soubory (server: připojení klienti; klient: propustnost tunelu): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Soubor, který se 10 minut nemění, přepne `openvpn.can_connect` na kritický stav.
- `fail2ban`: `fail2ban-client status`, čteno každých 5 minut: `fail2ban.banned`, `fail2ban.failed` podle jailu.
- Záznamy o ověřování: řádky `sshd`, `sudo`, `su` a `fail2ban` se analyzují při příchodu (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Opírá se o ně šablona „Útok hrubou silou na SSH“.
- `ssh`: dostupnost a banner serverů SSH bez ověření (agent přečte banner, odešle svůj a spojení zavře; server zaznamená spojení uzavřené před ověřením). Jedna kontrola `ssh.can_connect` na cíl: kritická, pokud port neodpovídá nebo nemluví SSH, upozornění, pokud banner neodpovídá `expect_banner` nebo oznamuje protokol 1; metrika `ssh.response_time`. Dokud nezadáte cíle, je neaktivní:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: API REST správce Wazuh (port 55000) s účtem API s rolí `readonly` (`url`, `username`, `password`, `insecure: true` pro jeho certifikát podepsaný sám sebou). Démoni správce (`wazuh.manager.daemons`: kritické, je-li zastaven analysisd, remoted, wazuh-db, modulesd…), agenti podle stavu spojení (`wazuh.agents`, štítek `status`), přijaté, zpracované a zahozené události, zapsané výstrahy, využití front analysisd a remoted, relace a bajty remoted.
- `suricata`: soubor `eve.json` (výchozí `/var/log/suricata/eve.json`), sledovaný při růstu: poslední záznam `stats` (zachycené a zahozené pakety, podíl zahozených `suricata.capture.drop_rate`, dekódování, toky, TCP, detekce, toky podle aplikačního protokolu, paměť) a výstrahy počítané podle závažnosti a akce (`suricata.alerts`). Kontrola `suricata.can_read`: kritická, je-li poslední záznam `stats` starší než `stale_after` (5 min; Suricata zastavena nebo `stats` chybí v typech `eve-log`). Při prvním průchodu se čte jen posledních 4 MiB souboru.

## Certifikáty

`x509` sleduje certifikáty nainstalované na hostiteli: `tls.cert.days_left` a kontrola `tls.cert.expiry` (upozornění pod 21 dní, kritický stav pod 7 dní), čteno každou hodinu.

- Ve výchozím stavu čtené cesty: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Zjišťování (`discover`, ve výchozím stavu zapnuté): certifikáty deklarované Apache, nginxem, Postfixem, Dovecotem a HAProxy.
- Windows: úložiště počítače (`stores: [My]`), bez certifikátů nahrazených novějším nebo expirovaných před více než 30 dny.

Stránka **Certifikáty** v rozhraní shromažďuje všechny certifikáty získané agenty a syntetickými testy, seřazené podle vypršení platnosti.

## Hardware a systém

| Integrace | Zdroj | Metriky a kontroly |
|---|---|---|
| `smart` | `smartctl`, každých 30 min, bez probouzení spícího disku | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` nebo `ntpq`; `w32tm` ve Windows | `ntp.offset`, kontrola `ntp.in_sync` |
| `updates` | mezipaměť správce balíčků (bez `apt update`), čteno každou hodinu | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: kontrola `windows.updates.pending` |
| `systemd_timers` | `systemctl` | kontrola `systemd.timer`: kritická, pokud poslední běh selhal, upozornění, pokud aktivní časovač neběžel dvě periody |
| `virtualbox` | `VirtualBox.xml` účtů a procesy | `virtualbox.vms.running`, `.total`, kontrola `virtualbox.vm.running` pro virtuální stroje s automatickým spuštěním |
| `btrfs` | `/sys/fs/btrfs` (čítače chyb: jádro 5.14 a novější, jinak `btrfs device stats`) | pro každý připojený souborový systém: `btrfs.allocated`, `.used`, `.usage` podle typu (`usage_type`) a profilu (`replication_type`), `btrfs.unallocated` a `.unallocated.pct`, `btrfs.device.errors`; kontrola `btrfs.health`: kritická, pokud zařízení chybí, upozornění, pokud čítače chyb nejsou nulové |
| `nfs` | klient: `/proc/1/mountstats`; server: `/proc/net/rpc/nfsd` | klient, pro každé připojení: operace, přečtené a zapsané bajty, průměrné doby odezvy a provedení, opakovaná odeslání, vypršení časového limitu, využití; kontrola `nfs.mount` (kritická, pokud `statfs` neodpoví během `timeout`, 5 s: zaseknuté připojení). Server: vlákna nfsd, volání RPC a chybná volání, bajty, operace podle verze, exporty; kontrola `nfs.server` |

Server NFS v kontejneru uchovává své statistiky ve vlastním síťovém jmenném prostoru: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` omezuje sledovaná připojení (vzory).

## Procesy, porty a stránky

I bez jakékoli konkrétní integrace může agent také kontrolovat:

- že proces běží (`checks.processes`): kontrola `process.up` a metrika `process.count`;
- stránku HTTP (`checks.http`) nebo port TCP (`checks.tcp`) ze sítě hostitele.

## Vaše vlastní metriky

Agent naslouchá StatsD ve formátu DogStatsD na `127.0.0.1:8125/udp`, agreguje po 15 sekundách a vše odesílá jako běžné metriky:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Pro aplikaci, která již publikuje metriky OpenMetrics, kontrolní skripty či programy (pluginy) nebo záznamy odesílané přes syslog viz [Obecný sběr](/cs/docs/generic-collection/).

Čítače (`c`) se stanou součty, měřidla (`g`) hodnotami, časovače (`ms`, `h`) rozděleními (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Metriky OpenTelemetry viz [Trasy](/cs/docs/traces/).
