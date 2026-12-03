---
id: security
path: /pt/docs/security/
title: Segurança
nav: Segurança
section: Administrar
order: 54
updated: 2026-12-02
description: "Medidas de segurança do HYPHA: agente sem porta aberta, atualizações assinadas, conectores só de leitura, reparações em lista de autorização, chaves com hash, ocultação, auditoria, alojamento em França."
lead: O que o HYPHA faz para limitar o que um agente, uma chave ou uma conta podem fazer, e para onde vão os seus dados.
---
## O agente

- **Nenhuma porta aberta** por predefinição no anfitrião: o agente envia os seus dados em HTTPS e consulta ele próprio o servidor para obter instruções. O StatsD e o relé OTLP só escutam no loopback; qualquer outro endereço desencadeia um aviso.
- **Receções de rede, desativadas por predefinição**: duas receções abrem uma porta em todos os endereços do anfitrião quando as ativa. As traps SNMP (`snmp.traps`) escutam na porta UDP 162. A receção syslog (`syslog`) escuta na porta 514 em UDP e TCP. Para as restringir, defina um endereço de escuta preciso (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), limite os emissores syslog admitidos com `syslog.allowed_sources` e filtre estas portas na firewall.
- **Routers e defesa**: o agente lê o router só em leitura e não altera nada nele; dos dispositivos ligados só sai da rede o seu número, e cada abertura do router é enviada com a sua porta e o endereço local de destino. Os registos de acesso web são lidos no local e nunca enviados. Os inícios de sessão do Windows (4624, 4625), que o agente lê por omissão para a defesa, ficam no anfitrião, a menos que liste o canal Security. Para reconhecer os dispositivos já vistos, o agente guarda no anfitrião um hash com sal dos seus endereços MAC; esse hash não é anónimo e nunca sai do anfitrião. A defesa deteta e não bloqueia nada. Veja [Routers e defesa](/pt/docs/boxes-and-defense/).
- **Certificado do servidor verificado**; desativar a verificação (`tls_skip_verify`) desencadeia um aviso.
- **Privilégios**: no Linux, o agente executa-se como root para ler todos os registos e o `/proc`. A unidade systemd reforça-o: `/usr`, `/boot` e `/etc` só de leitura para ele, `/home` só de leitura, `/tmp` privado, sem escalada de privilégios, escritas apenas em `/var/lib/hypha`, limites de CPU e de memória. No Windows, executa-se como serviço LocalSystem.
- **Configuração**: `hypha.yaml` em modo 600. Os segredos (SNMP, bases de dados, clouds) ficam na configuração do agente e nunca vão para o servidor; o `check-config` mostra-os ocultados.

## Atualizações assinadas

Cada binário publicado é listado em `SHA256SUMS`, assinado com **ed25519**. O agente verifica a assinatura com a chave pública nele integrada, depois a soma do binário e executa-o em seguida para verificar a sua versão e a configuração, antes de o instalar. Uma assinatura em falta ou errada pára a atualização. Consulte [Frota e atualizações](/pt/docs/fleet/).

A instalação por script verifica a soma SHA-256 do binário transferido.

## Conectores só de leitura

Cada conector pede a menor permissão de leitura que o fornecedor oferece:

| Conector | Permissão pedida |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | função Reader na subscrição |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | chave «consumer» limitada a `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | função ReadOnly |
| Proxmox VE | token com a função PVEAuditor |
| Kubernetes | `get`, `list`, `watch` em nós, pods, eventos, cargas de trabalho; sem secrets, registos nem `exec` |
| Bases de dados | `pg_monitor`, `PROCESS` e `REPLICATION CLIENT`, `clusterMonitor`, etiqueta `monitoring` do RabbitMQ; sessões só de leitura |
| SNMP | conta v3 só de leitura, `authPriv` recomendado |

## Reparações em lista de autorização

As ações remotas estão desativadas por omissão. Quando ativas, só deixam passar ações nomeadas, sobre os serviços permitidos pela configuração do anfitrião, com uma lista de recusa (SSH, o próprio agente, systemd). Nenhum comando livre; um script é designado pelo seu nome, o seu caminho vem do anfitrião. Uma ação tem de ser aprovada por um administrador e expira se ninguém a recolher. Consulte [Explicar e reparar](/pt/docs/explain-and-repair/).

## Contas, chaves e registos

- Quatro funções (só leitura, membro, administrador, proprietário).
- Chaves de 40 carateres aleatórios; o HYPHA só conserva a sua impressão digital SHA-256 e mostra-as uma única vez. Uma chave de ingestão não abre a API da interface.
- Os segredos dos canais de notificação nunca voltam a ser mostrados.
- O [registo de auditoria](/pt/docs/accounts-and-roles/#audit-log) conserva toda a escrita, o seu autor e o endereço IP durante 13 meses.

## Dados

- Serviço alojado: na infraestrutura própria da S33D, em França. Cifragem em trânsito (HTTPS).
- As explicações e as análises post-mortem são escritas pelo modelo da S33D, nos seus próprios servidores: nada vai para um fornecedor de IA.
- A [ocultação](/pt/docs/logs/#masking-sensitive-data) remove os segredos dos registos antes de serem escritos, por omissão para a regra `secrets`.
- Os testes sintéticos e os webhooks executados a partir da S33D só visam endereços públicos: a rede interna da S33D está fechada para eles.
- As páginas de estado públicas e os painéis partilhados só expõem o que escolheu.
- Alojamento próprio: nada sai do seu servidor.

O tratamento de dados pessoais é descrito na [política de privacidade](/pt/privacy/).

## Comunicar uma vulnerabilidade

Escreva para [contact@s33d.fr](mailto:contact@s33d.fr) com os passos para a reproduzir. Pedimos-lhe que nos dê tempo para a corrigir antes de qualquer divulgação.
