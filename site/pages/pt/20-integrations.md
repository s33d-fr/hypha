---
id: integrations
path: /pt/docs/integrations/
title: Integrações de sistema, web e correio
nav: Sistema, web e correio
section: Integrações
order: 20
updated: 2026-12-02
description: "Integrações do agente HYPHA: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certificados, SMART, sensores, relógio, atualizações, temporizadores systemd, VirtualBox, Btrfs, NFS."
lead: O agente reconhece o software instalado e recolhe as suas métricas, com nomes compatíveis com o Datadog. A maioria das integrações ativa-se sozinha.
---
## Como funciona

- `enabled: auto`: a integração ativa-se após uma primeira leitura bem-sucedida. Software ausente: estado «ausente», nenhuma verificação, nova tentativa de 10 em 10 minutos.
- `enabled: true` força a integração, `enabled: false` desativa-a.
- Cada integração publica uma verificação `<name>.can_connect` e nunca estraga o agente se a ferramenta faltar.
- O estado de cada uma é mostrado em **Definições › Agentes**.

As definições ficam em `integrations.<name>` na [configuração](/pt/docs/configuration/). As bases de dados têm a sua própria página: [Bases de dados](/pt/docs/databases/).

## Servidores web e balanceadores de carga

| Integração | Origem | Métricas principais | Ativação |
|---|---|---|---|
| `nginx` | página `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` e `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | socket de administração (`show stat`) ou página CSV | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | contadores de desempenho | `iis.requests_per_s`, `iis.current_connections` | auto |

Para o nginx, abra a página de estado apenas ao loopback:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Os registos de acesso do nginx, do Apache e do HAProxy são analisados à chegada: método, caminho, código HTTP, duração, endereço do cliente. Consulte [Registos](/pt/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn e Supervisor, bem como PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper e Ceph, têm as suas sondas dedicadas: consulte [Aplicações e serviços](/pt/docs/applications-and-services/).

Jenkins, GitHub (e GitHub Enterprise Cloud), o registo Zot e o Odoo: consulte [CI, forjas e aplicações de gestão](/pt/docs/ci-forges-and-business-apps/).

## DNS

O `bind` lê o canal de estatísticas JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`) e, na falta dele, `rndc status`. Métricas: `bind.queries` por tipo, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` por zona, `bind.recursive_clients`.

Pi-hole, AdGuard Home e Unbound, bem como Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg e restic, têm a sua própria página: [Rede, armazenamento e cópias de segurança](/pt/docs/network-storage-backups/).

A Freebox e a Livebox (leitura do router só em leitura) e a defesa do anfitrião (portas à escuta, falhas de autenticação, sondagens web) têm a sua própria página: [Routers e defesa](/pt/docs/boxes-and-defense/).

## Correio

| Integração | Origem | Métricas e verificações |
|---|---|---|
| `postfix` | `postqueue -j` e registos de entrega | `postfix.queue.size` por fila (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | página `/stat` local | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` por ação, `rspamd.connections` |
| `exchange` (Windows) | contadores de desempenho | `exchange.queue.<state>` por depósito de transporte, `exchange.database.mounted` (e verificação), `exchange.imap.connections`; verificações das mensagens venenosas e suspensas |

Para verificar o correio de ponta a ponta (banner SMTP, IMAP, envio e depois obtenção, SPF, DKIM, DMARC, listas de bloqueio), consulte os [testes sintéticos de correio](/pt/docs/synthetics/#mail).

## Segurança e acesso

- `openvpn`: ficheiros de estado (servidor: clientes ligados; cliente: débito do túnel): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Um ficheiro parado há 10 minutos coloca `openvpn.can_connect` em crítico.
- `fail2ban`: `fail2ban-client status`, lido de 5 em 5 minutos: `fail2ban.banned`, `fail2ban.failed` por jail.
- Registos de autenticação: as linhas `sshd`, `sudo`, `su` e `fail2ban` são analisadas à chegada (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). O modelo «Ataque de força bruta SSH» assenta nelas.
- `ssh`: disponibilidade e banner dos servidores SSH, sem autenticação (o agente lê o banner, envia o seu e fecha; o servidor regista uma ligação fechada antes da autenticação). Uma verificação `ssh.can_connect` por alvo: crítica se a porta não responder ou não falar SSH, aviso se o banner não corresponder a `expect_banner` ou anunciar o protocolo 1; métrica `ssh.response_time`. Inativa enquanto não forem indicados alvos:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: API REST do gestor Wazuh (porta 55000), com uma conta de API que tenha a função `readonly` (`url`, `username`, `password`, `insecure: true` para o seu certificado autoassinado). Daemons do gestor (`wazuh.manager.daemons`: crítico se analysisd, remoted, wazuh-db, modulesd… estiver parado), agentes por estado de ligação (`wazuh.agents`, etiqueta `status`), eventos recebidos, tratados e rejeitados, alertas escritos, utilização das filas do analysisd e do remoted, sessões e bytes do remoted.
- `suricata`: o ficheiro `eve.json` (por omissão `/var/log/suricata/eve.json`), seguido à medida que cresce: último registo `stats` (pacotes capturados e perdidos, parte de perdas `suricata.capture.drop_rate`, descodificação, fluxos, TCP, deteção, fluxos por protocolo aplicacional, memória) e alertas contados por gravidade e ação (`suricata.alerts`). Verificação `suricata.can_read`: crítica se o último registo `stats` for mais antigo do que `stale_after` (5 min; Suricata parado, ou `stats` ausente dos tipos de `eve-log`). Na primeira passagem, só são lidos os últimos 4 MiB do ficheiro.

## Certificados

O `x509` vigia os certificados instalados no anfitrião: `tls.cert.days_left` e a verificação `tls.cert.expiry` (aviso abaixo de 21 dias, crítico abaixo de 7 dias), lida de hora a hora.

- Caminhos lidos por omissão: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Descoberta (`discover`, ativa por omissão): os certificados declarados pelo Apache, nginx, Postfix, Dovecot e HAProxy.
- Windows: o arquivo do computador (`stores: [My]`), sem os certificados substituídos por um mais recente ou expirados há mais de 30 dias.

A página **Certificados** da interface reúne todos os certificados recolhidos pelos agentes e pelos testes sintéticos, ordenados por expiração.

## Hardware e sistema

| Integração | Origem | Métricas e verificações |
|---|---|---|
| `smart` | `smartctl`, de 30 em 30 min, sem acordar um disco em repouso | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` ou `ntpq`; `w32tm` no Windows | `ntp.offset`, verificação `ntp.in_sync` |
| `updates` | cache do gestor de pacotes (sem `apt update`), lida de hora a hora | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: verificação `windows.updates.pending` |
| `systemd_timers` | `systemctl` | verificação `systemd.timer`: crítica se a última execução falhou, aviso se um temporizador ativo não correu há dois períodos |
| `virtualbox` | `VirtualBox.xml` das contas e processos | `virtualbox.vms.running`, `.total`, verificação `virtualbox.vm.running` para as VM de arranque automático |
| `btrfs` | `/sys/fs/btrfs` (contadores de erros: kernel 5.14 e posterior, senão `btrfs device stats`) | por sistema de ficheiros montado: `btrfs.allocated`, `.used`, `.usage` por tipo (`usage_type`) e perfil (`replication_type`), `btrfs.unallocated` e `.unallocated.pct`, `btrfs.device.errors`; verificação `btrfs.health`: crítica se faltar um dispositivo, aviso se os contadores de erros não forem nulos |
| `nfs` | cliente: `/proc/1/mountstats`; servidor: `/proc/net/rpc/nfsd` | cliente, por montagem: operações, bytes lidos e escritos, tempos médios de ida e volta e de execução, retransmissões, tempos limite, utilização; verificação `nfs.mount` (crítica se `statfs` não responder em `timeout`, 5 s: montagem bloqueada). Servidor: threads nfsd, chamadas RPC e chamadas inválidas, bytes, operações por versão, exportações; verificação `nfs.server` |

Um servidor NFS num contentor mantém as suas estatísticas no seu próprio espaço de nomes de rede: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` restringe as montagens seguidas (padrões).

## Processos, portas e páginas

Sem qualquer integração específica, o agente também pode verificar:

- que um processo está presente (`checks.processes`): verificação `process.up` e métrica `process.count`;
- uma página HTTP (`checks.http`) ou uma porta TCP (`checks.tcp`), a partir da rede do anfitrião.

## As suas próprias métricas

O agente escuta StatsD em formato DogStatsD em `127.0.0.1:8125/udp`, agrega em 15 segundos e envia tudo como métricas normais:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Para uma aplicação que já publica métricas OpenMetrics, scripts ou programas de verificação (plugins), ou registos enviados por syslog, consulte [Recolha genérica](/pt/docs/generic-collection/).

Os contadores (`c`) tornam-se somas, os indicadores (`g`) valores, os temporizadores (`ms`, `h`) distribuições (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Para as métricas OpenTelemetry, consulte [Rastreios](/pt/docs/traces/).
