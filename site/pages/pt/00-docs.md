---
id: docs
path: /pt/docs/
title: Documentação do HYPHA
nav: Visão geral
section: Começar
order: 1
updated: 2026-11-20
description: "Documentação do HYPHA, a plataforma de supervisão da S33D: instalar o agente, ligar integrações, acompanhar métricas, registos e rastreios, alertar e reparar."
lead: O HYPHA supervisiona servidores, aplicações, redes e clouds. Indica-lhe a causa de uma avaria na sua língua e propõe a reparação, que aprova com um clique.
---
## Por onde começar

<div class="cards">
<a class="card" href="/pt/docs/getting-started/"><b>Começar</b><span>Criar uma conta, instalar o primeiro agente, receber o primeiro alerta.</span></a>
<a class="card" href="/pt/docs/videos/"><b>Vídeos</b><span>Sete demonstrações curtas gravadas na interface real.</span></a>
<a class="card" href="/pt/docs/agent-linux/"><b>Instalar o agente</b><span>Linux, Windows, Docker e Kubernetes.</span></a>
<a class="card" href="/pt/docs/integrations/"><b>Integrações</b><span>Bases de dados, correio, servidores web, SNMP, clouds e hipervisores.</span></a>
<a class="card" href="/pt/docs/monitors/"><b>Monitores</b><span>Limiares, anomalias, previsões e mais de 90 modelos prontos a usar.</span></a>
<a class="card" href="/pt/docs/explain-and-repair/"><b>Explicar e reparar</b><span>A causa de uma avaria, as suas provas, depois a ação aprovada com um clique.</span></a>
<a class="card" href="/pt/docs/api/"><b>API</b><span>Chaves, receção de dados, OpenTelemetry, automatização.</span></a>
<a class="card" href="/pt/docs/self-hosting/"><b>Alojamento próprio</b><span>O mesmo software no seu servidor, os seus dados ficam consigo.</span></a>
</div>

## O que o HYPHA faz

- **Infraestrutura**: anfitriões Linux e Windows, processos, rede, contentores, inventário de hardware e de software, certificados.
- **Registos**: recolha, pesquisa de texto integral, facetas, padrões, filtros de exclusão, ocultação de dados sensíveis.
- **Rastreios**: OpenTelemetry, mapa de serviços, seguimento de erros, monitorização de utilizadores reais (RUM).
- **Rede e clouds**: dispositivos SNMP, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alertas**: monitores, vista Problemas, doze tipos de canal, incluindo notificações push para o telemóvel, períodos de inatividade programada, escalonamentos, incidentes, SLO, páginas de estado.
- **Explicar e reparar**: a IA da S33D descreve a causa provável com as suas provas; uma ação nomeada é aprovada com um clique e o agente executa-a.

## Duas formas de o utilizar

| | Serviço alojado | Alojamento próprio |
|---|---|---|
| Onde ficam os dados | na infraestrutura própria da S33D, em França | no seu servidor |
| Fórmulas | Découverte (gratuita), Pro, Entreprise | Libre (gratuita) |
| Arranque | uma conta S33D, depois o agente | `docker compose up -d`, depois o agente |

As fórmulas e os preços estão na página [Preços](/pt/pricing/). O servidor é distribuído sob a licença AGPL v3, o agente sob a licença Apache 2.0.

## Vocabulário do HYPHA

- **Espaço de trabalho**: a sua organização no HYPHA. Os membros, as chaves, os monitores e os dados pertencem a um espaço de trabalho.
- **Agente**: o programa `hypha-agent`, instalado em cada máquina. Envia métricas, registos e verificações, e consulta os dispositivos e as API que lhe indicar.
- **Anfitrião**: uma máquina monitorizada. Um dispositivo SNMP ou um recurso cloud também aparece como anfitrião.
- **Monitor**: uma regra que avalia dados e muda de estado (OK, aviso, alerta, sem dados).
- **Grupo**: uma linha de um monitor, por exemplo `host:web-02` para um monitor agrupado por anfitrião.
