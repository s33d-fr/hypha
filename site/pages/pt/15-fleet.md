---
id: fleet
path: /pt/docs/fleet/
title: Frota de agentes e atualizações assinadas
nav: Frota e atualizações
section: Instalar o agente
order: 15
updated: 2026-11-19
description: Acompanhar a versão e o estado de cada agente, atualizar uma frota inteira a partir da interface, com binários assinados e verificados.
lead: Escolha uma versão alvo na interface e cada agente atualiza-se sozinho depois de verificar a assinatura do binário.
---
## A página Agentes

**Definições › Agentes** lista todos os agentes: anfitrião, versão (colorida quando desatualizada), sistema, último contacto, estado de cada coletor e integração, capacidades (ações, testes sintéticos privados, atualização automática, dispositivos SNMP) e último erro.

## O canal de controlo

O agente consulta o servidor de 30 em 30 segundos (`control.interval`). Lê a sua versão alvo, as ações aprovadas e os testes sintéticos que lhe estão atribuídos. O servidor nunca se liga ao agente: nenhuma porta é aberta nas suas máquinas.

## Atualizar uma frota

1. Defina `auto_update: true` na configuração dos agentes em causa.
2. Em **Definições › Agentes**, selecione um agente, vários, ou toda a frota de um sistema, e escolha a versão alvo.
3. Acompanhe o estado em direto: transferência, verificação, instalação e depois a nova versão no contacto seguinte.

Em cada atualização, o agente:

1. transfere `SHA256SUMS` e a sua assinatura `SHA256SUMS.sig` a partir de `<url>/install/`;
2. verifica a assinatura **ed25519** com a chave pública integrada no agente;
3. transfere o binário da sua plataforma e verifica a sua soma SHA-256;
4. executa o novo binário para verificar a sua versão e a configuração atual;
5. instala-o e reinicia: no Linux através do systemd, no Windows através de um processo desligado.

Uma assinatura em falta ou errada pára tudo: o agente conserva o seu binário e comunica a falha. Uma falha é repetida uma hora depois, no máximo três vezes. O agente nunca volta a uma versão mais antiga, a não ser que o escolha explicitamente.

No Linux, `/usr` permanece só de leitura para o agente: prepara o binário verificado em `/var/lib/hypha`, e o arranque seguinte da unidade verifica de novo a assinatura e instala-o.

Num contentor, o agente nunca se atualiza sozinho: altere a versão da imagem.

## Alojamento próprio

O kit de alojamento próprio serve os binários assinados e a sua assinatura em `/install/` no seu servidor: os seus agentes atualizam-se a partir das suas instalações, sem alcançar a S33D.
