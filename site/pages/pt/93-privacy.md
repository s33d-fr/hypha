---
id: privacy
kind: page
path: /pt/privacy/
title: Política de privacidade do HYPHA
updated: 2026-12-04
description: "Como a S33D trata os dados pessoais no serviço HYPHA: dados de conta e de faturação, dados de monitorização dos clientes, períodos de retenção, subcontratantes, alojamento em França, direitos dos titulares."
lead: O HYPHA é alojado pela S33D na sua própria infraestrutura, em França. Esta página diz que dados tratamos, porquê, durante quanto tempo, com quem e como exercer os seus direitos. Versão de 4 de dezembro de 2026. Esta tradução portuguesa é fornecida para sua conveniência; a versão francesa faz fé.
---
> Tradução fornecida para sua conveniência. Só a versão francesa faz fé.

## 1. Quem trata os seus dados

A **S33D**, SARL francesa com um capital social de 1000 €, Registo Comercial de Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, França. Contacto para qualquer questão sobre os seus dados: [contact@s33d.fr](mailto:contact@s33d.fr).

A S33D atua em duas qualidades:

| Dados | Função da S33D |
|---|---|
| Contas, membros, faturação, suporte, segurança e medição do sítio e da interface | **responsável pelo tratamento** |
| Dados de monitorização enviados pelos clientes (métricas, registos, rastreios, inventário, eventos) | **subcontratante** do cliente, que é o responsável pelo tratamento |

Em alojamento próprio (fórmula Libre), a S33D não recebe nenhum dado: tudo fica no servidor do cliente.

## 2. Dados de que a S33D é responsável pelo tratamento

| Dados | Finalidade | Fundamento jurídico | Retenção |
|---|---|---|---|
| Conta: identificador, endereço de correio eletrónico, nome, data do último início de sessão | criar e proteger o acesso, associar a espaços de trabalho | execução do contrato | enquanto a conta existir; apagamento a pedido, ou no prazo de 25 horas após a eliminação da sua conta S33D |
| Espaços de trabalho: pertença, função, convites | gerir os direitos dentro de um espaço de trabalho | execução do contrato | enquanto o espaço de trabalho existir; a sua participação termina com a sua conta |
| Sessão: cookie `hypha_session`, endereço IP e navegador da sessão | manter a sessão iniciada | execução do contrato | 7 dias |
| Registo de auditoria: autor, ação, objeto, data, endereço IP, navegador | segurança, prova das alterações | interesse legítimo | 13 meses; os seus registos perdem o seu nome, endereço IP e navegador quando elimina a sua conta |
| Faturação: denominação social, correio eletrónico de faturação, país, número de IVA, subscrição, consumo, faturas | faturar as fórmulas pagas | execução do contrato, obrigação legal | 10 anos para os documentos contabilísticos |
| Trocas com o suporte | responder aos pedidos | execução do contrato, interesse legítimo | 3 anos após a última troca |
| Registos técnicos do servidor: endereço IP, data, página pedida, navegador | segurança e bom funcionamento do serviço | interesse legítimo, obrigação legal | 1 ano no máximo |
| Medição da interface: visualizações de páginas, tempos de carregamento, erros JavaScript, sem parâmetros de endereço | corrigir lentidões e erros da interface | interesse legítimo | 30 dias |

A conta S33D serve para iniciar sessão em vários serviços da S33D. Se escolher iniciar sessão com Google, Microsoft, Apple, Facebook ou GitHub, a S33D só recebe desse fornecedor o seu identificador, o seu endereço de correio eletrónico verificado e o seu nome; nunca tem acesso à sua palavra-passe.

A S33D não vende dados nem lhes dá qualquer utilização publicitária.

## 3. Dados de monitorização

Os dados que o cliente envia para o Serviço podem conter dados pessoais: nomes de utilizadores ou endereços IP nos registos, endereços de correio eletrónico, nomes de máquinas, atributos de rastreios, endereços de páginas vistas pelos visitantes de um sítio seguido pelo RUM. Quanto a estes dados:

- o **cliente é o responsável pelo tratamento**: escolhe o que envia, informa as pessoas em causa e responde aos seus pedidos;
- a **S33D é o subcontratante**: só trata estes dados para prestar o Serviço, de acordo com a configuração do cliente, nos termos da secção 13 das [condições de venda](/pt/terms/); a fórmula Entreprise inclui um contrato de subcontratação de dados assinado;
- as explicações e as análises post-mortem são redigidas pelo modelo de IA da S33D, nos seus próprios servidores em França. Os dados enviados ao modelo não vão para nenhum fornecedor de IA e não são utilizados para treinar um modelo;
- o cliente dispõe de ferramentas para limitar o que envia: ocultação à chegada (regra `secrets` ativa por omissão; cartões, IBAN, correios eletrónicos, números de telefone, endereços IP públicos, números de segurança social conforme a escolha), filtros de exclusão, linhas descartadas pelo agente antes de qualquer envio.

### Períodos de retenção

O período de consulta depende da fórmula; os dados são depois apagados quando a purga regular da base de dados é executada, indicada na última coluna.

| Dados | Découverte | Pro e Entreprise | Apagados o mais tardar |
|---|---|---|---|
| Registos e rastreios | 3 dias | 15 dias; 30 ou 90 dias com a opção de retenção alargada | 16 dias após a receção; com a opção, 31 ou 91 dias |
| Métricas em resolução total | 1 dia | 15 dias | 16 dias |
| Métricas de 5 minutos | 30 dias | 92 dias | 93 dias |
| Métricas de uma hora | não apresentadas | 15 meses | 16 meses |
| Consultas de bases de dados (DBM) | 15 dias | 15 dias | 16 dias |
| Eventos RUM dos sítios monitorizados | 30 dias | 30 dias | 31 dias |
| Processos, ligações de rede, contentores | 3 dias | 3 dias | 4 dias |
| Resultados das verificações | 30 dias | 30 dias | 31 dias |
| Resultados dos testes sintéticos | 92 dias | 92 dias | 93 dias |
| Eventos e mudanças de estado dos alertas | 13 meses | 13 meses | 14 meses |
| Inventário de hardware e de software | último relatório de cada anfitrião | último relatório de cada anfitrião | quando o anfitrião ou o espaço de trabalho é eliminado |

As definições do espaço de trabalho (monitores, painéis, canais, incidentes) são conservadas enquanto o espaço de trabalho existir. A pedido do proprietário, o espaço de trabalho e os seus dados são apagados sem esperar por estes prazos, sob reserva dos documentos de faturação.

Quando elimina a sua conta S33D, o HYPHA apaga, no prazo de 25 horas em condições normais, a sua conta e cada espaço de trabalho do qual era o único membro, com os respetivos dados. Um espaço de trabalho partilhado fica para os seus outros membros: se era o seu único proprietário, o administrador mais antigo passa a sê-lo; as chaves de API que criou são eliminadas e o seu endereço é substituído por uma menção neutra nos incidentes e no registo de auditoria. Os canais de notificação ficam como o espaço de trabalho os configurou. Os documentos de faturação são conservados durante 10 anos, sem denominação social, e-mail de faturação nem número de IVA.

## 4. Destinatários e subcontratantes

Os dados só são acessíveis ao pessoal da S33D que deles precise para o Serviço e aos membros do espaço de trabalho consoante a sua função. A S33D recorre aos seguintes subcontratantes:

| Subcontratante | Função | Dados | Localização |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | pagamento e faturação das fórmulas pagas | identidade de faturação, correio eletrónico, país, número de IVA, meio de pagamento (introduzido na Stripe), montantes | Irlanda; possíveis transferências para os Estados Unidos, cobertas pelas cláusulas contratuais-tipo da Comissão Europeia |
| OVH SAS | alojamento dos dois servidores de retransmissão de correio da S33D | correios eletrónicos de notificação e de relatórios (endereço do destinatário, conteúdo do alerta) | França |

Nenhum outro subcontratante recebe dados do Serviço: nenhuma ferramenta de medição de audiência, nenhuma rede publicitária, nenhum fornecedor de IA. As notificações por SMS, anunciadas como futuras, darão lugar a uma atualização desta lista antes da sua abertura.

Os canais de notificação que o cliente configura (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhooks) recebem os alertas por instrução do cliente; são os fornecedores do próprio cliente. Do mesmo modo, os conectores cloud leem as contas que o cliente designa, a partir dos seus próprios agentes.

A S33D pode comunicar dados às autoridades que os solicitem num quadro legal.

## 5. Alojamento e transferências

O Serviço e os seus dados são alojados na infraestrutura própria da S33D, em França. As únicas transferências possíveis para fora da União Europeia são as da Stripe, descritas acima, e as que o cliente desencadeia ao escolher um canal de notificação localizado fora da União.

## 6. Segurança

A S33D cifra as trocas (HTTPS), só conserva a impressão digital das chaves de API, regista cada alteração no registo de auditoria, separa os dados por espaço de trabalho e aplica as medidas descritas na página [Segurança](/pt/docs/security/). Nenhuma medida elimina todo o risco: a S33D informa o cliente de qualquer violação de dados pessoais que lhe diga respeito, sem demora injustificada.

## 7. Cookies e armazenamento do navegador

| Nome | Tipo | Finalidade | Duração |
|---|---|---|---|
| `__Host-hypha_session` | cookie, necessário | início de sessão na interface | 7 dias |
| `__Host-hypha_oidc` | cookie, necessário | proteger o início de sessão com a conta S33D | 10 minutos |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | armazenamento local | língua, tema, menu e atualização escolhidos | até os apagar |
| `hypha_rum_sid` | armazenamento de sessão | medição do desempenho da interface | 30 minutos de inatividade e fecho do separador |

Nenhum cookie publicitário nem de rede social. A página de pagamento da Stripe define os seus próprios cookies, regidos pela política da Stripe.

O script RUM que o cliente coloca nos seus próprios sítios não define nenhum cookie; conserva um identificador de sessão no separador do visitante (`sessionStorage`) e remove por omissão os parâmetros de endereço. O cliente informa os seus visitantes desta medição.

## 8. Os seus direitos

Tem direito de acesso, retificação, apagamento, limitação, portabilidade e oposição, bem como o direito de dar instruções sobre o destino dos seus dados após a sua morte. Escreva para [contact@s33d.fr](mailto:contact@s33d.fr); respondemos no prazo de um mês. Pode ser pedido um comprovativo de identidade em caso de dúvida sobre a sua identidade.

Quanto aos dados de monitorização, dirija-se primeiro ao cliente que utiliza o HYPHA: é ele o responsável pelo tratamento. A S33D transmite ao cliente qualquer pedido que receba.

Pode apresentar uma reclamação à CNIL, a autoridade francesa de proteção de dados (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), ou à autoridade do seu país.

## 9. Alterações

Esta política pode evoluir, nomeadamente com novas funcionalidades. A data da versão figura no topo da página; as alterações importantes são anunciadas por correio eletrónico aos proprietários dos espaços de trabalho.
