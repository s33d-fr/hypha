---
id: integrations
path: /ro/docs/integrations/
title: Integrări de sistem, web și e-mail
nav: Sistem, web și e-mail
section: Integrări
order: 20
updated: 2026-12-02
description: Integrările agentului HYPHA: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certificate, SMART, senzori, ceas, actualizări, temporizatoare systemd, VirtualBox, Btrfs, NFS.
lead: Agentul recunoaște software-ul instalat și colectează metricile lui, cu nume compatibile Datadog. Majoritatea integrărilor se activează singure.
---
## Cum funcționează

- `enabled: auto`: integrarea se activează după o primă citire reușită. Software absent: starea „absentă”, nicio verificare, o nouă încercare la fiecare 10 minute.
- `enabled: true` forțează integrarea, `enabled: false` o dezactivează.
- Fiecare integrare publică o verificare `<name>.can_connect` și nu strică niciodată agentul dacă unealta lipsește.
- Starea fiecăreia apare în **Setări › Agenți**.

Setările se pun sub `integrations.<name>` în [configurație](/ro/docs/configuration/). Bazele de date au pagina lor: [Baze de date](/ro/docs/databases/).

## Servere web și echilibratoare de încărcare

| Integrare | Sursă | Metrici principale | Activare |
|---|---|---|---|
| `nginx` | pagina `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` și `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | socket de administrare (`show stat`) sau pagină CSV | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | contoare de performanță | `iis.requests_per_s`, `iis.current_connections` | auto |

Pentru nginx, deschide pagina de stare doar către loopback:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Jurnalele de acces nginx, Apache și HAProxy sunt analizate la sosire: metodă, cale, cod HTTP, durată, adresa clientului. Vezi [Jurnale](/ro/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn și Supervisor, precum și PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper și Ceph au sondele lor dedicate: vezi [Aplicații și servicii](/ro/docs/applications-and-services/).

Jenkins, GitHub (și GitHub Enterprise Cloud), registrul Zot și Odoo: vezi [CI, forje și aplicații de afaceri](/ro/docs/ci-forges-and-business-apps/).

## DNS

`bind` citește canalul de statistici JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`), altfel `rndc status`. Metrici: `bind.queries` pe tip, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` pe zonă, `bind.recursive_clients`.

Pi-hole, AdGuard Home și Unbound, precum și Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg și restic au pagina lor: [Rețea, stocare și copii de siguranță](/ro/docs/network-storage-backups/).

Freebox și Livebox (routerele sunt citite doar în citire) și apărarea gazdei (porturi care ascultă, eșecuri de autentificare, sondări web) au pagina lor: [Routere și apărare](/ro/docs/boxes-and-defense/).

## E-mail

| Integrare | Sursă | Metrici și verificări |
|---|---|---|
| `postfix` | `postqueue -j` și jurnalele de livrare | `postfix.queue.size` pe coadă (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | pagina locală `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` pe acțiune, `rspamd.connections` |
| `exchange` (Windows) | contoare de performanță | `exchange.queue.<state>` pe depozit de transport, `exchange.database.mounted` (și verificare), `exchange.imap.connections`; verificări pentru mesajele otrăvite și suspendate |

Ca să verifici e-mailul cap la cap (banner SMTP, IMAP, trimitere apoi preluare, SPF, DKIM, DMARC, liste de blocare), vezi [testele sintetice de e-mail](/ro/docs/synthetics/#mail).

## Securitate și acces

- `openvpn`: fișiere de stare (server: clienți conectați; client: debitul tunelului): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Un fișier înghețat timp de 10 minute trece `openvpn.can_connect` în critic.
- `fail2ban`: `fail2ban-client status`, citit la fiecare 5 minute: `fail2ban.banned`, `fail2ban.failed` pe jail.
- Jurnale de autentificare: liniile `sshd`, `sudo`, `su` și `fail2ban` sunt analizate la sosire (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Șablonul „atac prin forță brută SSH” se bazează pe ele.
- `ssh`: disponibilitatea și bannerul serverelor SSH, fără autentificare (agentul citește bannerul, îl trimite pe al său și închide; serverul înregistrează o conexiune închisă înainte de autentificare). O verificare `ssh.can_connect` pe țintă: critică dacă portul nu răspunde sau nu vorbește SSH, avertisment dacă bannerul nu corespunde cu `expect_banner` sau anunță protocolul 1; metrica `ssh.response_time`. Inactivă până când dai ținte:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: API-ul REST al managerului Wazuh (portul 55000), cu un cont API care deține rolul `readonly` (`url`, `username`, `password`, `insecure: true` pentru certificatul lui autosemnat). Demonii managerului (`wazuh.manager.daemons`: critic dacă analysisd, remoted, wazuh-db, modulesd… este oprit), agenții pe stare de conexiune (`wazuh.agents`, eticheta `status`), evenimente primite, procesate și abandonate, alerte scrise, utilizarea cozilor analysisd și remoted, sesiuni și octeți remoted.
- `suricata`: fișierul `eve.json` (implicit `/var/log/suricata/eve.json`), urmărit pe măsură ce crește: ultima înregistrare `stats` (pachete capturate și pierdute, ponderea pierderilor `suricata.capture.drop_rate`, decodare, fluxuri, TCP, detecție, fluxuri pe protocol de aplicație, memorie) și alertele numărate pe severitate și acțiune (`suricata.alerts`). Verificarea `suricata.can_read`: critică dacă ultima înregistrare `stats` este mai veche decât `stale_after` (5 min; Suricata oprit sau `stats` lipsește din tipurile `eve-log`). La prima trecere, se citesc doar ultimii 4 MiB ai fișierului.

## Certificate

`x509` urmărește certificatele instalate pe gazdă: `tls.cert.days_left` și verificarea `tls.cert.expiry` (avertisment sub 21 de zile, critic sub 7 zile), citite în fiecare oră.

- Căi citite implicit: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Descoperire (`discover`, activă implicit): certificatele declarate de Apache, nginx, Postfix, Dovecot și HAProxy.
- Windows: magazinul computerului (`stores: [My]`), fără certificatele înlocuite de unul mai nou sau expirate de mai mult de 30 de zile.

Pagina **Certificate** a interfeței adună toate certificatele colectate de agenți și de testele sintetice, sortate după expirare.

## Hardware și sistem

| Integrare | Sursă | Metrici și verificări |
|---|---|---|
| `smart` | `smartctl`, la fiecare 30 min, fără să trezească un disc adormit | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` sau `ntpq`; `w32tm` pe Windows | `ntp.offset`, verificarea `ntp.in_sync` |
| `updates` | cache-ul managerului de pachete (fără `apt update`), citit în fiecare oră | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: verificarea `windows.updates.pending` |
| `systemd_timers` | `systemctl` | verificarea `systemd.timer`: critică dacă ultima rulare a eșuat, avertisment dacă un temporizator activ nu a rulat două perioade |
| `virtualbox` | `VirtualBox.xml` al conturilor și procesele | `virtualbox.vms.running`, `.total`, verificarea `virtualbox.vm.running` pentru mașinile virtuale cu pornire automată |
| `btrfs` | `/sys/fs/btrfs` (contoare de erori: kernel 5.14 și mai nou, altfel `btrfs device stats`) | pe sistem de fișiere montat: `btrfs.allocated`, `.used`, `.usage` pe tip (`usage_type`) și profil (`replication_type`), `btrfs.unallocated` și `.unallocated.pct`, `btrfs.device.errors`; verificarea `btrfs.health`: critică dacă lipsește un dispozitiv, avertisment dacă contoarele de erori nu sunt zero |
| `nfs` | client: `/proc/1/mountstats`; server: `/proc/net/rpc/nfsd` | client, pe montare: operații, octeți citiți și scriși, timpi medii de dus-întors și de execuție, retransmisii, expirări, utilizare; verificarea `nfs.mount` (critică dacă `statfs` nu răspunde în `timeout`, 5 s: montare blocată). Server: fire nfsd, apeluri RPC și apeluri greșite, octeți, operații pe versiune, exporturi; verificarea `nfs.server` |

Un server NFS dintr-un container își ține statisticile în propriul spațiu de nume de rețea: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` restrânge montările urmărite (tipare).

## Procese, porturi și pagini

Fără nicio integrare specifică, agentul mai poate verifica:

- prezența unui proces (`checks.processes`): verificarea `process.up` și metrica `process.count`;
- o pagină HTTP (`checks.http`) sau un port TCP (`checks.tcp`), din rețeaua gazdei.

## Metricile tale

Agentul ascultă StatsD în format DogStatsD pe `127.0.0.1:8125/udp`, agregă pe 15 secunde și trimite totul ca metrici obișnuite:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Pentru o aplicație care publică deja metrici OpenMetrics, pentru scripturi sau programe de verificare (plugin-uri) ori pentru jurnale trimise prin syslog, vezi [Colectare generică](/ro/docs/generic-collection/).

Contoarele (`c`) devin sume, indicatoarele (`g`) valori, cronometrele (`ms`, `h`) distribuții (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Pentru metricile OpenTelemetry, vezi [Urme](/ro/docs/traces/).
