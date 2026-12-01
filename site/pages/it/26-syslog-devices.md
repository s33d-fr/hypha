---
id: syslog-devices
path: /it/docs/syslog-devices/
title: Dispositivi di rete e sicurezza (syslog)
nav: Dispositivi (syslog)
section: Integrazioni
order: 26
updated: 2026-11-20
description: Invia il syslog di un firewall o router (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) a un agente HYPHA e leggi blocchi, minacce, accessi amministrativi ed eventi VPN.
lead: Il dispositivo invia i suoi log a un agente della tua rete; il server li scompone con il modello del costruttore e ricava attributi comuni a tutti i dispositivi.
---
## Come funziona

1. Il dispositivo invia il suo syslog (UDP o TCP) a un agente HYPHA della sua rete.
2. L’agente lo riceve, decodifica l’header syslog e registra, in base alla sua regola `parsers`, quale modello di parsing si applica (attributo `syslog.parser`).
3. Il server scompone il messaggio con quel modello: azione del firewall, indirizzi e porte, protocollo, regola, utente, interfaccia, severità propria del dispositivo, tipo di evento.

> **Testato su campioni, non sui dispositivi.** Ogni modello è stato verificato su righe tratte dalla documentazione pubblica del costruttore (o, quando il costruttore non ne pubblica, da una guida pubblica di integrazione o dal formato documentato), inviate via UDP e TCP a un agente di test. Nessuno di questi dispositivi è stato realmente collegato. Una riga che il modello non riconosce conserva il testo completo nel messaggio, senza attributi aggiunti.

## Attivare la ricezione in un agente

La ricezione syslog è disattivata per impostazione predefinita. Aggiungi un file `conf.d/40-syslog.yaml` all’agente che riceverà i log:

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

- Una porta superiore a 1024 (qui 5514) non richiede diritti aggiuntivi per l’agente; la porta 80 è rifiutata.
- L’agente non tocca mai un firewall: apri la porta sull’host solo per i dispositivi che inviano.
- `match` è un indirizzo, una rete CIDR o un pattern (`*`, `?`) sull’hostname dell’header syslog (altrimenti l’indirizzo). Vince la prima regola corrispondente.
- `rate_limit` (2.000 righe/s per impostazione predefinita) e `max_connections` (64) limitano la ricezione; le righe scartate sono contate in `syslog.dropped`.
- Verifica con `sudo hypha-agent check-config`, poi riavvia l’agente.

## Modelli

| Dispositivo | `parser` | Formato ricevuto | Campioni usati nei test |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | costruttore: «Sample logs by log type» (FortiOS 7.0) e Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | costruttore (allarme), FortiSIEM (filtro) |
| pfSense | `pfsense` | CSV `filterlog` | costruttore («Viewing the Firewall Log»); grammatica Netgate |
| OPNsense | `opnsense` | CSV `filterlog` (stesso formato) | costruito sulla grammatica Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | costruito sull’ordine dei campi di PAN-OS 10.2 |
| Cisco ASA e FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | costruttore (Cisco Security Center); modelli della guida ai messaggi |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` poi `Allow` o `Deny …` | costruttore (catalogo dei log di Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | costruito sul formato della guida di Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | costruttore (pagina «Log» di RouterOS) |
| Ubiquiti UniFi ed EdgeOS | `ubiquiti` | log del kernel (`[RULE] IN=… SRC=…`), CEF di UniFi Network | Graylog (il sito del costruttore rifiuta le letture automatiche) |

Il modello `kv` (prima ondata) resta disponibile per qualsiasi altro dispositivo che scrive coppie `key=value`: ogni chiave diventa un attributo, senza normalizzazione.

## Attributi prodotti

Gli stessi per ogni modello, quando il dispositivo li fornisce:

| Attributo | Valori |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | il nome dell’evento del costruttore (sottotipo, numero di messaggio, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (accessi, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | nome o numero della regola, della policy o della access list |
| `network.source.ip`, `network.source.port` | sorgente del flusso |
| `network.destination.ip`, `network.destination.port` | destinazione del flusso |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protocollo e interfacce |
| `usr.name` | utente o amministratore |
| `threat.name`, `threat.type` | firma, virus, tipo di minaccia |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunnel, peer remoto, `up` o `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | dispositivo e severità che riporta |

I campi grezzi del costruttore restano sotto il suo prefisso (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` resta l’indirizzo del dispositivo che invia.

Lo stato della riga viene alzato, mai abbassato: minaccia → `warning` (`error` quando il dispositivo la valuta alta o critica); accesso amministrativo fallito, errore VPN, tunnel giù → `warning`.

Esempi di ricerca: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Configurare l’invio sul dispositivo

Sostituisci `192.0.2.50` con l’indirizzo dell’agente e `5514` con la sua porta. I menu cambiano da una versione all’altra: consulta la documentazione della tua versione.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (oppure `reliable` per TCP), `set format default`; poi abilita il logging sulle policy desiderate.
- **Stormshield**: modulo *Logs - Syslog - IPFIX*, scheda *Syslog*: un profilo verso l’agente (UDP o TCP, porta, formato RFC 5424), famiglie di log selezionate (filtraggio, allarmi, VPN, amministrazione).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, server `192.0.2.50:5514`, contenuti *Firewall Events* e *System Events*. pfSense invia solo via UDP.
- **OPNsense**: *System > Settings > Logging*, scheda delle destinazioni remote: trasporto UDP o TCP, applicazioni `filter` (filterlog) e `audit`, porta.
- **Palo Alto**: *Device > Server Profiles > Syslog* (server, UDP o TCP, porta, formato BSD o IETF), poi un profilo *Log Forwarding* sulle regole (traffico, minacce) e *Device > Log Settings* (sistema, configurazione, GlobalProtect). Il formato CSV predefinito è quello che il modello si aspetta.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (oppure `tcp/5514`; con TCP aggiungi `logging permit-hostdown`, altrimenti l’ASA blocca il traffico quando il server syslog smette di rispondere).
- **SonicWall**: *Device > Log > Syslog*, aggiungi il server (indirizzo, porta), formato *Default*.
- **WatchGuard**: *System > Logging*, scheda *Syslog Server*: indirizzo, porta, formato *Syslog*.
- **Check Point**: sul log server, `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, poi `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, poi `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS non dice cosa ha fatto una regola di logging: imposta `log=yes log-prefix="drop"` sulle regole drop in modo che `fw.action` sia `deny`.
- **Ubiquiti**: UniFi Network 9 e successivi, *Settings > Control Plane > Integrations > Activity Logging*, server SIEM (CEF); logging abilitato sulle regole firewall desiderate. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` e `log enable` sulle regole.

## Monitor e dashboard pronti all’uso

Famiglia *Dispositivi di rete e sicurezza* del [catalogo dei monitor](/it/docs/monitors/), ognuno raggruppato per dispositivo mittente e, a scelta, limitato a un modello (variabile `parser`):

- **Picco di blocchi del firewall** (`fw.action:deny`, 5 minuti);
- **Minacce rilevate da un dispositivo** (`evt.category:threat`);
- **Accessi amministrativi falliti su un dispositivo** (10 minuti);
- **Tunnel VPN giù** (`vpn.status:down`) e **Errori VPN ripetuti** (15 minuti).

La ricezione stessa ha i suoi: *Ricezione syslog in errore*, *Dispositivo syslog silenzioso*, *Righe syslog scartate*.

Il catalogo di dashboard propone una dashboard per modello (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): righe ricevute per dispositivo, righe scartate, poi traffico bloccato, minacce, amministrazione, VPN ed errori, filtrabili per agente e per dispositivo.

## Cosa è stato testato

Su una macchina di test, un agente ha ricevuto su una porta non privilegiata, via UDP poi TCP, ogni riga di campione degli undici modelli, ciascun modello inviato dal proprio indirizzo; gli attributi analizzati sono stati riletti in HYPHA. Le righe di campione e le loro fonti sono in `server/tests/test_equipements.py`. Non testati: il comportamento dei dispositivi reali (formati specifici di versione, campi mancanti, volumi) e i messaggi di amministrazione e VPN che i costruttori non pubblicano come campioni (Stormshield, SonicWall, Check Point, UniFi). Se un log del tuo dispositivo non viene riconosciuto, la riga conserva tutto il suo testo: inviaci un campione anonimizzato.
