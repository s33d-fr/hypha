---
id: agent-linux
path: /pt/docs/agent-linux/
title: Instalar o agente no Linux
nav: Linux
section: Instalar o agente
order: 10
updated: 2026-11-19
description: Instalar o hypha-agent no Linux com um só comando, ou a partir de pacotes .deb e .rpm; verificá-lo, atualizá-lo e desinstalá-lo.
lead: Um único binário sem dependências, para amd64 e arm64. Funciona como serviço systemd e usa menos de um por cento de um núcleo.
---
## Pré-requisitos

- Uma distribuição com systemd, em amd64 ou arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, Raspberry Pi OS de 64 bits…).
- Acesso HTTPS de saída a `hypha.s33d.fr`, diretamente ou através de um proxy. O agente não abre nenhuma porta no anfitrião.
- Uma chave de ingestão: **Definições › Chaves de API**, ou o botão **Criar uma chave e inseri-la** da página **Instalar o agente**.

## Instalar com um só comando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

O script transfere o binário para a sua arquitetura, verifica a sua soma SHA-256, escreve `/etc/hypha/hypha.yaml` (modo 600), instala a unidade `hypha-agent.service` e arranca-a. Não faz nenhuma pergunta e pode ser executado de novo: a mesma versão não reinicia o serviço.

Variáveis aceites:

| Variável | Função |
|---|---|
| `HYPHA_API_KEY` | chave de ingestão, obrigatória na primeira instalação |
| `HYPHA_URL` | servidor de destino, `https://hypha.s33d.fr` por omissão; o seu endereço em alojamento próprio |
| `HYPHA_TAGS` | etiquetas acrescentadas a tudo o que o agente envia: `env:prod,role:web` ou `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | nome do anfitrião no HYPHA (nome do sistema por omissão) |
| `HYPHA_LANG` | Idioma do registo local e da linha de comandos do agente (`en`, `de`, `ja`…), definido na criação do ficheiro; o comando apresentado em **Definições › Instalar o agente** utiliza o da interface; `fr` por predefinição |
| `HYPHA_FORCE_CONF` | `1` reescreve `api_key` e `url` numa configuração existente |
| `HYPHA_TLS_PIN` | servidor em alojamento próprio com certificado autoassinado ou de autoridade interna: impressão digital `sha256//…` da sua chave pública, indicada em **Definições › Instalar o agente**; as transferências verificam-na e a configuração conserva-a (`tls_pin`) |

`HYPHA_TAGS` e `HYPHA_HOSTNAME` só se aplicam quando o ficheiro é criado: uma configuração existente nunca é reescrita, exceto `api_key` e `url` com `HYPHA_FORCE_CONF=1`.

## Instalar a partir de um pacote

Os pacotes `.deb` e `.rpm` são publicados junto do binário, em [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

O pacote instala a configuração de exemplo. Defina `api_key` em `/etc/hypha/hypha.yaml` e depois:

```bash
sudo systemctl start hypha-agent
```

Um agente instalado a partir de um pacote é atualizado pelo gestor de pacotes; o script de instalação recusa então substituí-lo.

## Verificar

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

O anfitrião aparece em **Infraestrutura** em menos de um minuto. **Definições › Agentes** mostra a sua versão, o estado de cada coletor e o último erro.

## O que o agente recolhe por omissão

- Métricas do sistema de 15 em 15 segundos: CPU, memória, swap, discos, E/S, rede, carga, processos.
- O diário do systemd (`journalctl`), retomado a partir do último envio bem-sucedido.
- Uma fotografia dos processos e das ligações de rede a cada minuto.
- Contentores Docker se `/var/run/docker.sock` existir.
- Inventário de hardware e de software no arranque, depois de 6 em 6 horas.
- Unidades systemd em falha e temporizadores atrasados, atualizações pendentes, relógio, certificados, sensores e discos SMART quando as ferramentas estão presentes.
- Software detetado: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix e as outras [integrações](/pt/docs/integrations/).

Tudo se define em `/etc/hypha/hypha.yaml` e `/etc/hypha/conf.d/*.yaml`: consulte a [referência de configuração](/pt/docs/configuration/).

## Privilégios e pegada

- O agente executa-se como `root` para ler todos os registos e o `/proc` de cada processo.
- A unidade systemd reforça-o: `/usr`, `/boot` e `/etc` só de leitura para ele, `/home` só de leitura, `/tmp` privado, sem escalada de privilégios; só escreve em `/var/lib/hypha`.
- Prioridade baixa (`Nice=10`, classe de E/S inativa) e limites em caso de descontrolo: 25 % de um núcleo, 256 MB de memória.
- Se o servidor estiver inacessível, os envios aguardam num buffer em disco (256 MB por omissão) e saem depois.

## Atualizar

- Script: execute de novo o comando de instalação; só uma nova versão reinicia o serviço.
- Automática: com `auto_update: true`, o agente segue a versão alvo definida em **Definições › Agentes** e verifica a assinatura de cada binário. Consulte [Frota e atualizações](/pt/docs/fleet/).
- Pacote: `apt upgrade` ou `dnf upgrade` depois de transferir o novo pacote.

## Desinstalar

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

A configuração (`/etc/hypha`) e o estado (`/var/lib/hypha`) são conservados. Para apagar tudo: `sudo rm -rf /etc/hypha /var/lib/hypha`. Um agente instalado a partir de um pacote remove-se com `apt remove hypha-agent` ou `dnf remove hypha-agent`.
