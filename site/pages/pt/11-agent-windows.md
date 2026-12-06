---
id: agent-windows
path: /pt/docs/agent-windows/
title: Instalar o agente no Windows
nav: Windows
section: Instalar o agente
order: 11
updated: 2026-11-19
description: Instalar o hypha-agent no Windows e no Windows Server com um só comando PowerShell; serviço, registos de eventos, atualização e desinstalação.
lead: Um serviço Windows, «Hypha Agent», que lê os contadores de desempenho, os registos de eventos e os serviços.
---
## Pré-requisitos

- Windows Server 2016 ou posterior, ou Windows 10 e 11, de 64 bits (amd64).
- PowerShell executada **como administrador**.
- Acesso HTTPS de saída a `hypha.s33d.fr`. O agente não abre nenhuma porta.
- Uma chave de ingestão (**Definições › Chaves de API**).

## Instalar com um só comando

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

O início da linha ativa o TLS 1.2, que a PowerShell 5.1 não tem por omissão no Windows Server 2016 e 2019. A página **Definições › Instalar o agente** fornece este comando pronto a colar.

O script transfere o `hypha-agent.exe` para `C:\Program Files\Hypha`, verifica a sua soma SHA-256, escreve `C:\ProgramData\Hypha\hypha.yaml` e depois instala e arranca o serviço **Hypha Agent** (nome curto `HyphaAgent`), arranque automático, conta LocalSystem, reiniciado em caso de falha.

As variáveis `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` e `HYPHA_TLS_PIN` (através do `curl.exe`, Windows Server 2019 e posteriores) funcionam como no [Linux](/pt/docs/agent-linux/#install-in-one-command).

## Verificar

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## O que o agente recolhe por omissão

- CPU, memória (incluindo a memória consolidada), ficheiro de paginação, discos, E/S, rede, processos.
- Os registos de eventos **Sistema** e **Aplicação** (lista definida e filtrada por `logs.windows_eventlog`, consulte [Windows](/pt/docs/windows/)).
- Contadores de desempenho e consultas WMI à sua escolha, controladores de domínio Active Directory e servidores DNS: consulte [Windows](/pt/docs/windows/).
- Serviços: um serviço automático parado é comunicado no Windows Server. Os serviços de atualização conhecidos por pararem sozinhos são excluídos; acrescente os seus em `checks.windows_services_exclude`.
- Atualizações do Windows pendentes, relógio (`w32tm`), certificados do arquivo do computador.
- IIS, SQL Server, Exchange e Hyper-V quando presentes. Consulte [Integrações](/pt/docs/integrations/) e [Virtualização](/pt/docs/virtualization/).

Numa edição de ambiente de trabalho, os serviços parados não são comunicados por omissão: defina `checks.windows_auto_services: always` para os acompanhar.

## Software antivírus

Alguns antivírus retêm ou recusam o primeiro arranque de um executável que não conhecem. Se uma instalação ou uma atualização falhar com «Acesso negado», autorize `C:\Program Files\Hypha\hypha-agent.exe`. Durante uma atualização automática, o agente espera até 3 minutos que o novo binário responda; caso contrário, conserva o antigo e tenta de novo uma hora depois, no máximo três vezes.

## Atualizar

Execute de novo o comando de instalação, ou deixe a frota atualizar-se sozinha com `auto_update: true`: consulte [Frota e atualizações](/pt/docs/fleet/).

## Desinstalar

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

O serviço e o binário são removidos. `C:\ProgramData\Hypha` (configuração e estado) fica no lugar.
