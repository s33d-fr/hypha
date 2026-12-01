---
id: snmp
path: /it/docs/snmp/
title: Dispositivi di rete via SNMP
nav: SNMP
section: Integrazioni
order: 22
updated: 2026-11-19
description: Monitora switch, router, NAS, stampanti e UPS via SNMP v1, v2c e v3 da un agente HYPHA, senza installare nulla sul dispositivo.
lead: Un agente interroga i dispositivi della sua rete e li pubblica come host a tutti gli effetti. I segreti SNMP non lasciano mai l’agente.
---
## Dichiarare un dispositivo

Nella configurazione di un agente che raggiunge il dispositivo, preferibilmente in un file `conf.d/20-snmp.yaml` (modo 600):

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    # SNMP v2c
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
    # SNMP v3, authentication and encryption
    - name: backup-nas
      address: 192.0.2.20
      version: 3
      user: hypha
      level: authPriv
      auth_protocol: sha        # md5, sha, sha224, sha256, sha384, sha512
      auth_key: "…"             # 8 characters at least
      priv_protocol: aes        # des, aes, aes192, aes256, aes192c, aes256c
      priv_key: "…"
      profile: auto
```

Altre impostazioni per dispositivo: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (pattern), `interface_down`.

Consigli:

- preferisci SNMPv3 con `authPriv`, con un account in sola lettura limitato all’indirizzo dell’agente;
- disattiva la community `public` del dispositivo prima di attivare SNMP;
- verifica con `sudo hypha-agent check-config`, poi riavvia l’agente.

## Profili

`profile: auto` legge `sysObjectID` e sceglie il profilo:

| Profilo | Cosa aggiunge |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: interfacce, CPU, memoria, storage |
| `mikrotik` | CPU, temperature, ventole, alimentatori di RouterOS |
| `synology` | stato di dischi, volumi e RAID |
| ASUSTOR (rilevato) | temperature, ventole, stato e temperatura dei dischi, stato e utilizzo dei volumi; controlli `snmp.disk.health` e `snmp.volume.health` |
| `printer` | stato della stampante e livelli dei materiali di consumo |
| `ups` | UPS-MIB: carica della batteria, autonomia, carico in uscita |

## Metriche e controlli

| Metrica | Unità |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | byte al secondo |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | percentuale della velocità dell’interfaccia |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | pacchetti al secondo |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | stato |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | percentuale |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | gradi, giri/min, stato |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | percentuale, secondi |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | secondi, millisecondi |

Controlli:

- `snmp.can_poll`: critico quando il dispositivo smette di rispondere;
- `snmp.interface.status`: critico per un’interfaccia attiva dal punto di vista amministrativo ma giù. Con `interface_down: seen` (predefinito) conta solo un’interfaccia già vista attiva: una porta libera di uno switch resta OK. `always` applica la regola a ogni interfaccia attiva.

## Trap

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Ogni trap v1 o v2c ricevuta diventa un evento (`source:snmp type:snmp_trap`), al massimo 60 al minuto. Un monitor di tipo «evento» può generare avvisi su di essi.

## Nell’interfaccia

- **Infrastruttura** filtra per tipo (server o dispositivi di rete). La pagina di un dispositivo mostra la sua identità e le sue interfacce in una tabella: nome, alias, stato, velocità, throughput, errori, con piccoli grafici.
- **Impostazioni › Dispositivi** elenca i dispositivi rilevati, l’agente che li interroga e il loro ultimo contatto.
- La mappa di rete mostra i dispositivi come nodi.

Modelli del catalogo (famiglia **Rete**): interfaccia di rete giù, dispositivo irraggiungibile.
