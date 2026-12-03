---
id: integrations
path: /it/docs/integrations/
title: Integrazioni di sistema, web e posta
nav: Sistema, web e posta
section: Integrazioni
order: 20
updated: 2026-12-02
description: Integrazioni dell’agente HYPHA: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certificati, SMART, sensori, orologio, aggiornamenti, timer systemd, VirtualBox, Btrfs, NFS.
lead: L’agente riconosce il software installato e ne raccoglie le metriche, con nomi compatibili con Datadog. La maggior parte delle integrazioni si attiva da sola.
---
## Come funziona

- `enabled: auto`: l’integrazione si attiva dopo una prima lettura riuscita. Software assente: stato «assente», nessun controllo, nuovo tentativo ogni 10 minuti.
- `enabled: true` forza l’integrazione, `enabled: false` la disattiva.
- Ogni integrazione pubblica un controllo `<name>.can_connect` e non manda mai in errore l’agente se lo strumento manca.
- Lo stato di ciascuna è mostrato in **Impostazioni › Agenti**.

Le impostazioni vanno sotto `integrations.<name>` nella [configurazione](/it/docs/configuration/). I database hanno una pagina dedicata: [Database](/it/docs/databases/).

## Web server e load balancer

| Integrazione | Sorgente | Metriche principali | Attivazione |
|---|---|---|---|
| `nginx` | pagina `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` e `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | socket di amministrazione (`show stat`) o pagina CSV | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | contatori delle prestazioni | `iis.requests_per_s`, `iis.current_connections` | auto |

Per nginx, apri la pagina di stato solo al loopback:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

I log di accesso di nginx, Apache e HAProxy vengono analizzati all’arrivo: metodo, percorso, codice HTTP, durata, indirizzo del client. Vedi [Log](/it/docs/logs/#parsing-all-arrivo).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn e Supervisor, così come PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper e Ceph, hanno sonde dedicate: vedi [Applicazioni e servizi](/it/docs/applications-and-services/).

Jenkins, GitHub (e GitHub Enterprise Cloud), il registry Zot e Odoo: vedi [CI, forge e applicazioni gestionali](/it/docs/ci-forges-and-business-apps/).

## DNS

`bind` legge il canale di statistiche JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`), altrimenti `rndc status`. Metriche: `bind.queries` per tipo, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` per zona, `bind.recursive_clients`.

Pi-hole, AdGuard Home e Unbound, così come Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg e restic, hanno una pagina propria: [Rete, storage e backup](/it/docs/network-storage-backups/).

La Freebox e la Livebox (lettura del router in sola lettura) e la difesa dell'host (porte in ascolto, errori di autenticazione, sondaggi web) hanno una pagina propria: [Router e difesa](/it/docs/boxes-and-defense/).

## Posta

| Integrazione | Sorgente | Metriche e controlli |
|---|---|---|
| `postfix` | `postqueue -j` e log di consegna | `postfix.queue.size` per coda (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | pagina locale `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` per azione, `rspamd.connections` |
| `exchange` (Windows) | contatori delle prestazioni | `exchange.queue.<state>` per deposito di trasporto, `exchange.database.mounted` (e controllo), `exchange.imap.connections`; controlli sui messaggi poison e sospesi |

Per verificare la posta end to end (banner SMTP, IMAP, invio poi recupero, SPF, DKIM, DMARC, blocklist), vedi i [test sintetici della posta](/it/docs/synthetics/#posta).

## Sicurezza e accessi

- `openvpn`: file di stato (server: client connessi; client: throughput del tunnel): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Un file fermo da 10 minuti porta `openvpn.can_connect` in stato critico.
- `fail2ban`: `fail2ban-client status`, letto ogni 5 minuti: `fail2ban.banned`, `fail2ban.failed` per jail.
- Log di autenticazione: le righe di `sshd`, `sudo`, `su` e `fail2ban` vengono analizzate all’arrivo (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Il modello «Attacco brute-force SSH» si basa su di esse.
- `ssh`: disponibilità e banner dei server SSH, senza autenticazione (l’agente legge il banner, invia il proprio e chiude; il server registra una connessione chiusa prima dell’autenticazione). Un controllo `ssh.can_connect` per destinazione: critico se la porta non risponde o non parla SSH, avvertimento se il banner non corrisponde a `expect_banner` o annuncia il protocollo 1; metrica `ssh.response_time`. Inattivo finché non si indicano destinazioni:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: API REST del manager Wazuh (porta 55000), con un account API che ha il ruolo `readonly` (`url`, `username`, `password`, `insecure: true` per il suo certificato autofirmato). Demoni del manager (`wazuh.manager.daemons`: critico se analysisd, remoted, wazuh-db, modulesd… è fermo), agenti per stato di connessione (`wazuh.agents`, tag `status`), eventi ricevuti, elaborati e scartati, avvisi scritti, uso delle code di analysisd e remoted, sessioni e byte di remoted.
- `suricata`: il file `eve.json` (per impostazione predefinita `/var/log/suricata/eve.json`), seguito man mano che cresce: ultimo record `stats` (pacchetti catturati e scartati, quota di scarti `suricata.capture.drop_rate`, decodifica, flussi, TCP, rilevamento, flussi per protocollo applicativo, memoria) e avvisi contati per gravità e azione (`suricata.alerts`). Controllo `suricata.can_read`: critico se l’ultimo record `stats` è più vecchio di `stale_after` (5 min; Suricata fermo, oppure `stats` assente dai tipi di `eve-log`). Al primo passaggio vengono letti solo gli ultimi 4 MiB del file.

## Certificati

`x509` sorveglia i certificati installati sull’host: `tls.cert.days_left` e il controllo `tls.cert.expiry` (avvertimento sotto i 21 giorni, critico sotto i 7 giorni), letti ogni ora.

- Percorsi letti per impostazione predefinita: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Discovery (`discover`, attivo per impostazione predefinita): i certificati dichiarati da Apache, nginx, Postfix, Dovecot e HAProxy.
- Windows: l’archivio del computer (`stores: [My]`), esclusi i certificati sostituiti da uno più recente o scaduti da più di 30 giorni.

La pagina **Certificati** dell’interfaccia raccoglie tutti i certificati rilevati dagli agenti e dai test sintetici, ordinati per scadenza.

## Hardware e sistema

| Integrazione | Sorgente | Metriche e controlli |
|---|---|---|
| `smart` | `smartctl`, ogni 30 min, senza svegliare un disco in standby | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` o `ntpq`; `w32tm` su Windows | `ntp.offset`, controllo `ntp.in_sync` |
| `updates` | cache del gestore di pacchetti (nessun `apt update`), letta ogni ora | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: controllo `windows.updates.pending` |
| `systemd_timers` | `systemctl` | controllo `systemd.timer`: critico se l’ultima esecuzione è fallita, avvertimento se un timer attivo non è partito per due periodi |
| `virtualbox` | `VirtualBox.xml` degli account e processi | `virtualbox.vms.running`, `.total`, controllo `virtualbox.vm.running` per le VM con avvio automatico |
| `btrfs` | `/sys/fs/btrfs` (contatori di errori: kernel 5.14 e successivi, altrimenti `btrfs device stats`) | per filesystem montato: `btrfs.allocated`, `.used`, `.usage` per tipo (`usage_type`) e profilo (`replication_type`), `btrfs.unallocated` e `.unallocated.pct`, `btrfs.device.errors`; controllo `btrfs.health`: critico se manca un dispositivo, avvertimento se i contatori di errori non sono a zero |
| `nfs` | client: `/proc/1/mountstats`; server: `/proc/net/rpc/nfsd` | client, per mount: operazioni, byte letti e scritti, tempi medi di round-trip e di esecuzione, ritrasmissioni, timeout, utilizzo; controllo `nfs.mount` (critico se `statfs` non risponde entro `timeout`, 5 s: mount bloccato). Server: thread nfsd, chiamate RPC e chiamate errate, byte, operazioni per versione, export; controllo `nfs.server` |

Un server NFS in un container conserva le sue statistiche nel proprio network namespace: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` limita i mount seguiti (pattern).

## Processi, porte e pagine

Anche senza alcuna integrazione specifica, l’agente può verificare:

- che un processo sia presente (`checks.processes`): controllo `process.up` e metrica `process.count`;
- una pagina HTTP (`checks.http`) o una porta TCP (`checks.tcp`), dalla rete dell’host.

## Le tue metriche

L’agente è in ascolto di StatsD in formato DogStatsD su `127.0.0.1:8125/udp`, aggrega su 15 secondi e invia tutto come normali metriche:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Per un’applicazione che pubblica già metriche OpenMetrics, per script o programmi di controllo (plugin), o per log inviati via syslog, vedi [Raccolta generica](/it/docs/generic-collection/).

I contatori (`c`) diventano somme, i gauge (`g`) valori, i timer (`ms`, `h`) distribuzioni (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Per le metriche OpenTelemetry, vedi [Tracce](/it/docs/traces/).
