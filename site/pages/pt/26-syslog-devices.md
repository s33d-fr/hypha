---
id: syslog-devices
path: /pt/docs/syslog-devices/
title: Dispositivos de rede e de segurança (syslog)
nav: Dispositivos (syslog)
section: Integrações
order: 26
updated: 2026-11-20
description: Enviar o syslog de uma firewall ou de um router (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) para um agente HYPHA, e ler recusas, ameaças, inícios de sessão de administração e eventos VPN.
lead: O dispositivo envia os seus registos para um agente da sua rede; o servidor separa-os com o modelo do fabricante e deriva atributos comuns a todos os dispositivos.
---
## Como funciona

1. O dispositivo envia o seu syslog (UDP ou TCP) para um agente HYPHA da sua rede.
2. O agente recebe-o, descodifica o cabeçalho syslog e regista, a partir da sua regra `parsers`, qual o modelo de análise aplicável (atributo `syslog.parser`).
3. O servidor separa a mensagem com esse modelo: ação da firewall, endereços e portas, protocolo, regra, utilizador, interface, gravidade própria do dispositivo, tipo de evento.

> **Testado com amostras, não nos dispositivos.** Cada modelo foi verificado com linhas retiradas da documentação pública do fabricante (ou, quando o fabricante não publica nenhuma, de um guia de integração público ou do formato documentado), enviadas por UDP e TCP para um agente de teste. Nenhum destes dispositivos foi efetivamente ligado. Uma linha que o modelo não reconheça conserva o seu texto completo na mensagem, sem atributo acrescentado.

## Ativar a receção num agente

A receção de syslog está desativada por omissão. Acrescente um ficheiro `conf.d/40-syslog.yaml` ao agente que vai receber os registos:

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- Uma porta acima de 1024 (aqui 5514) não exige direitos adicionais ao agente; a porta 80 é recusada.
- O agente nunca toca numa firewall: abra a porta no anfitrião apenas para os dispositivos emissores.
- `match` é um endereço, uma rede CIDR ou um padrão (`*`, `?`) sobre o nome de anfitrião do cabeçalho syslog (senão o endereço). A primeira regra que corresponder prevalece.
- `rate_limit` (2000 linhas/s por omissão) e `max_connections` (64) limitam a receção; as linhas descartadas são contadas em `syslog.dropped`.
- Verifique com `sudo hypha-agent check-config` e reinicie depois o agente.

## Modelos

| Dispositivo | `parser` | Formato recebido | Amostras usadas nos testes |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | fabricante: «Sample logs by log type» (FortiOS 7.0) e Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | fabricante (alarme), FortiSIEM (filtro) |
| pfSense | `pfsense` | CSV `filterlog` | fabricante («Viewing the Firewall Log»); gramática Netgate |
| OPNsense | `opnsense` | CSV `filterlog` (mesmo formato) | construído sobre a gramática Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | construído sobre a ordem dos campos do PAN-OS 10.2 |
| Cisco ASA e FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | fabricante (Cisco Security Center); modelos do guia de mensagens |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` seguido de `Allow` ou `Deny …` | fabricante (catálogo de registos Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | construído sobre o formato do guia do Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | fabricante (página «Log» do RouterOS) |
| Ubiquiti UniFi e EdgeOS | `ubiquiti` | registos do kernel (`[RULE] IN=… SRC=…`), CEF do UniFi Network | Graylog (o sítio do fabricante recusa leituras automáticas) |

O modelo `kv` (vaga 1) continua disponível para qualquer outro dispositivo que escreva pares `key=value`: cada chave torna-se um atributo, sem normalização.

## Atributos produzidos

Os mesmos para todos os modelos, quando o dispositivo os fornece:

| Atributo | Valores |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | o nome do evento do fabricante (subtipo, número da mensagem, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (inícios de sessão, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | nome ou número da regra, da política ou da lista de acesso |
| `network.source.ip`, `network.source.port` | origem do fluxo |
| `network.destination.ip`, `network.destination.port` | destino do fluxo |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protocolo e interfaces |
| `usr.name` | utilizador ou administrador |
| `threat.name`, `threat.type` | assinatura, vírus, tipo de ameaça |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | túnel, par remoto, `up` ou `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | dispositivo e a gravidade que comunica |

Os campos brutos do fabricante ficam sob o seu prefixo (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` continua a ser o endereço do dispositivo emissor.

O estado da linha é elevado, nunca rebaixado: ameaça → `warning` (`error` quando o dispositivo a classifica como alta ou crítica); início de sessão de administração falhado, falha de VPN, túnel em baixo → `warning`.

Exemplos de pesquisa: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Configurar o envio no dispositivo

Substitua `192.0.2.50` pelo endereço do agente e `5514` pela sua porta. Os menus mudam entre versões: consulte a documentação da sua versão.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (ou `reliable` para TCP), `set format default`; depois ative o registo nas políticas pretendidas.
- **Stormshield**: módulo *Registos - Syslog - IPFIX*, separador *Syslog*: um perfil para o agente (UDP ou TCP, porta, formato RFC 5424), famílias de registos marcadas (filtragem, alarmes, VPN, administração).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, servidor `192.0.2.50:5514`, conteúdos *Firewall Events* e *System Events*. O pfSense envia apenas por UDP.
- **OPNsense**: *System > Settings > Logging*, separador de destinos remotos: transporte UDP ou TCP, aplicações `filter` (filterlog) e `audit`, porta.
- **Palo Alto**: *Device > Server Profiles > Syslog* (servidor, UDP ou TCP, porta, formato BSD ou IETF), depois um perfil *Log Forwarding* nas regras (tráfego, ameaças) e *Device > Log Settings* (sistema, configuração, GlobalProtect). O formato CSV predefinido é o que o modelo espera.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (ou `tcp/5514`; com TCP acrescente `logging permit-hostdown`, caso contrário a ASA bloqueia o tráfego quando o servidor syslog deixa de responder).
- **SonicWall**: *Device > Log > Syslog*, acrescente o servidor (endereço, porta), formato *Default*.
- **WatchGuard**: *System > Logging*, separador *Syslog Server*: endereço, porta, formato *Syslog*.
- **Check Point**: no servidor de registos, `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, depois `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, depois `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. O RouterOS não indica o que fez uma regra de registo: defina `log=yes log-prefix="drop"` nas regras de rejeição para que `fw.action` seja `deny`.
- **Ubiquiti**: UniFi Network 9 e posteriores, *Settings > Control Plane > Integrations > Activity Logging*, servidor SIEM (CEF); registo ativado nas regras de firewall pretendidas. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` e `log enable` nas regras.

## Monitores e painéis prontos a usar

Família *Dispositivos de rede e de segurança* do [catálogo de monitores](/pt/docs/monitors/), cada um agrupado por dispositivo emissor e, opcionalmente, restrito a um modelo (variável `parser`):

- **Pico de recusas da firewall** (`fw.action:deny`, 5 minutos);
- **Ameaças detetadas por um dispositivo** (`evt.category:threat`);
- **Inícios de sessão de administração falhados num dispositivo** (10 minutos);
- **Túnel VPN em baixo** (`vpn.status:down`) e **Falhas VPN repetidas** (15 minutos).

A própria receção tem os seus: *Receção de syslog em falha*, *Dispositivo syslog silencioso*, *Linhas syslog descartadas*.

O catálogo de painéis propõe um painel por modelo (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): linhas recebidas por dispositivo, linhas descartadas, depois tráfego recusado, ameaças, administração, VPN e erros, filtráveis por agente e por dispositivo.

## O que foi testado

Numa máquina de teste, um agente recebeu numa porta sem privilégios, por UDP e depois por TCP, todas as linhas de amostra dos onze modelos, cada modelo enviado a partir do seu próprio endereço; os atributos analisados foram relidos no HYPHA. As linhas de amostra e as suas fontes estão em `server/tests/test_equipements.py`. Não testado: o comportamento de dispositivos reais (formatos específicos de cada versão, campos em falta, volumes), e as mensagens de administração e de VPN que os fabricantes não publicam como amostras (Stormshield, SonicWall, Check Point, UniFi). Se um registo do seu dispositivo não for reconhecido, a linha conserva todo o seu texto: envie-nos uma amostra anonimizada.
