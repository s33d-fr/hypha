---
id: snmp
path: /pt/docs/snmp/
title: Dispositivos de rede por SNMP
nav: SNMP
section: Integrações
order: 22
updated: 2026-11-19
description: Monitorizar switches, routers, NAS, impressoras e UPS por SNMP v1, v2c e v3 a partir de um agente HYPHA, sem instalar nada no dispositivo.
lead: Um agente consulta os dispositivos da sua rede e publica-os como anfitriões de pleno direito. Os segredos SNMP nunca saem do agente.
---
## Declarar um dispositivo

Na configuração de um agente que alcance o dispositivo, de preferência num ficheiro `conf.d/20-snmp.yaml` (modo 600):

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

Outras definições por dispositivo: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (padrões), `interface_down`.

Conselhos:

- prefira o SNMPv3 com `authPriv`, com uma conta só de leitura limitada ao endereço do agente;
- desative a comunidade `public` do dispositivo antes de ativar o SNMP;
- verifique com `sudo hypha-agent check-config` e reinicie depois o agente.

## Perfis

`profile: auto` lê o `sysObjectID` e escolhe o perfil:

| Perfil | O que acrescenta |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: interfaces, CPU, memória, armazenamento |
| `mikrotik` | CPU, temperaturas, ventoinhas e fontes de alimentação do RouterOS |
| `synology` | estado dos discos, dos volumes e do RAID |
| ASUSTOR (detetado) | temperaturas, ventoinhas, estado e temperatura dos discos, estado e utilização dos volumes; verificações `snmp.disk.health` e `snmp.volume.health` |
| `printer` | estado da impressora e níveis dos consumíveis |
| `ups` | UPS-MIB: carga da bateria, autonomia, carga de saída |

## Métricas e verificações

| Métrica | Unidade |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | bytes por segundo |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | percentagem da velocidade da interface |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | pacotes por segundo |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | estado |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | percentagem |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | graus, RPM, estado |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | percentagem, segundos |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | segundos, milissegundos |

Verificações:

- `snmp.can_poll`: crítica quando o dispositivo deixa de responder;
- `snmp.interface.status`: crítica para uma interface administrativamente ativa mas em baixo. Com `interface_down: seen` (predefinição), só conta uma interface já vista ativa: uma porta de switch livre fica OK. `always` aplica a regra a todas as interfaces ativas.

## Traps

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Cada trap v1 ou v2c recebido torna-se um evento (`source:snmp type:snmp_trap`), no máximo 60 por minuto. Um monitor de «evento» pode alertar sobre eles.

## Na interface

- **Infraestrutura** filtra por tipo (servidores ou dispositivos de rede). A página de um dispositivo mostra a sua identidade e as suas interfaces numa tabela: nome, alias, estado, velocidade, débito, erros, com pequenos gráficos.
- **Definições › Dispositivos** lista os dispositivos vistos, o agente que os consulta e o último contacto.
- O mapa de rede mostra os dispositivos como nós.

Modelos do catálogo (família **Rede**): interface de rede em baixo, dispositivo inacessível.
