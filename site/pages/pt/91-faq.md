---
id: faq
kind: page
path: /pt/faq/
title: Perguntas frequentes sobre o HYPHA
updated: 2026-11-19
description: "Respostas às perguntas comuns sobre o HYPHA: preço, fórmulas, alojamento dos dados, agente, segurança, IA, alojamento próprio, cancelamento."
lead: Respostas curtas às perguntas que mais nos colocam. A documentação tem os pormenores.
---
## O produto

### O que é o HYPHA?

O HYPHA é a plataforma de supervisão da S33D: métricas de servidores, registos, rastreios, rede, clouds, alertas e páginas de estado, num só lugar. Indica-lhe a causa provável de uma avaria com as suas provas, na sua língua, e propõe depois a reparação, que aprova com um clique.

### O que pode monitorizar?

Servidores Linux e Windows, contentores Docker, clusters Kubernetes, bases de dados (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), servidores web e de correio, switches, NAS, impressoras e UPS por SNMP, contas AWS, Azure, Google Cloud, OVHcloud e Scaleway, hipervisores vSphere, Proxmox, Hyper-V e KVM, sítios e API através de testes sintéticos, e as suas aplicações através do OpenTelemetry.

### O HYPHA substitui as nossas ferramentas atuais?

O HYPHA cobre a monitorização de infraestruturas, os registos, os rastreios, os testes sintéticos, os alertas, os incidentes e as páginas de estado. Os nomes das suas métricas seguem as convenções do Datadog, e recebe OpenTelemetry e StatsD: os seus painéis e as aplicações instrumentadas adaptam-se rapidamente.

### Em que línguas?

A interface, a documentação e as explicações de avarias existem em francês e em inglês.

## Preços e fórmulas

### O HYPHA é gratuito?

Sim, de duas formas: a fórmula **Libre** (o software no seu servidor, sem limites) e a fórmula **Découverte** (alojada pela S33D, 5 anfitriões, sem cartão de crédito). A fórmula **Pro** custa 2 € sem IVA por anfitrião por mês, ou 1,50 € numa fórmula anual. Consulte os [preços](/pt/pricing/).

### Como são contados os anfitriões?

Ao consumo real, à hora, ao longo do mês, não ao pico. Um servidor em funcionamento dez dias em trinta conta como um terço de anfitrião-mês. Um dispositivo SNMP ou um recurso cloud lido por um conector custa 0,50 € sem IVA por mês na Pro.

### O que acontece quando atinjo um limite da Découverte?

O que o ultrapassa é recusado e a interface di-lo: um sexto anfitrião não é armazenado, os registos para além de 500 MB são recusados até à meia-noite UTC, as explicações voltam no dia 1 do mês. Nada é alguma vez faturado sem passar para uma fórmula paga.

### Há compromisso?

Não na fórmula mensal: pára quando quiser, a subscrição decorre até ao fim do mês em curso. A fórmula anual compromete um número de anfitriões por um ano, pago antecipadamente, em troca de um desconto de 25 %.

### Os preços são com ou sem IVA?

Sem. É acrescentado o IVA francês de 20 %; uma empresa de outro país da União Europeia com um número de IVA válido fica sujeita a autoliquidação.

### Há descontos?

Sim: −50 % na Pro para associações sem fins lucrativos, ensino e investigação, com comprovativo. As autarquias pagam o preço Pro e podem pagar por mandato administrativo público francês.

### Como se paga?

Por cartão, na página segura da Stripe. A S33D nunca vê os seus dados bancários. A fórmula Entreprise aceita notas de encomenda e mandatos administrativos públicos franceses.

## Dados e segurança

### Onde ficam alojados os meus dados?

Na infraestrutura própria da S33D, em França. As explicações de IA são escritas nos servidores da S33D: nada vai para um fornecedor de IA. Em alojamento próprio, nada sai do seu servidor.

### Durante quanto tempo são conservados os meus dados?

Depende da fórmula: na Découverte, registos e rastreios 3 dias, métricas 30 dias; na Pro, registos e rastreios 15 dias (30 ou 90 dias como opção), métricas até 15 meses em resolução de uma hora. Consulte a [política de privacidade](/pt/privacy/).

### O agente é seguro?

Não abre nenhuma porta: envia os seus dados em HTTPS e consulta ele próprio o servidor. As suas atualizações são assinadas e verificadas. Os conectores usam contas só de leitura. As reparações estão desativadas por omissão e, quando ativas, só deixam passar ações nomeadas que você autorize. Consulte [Segurança](/pt/docs/security/).

### Podemos evitar enviar dados sensíveis?

Sim. A regra de ocultação `secrets` remove por omissão os tokens, as palavras-passe e as chaves dos registos, antes de serem escritos. As outras regras (cartões, IBAN, correios eletrónicos, números de telefone, endereços IP, números de segurança social) ativam-se com um clique. Os filtros de exclusão descartam linhas inteiras, e pode dizer-se ao agente que nunca envie certas linhas.

### Temos de dar acesso de administrador às nossas clouds?

Não. Cada conector pede a menor permissão de leitura: função Reader no Azure, `compute.viewer` na Google, algumas ações `Describe` na AWS, pedidos `GET` na OVHcloud.

## IA e reparação

### Como funciona a explicação de avarias?

Num alerta, num anfitrião, numa linha de registo ou num rastreio, o HYPHA reúne registos, métricas, verificações, eventos e processos, e depois o modelo da S33D descreve o que se passa, a causa provável com as suas provas, a correção e como evitar que se repita. Conte com 5 a 30 segundos.

### A IA age sozinha nos meus servidores?

Não. Propõe uma ação nomeada (por exemplo, reiniciar um serviço). Uma pessoa aprova-a com um clique, e o agente só a executa se a configuração do anfitrião o permitir.

## Instalação

### Como instalo o agente?

Um comando no Linux ou no Windows, indicado em **Definições › Instalar o agente**. Existem também pacotes `.deb` e `.rpm` e uma imagem Docker. Consulte [Começar](/pt/docs/getting-started/).

### O agente abranda os meus servidores?

Visa menos de um por cento de um núcleo e menos de 60 MB de memória, executa-se com prioridade baixa e o systemd limita-o em caso de descontrolo.

### Podemos alojar o HYPHA nós próprios?

Sim, com Docker Compose: é a fórmula Libre, gratuita e sem limites. Consulte [Alojamento próprio](/pt/docs/self-hosting/).

## Conta

### Como paro?

Volte à Découverte em **Definições › Fórmula e faturação**: a subscrição termina no fim do período. Para eliminar a sua conta e os seus dados, escreva para [contact@s33d.fr](mailto:contact@s33d.fr).

### A quem me dirijo?

À S33D, em [contact@s33d.fr](mailto:contact@s33d.fr).
