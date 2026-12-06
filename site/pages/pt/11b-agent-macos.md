---
id: agent-macos
path: /pt/docs/agent-macos/
title: Instalar o agente no macOS
nav: macOS
section: Instalar o agente
order: 11
updated: 2026-12-04
description: Instalar o hypha-agent no macOS com um só comando, como daemon launchd; o que recolhe, verificá-lo, atualizá-lo e desinstalá-lo.
lead: O mesmo agente, como daemon launchd, para Mac com chip Apple e Mac Intel.
---
## Pré-requisitos

- Um Mac com chip Apple (arm64) ou Intel (amd64). Com o Rosetta, o script escolhe mesmo assim o binário arm64.
- Uma conta de administrador (`sudo`).
- HTTPS de saída para `hypha.s33d.fr`. O agente não abre nenhuma porta de rede.
- Uma chave de ingestão: **Definições › Chaves de API**, ou o botão **Criar uma chave e inseri-la** da página **Instalar o agente**.

## Instalar com um só comando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

O script transfere o binário, verifica a sua soma SHA-256, escreve `/etc/hypha/hypha.yaml` (modo 600), instala o daemon `fr.s33d.hypha-agent` em `/Library/LaunchDaemons` e depois arranca-o. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` e `HYPHA_TLS_PIN` funcionam como no [Linux](/pt/docs/agent-linux/).

| Caminho | Conteúdo |
|---|---|
| `/usr/local/bin/hypha-agent` | o binário |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | a configuração |
| `/var/lib/hypha` | o estado e o buffer de envio |
| `/var/log/hypha-agent.log` | o registo do agente, que ele próprio roda aos 10 MB |

Transferido pelo `curl`, o binário não tem o atributo de quarentena: o Gatekeeper não o bloqueia.

## Verificar

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## O que o agente recolhe no macOS

- Métricas do sistema de 15 em 15 segundos: CPU, memória, swap, volumes, E/S, rede, carga, processos, descritores abertos. A ocupação do disco lê-se em `/System/Volumes/Data`: os volumes que o macOS monta para si próprio (sistema selado, VM, Preboot…) ficam de fora.
- Uma fotografia dos processos e das ligações de rede a cada minuto.
- Inventário no arranque, depois de 6 em 6 horas: modelo, número de série, firmware, chip, memória, discos NVMe e SATA (`system_profiler`), versão do macOS, fórmulas e casks do Homebrew, aplicações em `/Applications`.
- Atualizações pendentes: a lista que o macOS guarda após a sua própria verificação. O agente nunca consulta a Apple.
- Daemons launchd: um daemon de terceiros em `/Library/LaunchDaemons` que deve manter-se em execução (`KeepAlive`) e que é encontrado parado em duas leituras seguidas põe a verificação `launchd.job` em crítico. `checks.launchd_jobs` acrescenta daemons cujo estado é comunicado a cada leitura. Os daemons da Apple não são vigiados.
- Portas à escuta na rede (verificação `defense.listeners`) e o software detetado, como no Linux.

O que o agente não vê no macOS: o registo unificado (nenhuma recolha dos registos do sistema, nenhuma contagem das falhas de autenticação), a espera de disco (`iowait`) e a necessidade de reiniciar após uma atualização, que o macOS não publica. As ações remotas (reiniciar um serviço) não existem para o launchd.

## Atualizar

- Script: execute de novo o comando de instalação; só uma nova versão reinicia o daemon.
- Automática: com `auto_update: true`, o agente segue a versão alvo definida em **Definições › Agentes**, verifica a assinatura do binário, substitui-o e termina; o launchd arranca o novo. Consulte [Frota e atualizações](/pt/docs/fleet/).

## Desinstalar

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

O daemon e o binário são removidos; a configuração, o estado e o registo ficam. Para apagar tudo: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
