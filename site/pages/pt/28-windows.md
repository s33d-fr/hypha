---
id: windows
path: /pt/docs/windows/
title: "Windows: registos de eventos, contadores, WMI, Active Directory e DNS"
nav: Windows
section: Integrações
order: 28
updated: 2026-11-21
description: Monitorizar o Windows e o Windows Server com o HYPHA - registos de eventos filtrados por canal, nível, origem e ID de evento, contadores de desempenho e consultas WMI à sua escolha, controladores de domínio Active Directory e servidores DNS da Microsoft.
lead: Os registos de eventos que escolher, os contadores e as classes WMI do seu software, e duas funções do Windows Server vigiadas de origem - Active Directory e DNS.
---
O agente Windows ([instalação](/pt/docs/agent-windows/)) executa-se como serviço na conta do sistema: lê todos os registos, incluindo Segurança, e os contadores de desempenho do anfitrião. Tudo o que se segue é só de leitura.

## Registos de eventos

Por omissão, o agente envia os registos **Sistema** e **Aplicação**. A lista `logs.windows_eventlog` aceita nomes de canais, ou objetos com filtros:

```yaml
logs:
  windows_eventlog:
    - System
    - channel: Application
      exclude_providers: ["Microsoft-Windows-Security-SPP"]   # sources left out (glob patterns)
    - channel: Security
      event_ids: [4625, 4740, "4720-4726", 4728, 4732, 4756]  # IDs or ranges
      service: windows-security                                # instead of the source name
      tags: {role: dc}
    - channel: Microsoft-Windows-TaskScheduler/Operational
      levels: [critical, error, warning]
```

| Definição | Efeito |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; vazio = todos |
| `event_ids`, `exclude_event_ids` | IDs (`4625`) ou intervalos (`4624-4634`) mantidos ou excluídos |
| `local_event_ids` | IDs que o agente lê para as suas próprias verificações (defesa do anfitrião), nunca enviados; inclua-os também em `event_ids` quando essa lista estiver definida |
| `providers`, `exclude_providers` | origens (fornecedores) mantidas ou excluídas, sem distinção de maiúsculas, padrões `*` e `?` permitidos |
| `service` | serviço HYPHA das linhas do canal (por omissão: o nome da origem) |
| `tags` | etiquetas acrescentadas às linhas do canal |

Sem uma entrada `Security` na lista, o agente lê por predefinição os eventos 4624 e 4625 desse canal para a [defesa do anfitrião](/pt/docs/boxes-and-defense/), apenas no anfitrião: nenhuma destas linhas é enviada. Uma entrada `Security` da sua lista prevalece, com os seus filtros.

Os níveis e os IDs mantidos entram na consulta XPath enviada ao Windows: o registo de Segurança de um controlador de domínio não é lido por inteiro. Um evento filtrado não é enviado, mas a posição de leitura avança: nada é relido após um reinício. Os eventos de Segurança estão no nível 0; filtre-os com `audit_success` e `audit_failure`, não com `information`. Um canal nomeado (`…/Operational`, `…/Admin`) é lido como qualquer outro; `wevtutil el` lista-os.

Cada linha tem a origem `eventlog` e os atributos `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 a 5), `.level_name` (os nomes de `levels` acima), `.audit` (`success` ou `failure`), `.task`, `.opcode`, `.keywords`, as etiquetas produzidas pelo Windows na sua própria língua (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` e os dados do evento (`@eventlog.data.TargetUserName`…). Exemplo de pesquisa: `source:eventlog @eventlog.event_id:4625`.

A métrica `windows.eventlog.events` conta os eventos recolhidos por canal (`channel`) e estado (`status`). Modelos de monitores (família **Windows** do catálogo): evento Windows crítico, encerramento inesperado (6008), falhas de início de sessão (4625, acrescente o canal Segurança), conta bloqueada (4740), erros por registo. Painel pronto a usar: «Journaux d'événements Windows».

## Contadores de desempenho

Os contadores do seu software, à sua escolha, em `integrations.perf_counters`: um conjunto por software, lidos em conjunto.

```yaml
integrations:
  perf_counters:
    - name: sql-locks                    # instance_name tag
      namespace: sqlserver               # metric prefix (default: the name)
      interval: 30s                      # 10 s to 1 h
      timeout: 10s
      max_series: 500
      counters:
        - path: '\SQLServer:Locks(_Total)\Lock Waits/sec'
          metric: locks.waits            # → sqlserver.locks.waits
          unit: operation_per_second
        - path: '\PhysicalDisk(*)\Avg. Disk sec/Read'
          instance_tag: disk             # one series per instance, tagged disk
          exclude_instances: [_Total]
```

Os caminhos usam os **nomes em inglês** dos objetos e dos contadores, seja qual for a língua do Windows (a PowerShell mostra-os traduzidos). A lista em inglês: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` lê todas as instâncias (uma série cada, filtradas por `instances` e `exclude_instances`, padrões glob); uma instância nomeada (`(_Total)`) dá uma única série. Sem `metric`, o nome vem do contador: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Os contadores «/sec» já são taxas.

Salvaguardas: para além de `max_series`, as séries seguintes são descartadas; uma leitura que exceda `timeout` é abandonada, e nenhuma outra começa antes de ela regressar. A verificação `perf_counters.can_collect` passa a aviso quando um contador não existe no anfitrião ou séries são descartadas, e a crítica quando nada pode ser lido. Métricas de leitura: `perf_counters.series`, `.series.dropped`, `.duration`.

## Consultas WMI

Para o que os contadores não dizem (estados, tamanhos, classes específicas de um software), `integrations.wmi` executa consultas WQL só de leitura:

```yaml
integrations:
  wmi:
    - name: os
      class: Win32_OperatingSystem
      properties: [FreePhysicalMemory, NumberOfProcesses]
    - name: physical-disks
      wmi_namespace: root\Microsoft\Windows\Storage   # root\cimv2 by default
      class: MSFT_PhysicalDisk
      properties: [{property: HealthStatus, metric: health}]
      tag_by: [FriendlyName]             # text properties turned into tags
    - name: stopped-services
      class: Win32_Service
      properties: [ExitCode]
      filter: "StartMode = 'Auto' AND State = 'Stopped'"
      tag_by: [Name]
      interval: 5m
```

Cada propriedade numérica de cada linha torna-se uma série `<namespace>.<metric>` (por omissão: o nome da propriedade, `FreePhysicalMemory` → `free_physical_memory`), etiquetada por `tag_by` (`FriendlyName` → `friendly_name`). Os inteiros de 64 bits, devolvidos como texto pelo WMI, são convertidos; uma propriedade não numérica é assinalada (coloque-a em `tag_by`). Intervalo de 15 s a 1 h (1 min por omissão), mesmas salvaguardas `timeout` e `max_series` que os contadores. A verificação `wmi.can_query` passa a aviso quando a consulta não devolve nenhuma linha, e a crítica quando falha. Métricas: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Para uma taxa, prefira o contador de desempenho: uma classe `Win32_PerfFormattedData_*` lida de vez em quando dá médias pouco fiáveis.

As listas `perf_counters` e `wmi` de vários ficheiros `conf.d` somam-se. Modelos de monitores (família **Collecte générique**): contadores de desempenho ilegíveis, consulta WMI em falha. Painel pronto a usar: «Compteurs de performance et WMI».

## Active Directory

Num controlador de domínio (serviço NTDS presente), o agente ativa-se sozinho: `integrations.active_directory: {enabled: auto}` (`false` para o desativar).

- **De 30 em 30 s**, contadores: sessões LDAP, pesquisas, escritas e binds e a sua duração (`active_directory.ldap.*`), leituras, escritas e pesquisas no diretório (`.ds.*`), replicação de entrada e de saída e operações pendentes (`.dra.*`), fila ATQ, autenticações Kerberos e NTLM (`.kerberos.*`, `.ntlm.authentications`), semáforos do Netlogon, o estrangulamento da autenticação NTLM (`.netlogon.*`).
- **De 30 em 30 s**, verificação `active_directory.service` dos serviços da função presentes: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (um serviço desativado é ignorado); `active_directory.can_connect` crítica quando o NTDS está parado ou os seus contadores ilegíveis.
- **De 5 em 5 min**, através da PowerShell (módulo ActiveDirectory, servido pelo ADWS): parceiros de replicação de entrada, verificação `active_directory.replication` por parceiro e partição (aviso em caso de falha, crítica sem êxito há 24 h ou nunca), idade do último êxito (`.replication.age`), funções FSMO detidas (`.fsmo_roles`, e na mensagem de `can_connect`), verificação `active_directory.sysvol` (partilhas SYSVOL e NETLOGON).
- Registos **Directory Service** e **DFS Replication** acrescentados à recolha (`logs: false` para os excluir; uma entrada para o mesmo canal em `logs.windows_eventlog` prevalece, com os seus filtros).

Modelos de monitores (família **Active Directory**): controlador de domínio em baixo, serviço da função parado, replicação em falha, SYSVOL ou NETLOGON não partilhados, binds LDAP lentos, estrangulamento do Netlogon (NTLM). Painel pronto a usar: «Active Directory». Para as falhas de início de sessão e as contas bloqueadas, acrescente o canal Segurança (ver acima).

## DNS da Microsoft

Num servidor DNS Windows (serviço DNS presente), o mesmo princípio: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **De 30 em 30 s**: consultas recebidas (UDP, TCP, descartadas), respostas, consultas recursivas e as suas falhas e tempos limite, atualizações dinâmicas (`windows_dns.*`); atualizações rejeitadas, atualizações seguras falhadas, transferências de zona bem-sucedidas e falhadas, contadas entre duas leituras; memória da cache e da base de dados.
- **De 30 em 30 s**, o agente faz ao servidor uma verdadeira pergunta SOA: `windows_dns.can_connect` crítica quando o serviço está parado, não responde, responde com um erro (REFUSED, SERVFAIL…) ou sem autoridade; tempo de resposta `windows_dns.response_time`.
- **De 5 em 5 min**, através da PowerShell (módulo DnsServer): verificação `windows_dns.zone` por zona (aviso quando em pausa ou quando a última transferência de uma zona secundária falhou, crítica quando encerrada ou expirada), número de série das zonas primárias (`windows_dns.zone.serial`), idade da última transferência bem-sucedida das zonas secundárias.
- Registo **DNS Server** acrescentado à recolha. As alterações de registos estão no canal `Microsoft-Windows-DNSServer/Audit`; acrescente-o a `logs.windows_eventlog` se quiser conservá-las (volumoso com muitas atualizações dinâmicas).

Modelos de monitores (família **DNS Microsoft**): servidor DNS silencioso, zona em falha, falhas de recursão. Painel pronto a usar: «DNS Microsoft».

## WSUS

A sonda está **desativada por omissão**: só arranca por decisão explícita, no próprio servidor WSUS (`integrations.wsus.enabled: true`). Lê a API de administração do WSUS (PowerShell, assembly `Microsoft.UpdateServices.Administration`, instalada com a consola da função), só de leitura: nada é aprovado, recusado, sincronizado nem limpo.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **De 60 em 60 s**: serviços da função (`WsusService`, IIS `W3SVC`, base de dados interna `MSSQL$MICROSOFT##WID`), verificação `wsus.service` por serviço.
- **De 5 em 5 min**, a cada minuto enquanto uma falha for vista: computadores (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), atualizações (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), sincronização (`wsus.sync.age` desde a última bem-sucedida, `wsus.sync.duration`, `wsus.sync.failed`), tamanho da SUSDB (base de dados interna) e espaço livre da pasta de conteúdo (`wsus.database.size`, `wsus.content.free`).
- Verificações: `wsus.can_connect` (serviço parado ou API em falha: CRIT), `wsus.sync` (última sincronização falhada: CRIT, com a mensagem do WSUS; nenhuma bem-sucedida, mais antiga do que `sync_max_age`, ou cancelada: WARN; em curso: OK), `wsus.app_pool` (pool IIS `WsusPool` parado: CRIT).

Modelos de monitores: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Painel pronto a usar: **WSUS**.

Testado num servidor WSUS de teste (Windows Server 2025 em francês, base de dados interna WID), visto no HYPHA: nunca sincronizado (WARN), primeira sincronização com o Microsoft Update em curso (OK), WsusService e pool WsusPool parados (CRIT, depois OK no regresso), falha de sincronização causada por um proxy inexistente (CRIT, com a mensagem do WSUS). Ainda não visto num servidor real: uma sincronização bem-sucedida (a primeira sincronização das categorias demorou mais de uma hora na máquina de teste) e computadores cliente a comunicar.

## Compatibilidade

Windows Server 2016 e posteriores, mais Windows 10 e 11 para registos, contadores e WMI. Comprovado no Windows Server 2025 em francês, único controlador de domínio de um domínio com DNS integrado no diretório: a replicação entre vários controladores e as zonas secundárias são lidas mas ainda não foram comprovadas num servidor real.
