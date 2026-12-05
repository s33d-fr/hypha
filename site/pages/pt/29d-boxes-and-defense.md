---
id: boxes-defense
path: /pt/docs/boxes-and-defense/
title: "Routers do operador e defesa do anfitrião: Freebox, Livebox, portas abertas, falhas de autenticação, sondagens web"
nav: Routers e defesa
section: Integrações
order: 29
updated: 2026-12-04
description: O HYPHA lê a Freebox ou a Livebox só em leitura (linha, débito, dispositivos, tudo o que o router abre para a Internet) e vigia o anfitrião - portas à escuta, rajadas de falhas de autenticação, sondagens web, alertas do Suricata.
lead: Saber o que o seu router abre para a Internet e em que portas escutam os seus servidores, ser avisado quando isso muda, ver as rajadas de inícios de sessão falhados e as sondagens web. Só deteção, nada é bloqueado.
---
## Num relance

| Parte | O que o agente lê | O que é enviado para o HYPHA |
|---|---|---|
| Router | A interface local do router, em HTTPS | Linha, débito, temperaturas, número de dispositivos, lista do que o router abre |
| Portas à escuta | Os sockets do anfitrião | Portas à escuta num endereço de rede, com o respetivo processo |
| Autenticação | Registos já recolhidos | Número de falhas, endereços acima do limiar, conta de um início de sessão bem-sucedido logo após uma rajada |
| Sondagens web | Registos de acesso, lidos no local | Número de sondagens, endereços acima do limiar, três pedidos de exemplo |

A defesa está ativa por predefinição em cada agente a partir da 0.17.0. Um router declara-se na configuração.

## Routers do operador

O HYPHA lê a **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution, e a Pro se a sua interface local estiver aberta) e a **Livebox** (verificado numa Livebox 7). Os routers da Bouygues Telecom e da SFR ainda não são suportados. O agente corre numa máquina da rede do router: não é instalado no router.

A leitura passa por HTTPS. O certificado do router não é assinado por nenhuma autoridade pública: no primeiro contacto, o agente retém a chave da autoridade que o assina (ou do próprio certificado) e o seu nome, e depois recusa qualquer outro certificado. Um evento «Certificado do router retido» indica-o.

O que sai da sua rede: o estado da linha, o débito, as temperaturas, o **número** de dispositivos ligados e ativos, e a lista do que o router abre para a Internet, com a porta, o endereço local de destino e a descrição da regra de cada abertura. Nunca o endereço público do router, nem a lista de dispositivos ligados: os seus nomes, endereços e endereços MAC ficam consigo. Para reconhecer um dispositivo já visto, o agente guarda no anfitrião um hash com sal de cada endereço MAC (ficheiro `appareils-<box>.json` no diretório de estado, esquecido após 180 dias sem rever o dispositivo): o hash de um endereço MAC não é anónimo e nunca sai do anfitrião. Só é enviado o número de dispositivos nunca vistos (`box.devices.new`).

**Freebox.** Peça um token de leitura e valide-o no router (seta direita do ecrã frontal, ou ecrã da Freebox):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

No Freebox OS (Definições › Gestão de acessos › Aplicações), mantenha desativado o direito «Modificação das definições da Freebox»: a leitura basta.

**Livebox.** A conta `admin` da interface, com a palavra-passe num ficheiro com permissões 600. Depois de uma palavra-passe recusada, o agente espera 15 minutos antes de tentar de novo: a Livebox bloqueia a interface após várias falhas.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

O que o agente conta como aberto para a Internet: cada reencaminhamento de porta ativo, cada abertura UPnP, o próprio UPnP (qualquer dispositivo da rede pode então abrir uma porta), o anfitrião exposto (DMZ), o acesso remoto à interface do router, os serviços do router acessíveis a partir da Internet (Freebox: acesso remoto, FTP, VPN, BitTorrent), as aberturas IPv6 da Livebox e uma firewall IPv6 desativada.

| Métrica ou verificação | Significado |
|---|---|
| `box.can_connect` | Router lido (crítico: router inacessível, palavra-passe ou token recusados, certificado alterado) |
| `box.wan`, `box.wan.up` | Linha de Internet em serviço |
| `box.wan.rate_in`, `box.wan.rate_out` | Débito em bytes por segundo (Freebox) |
| `box.temperature`, `box.fan.speed` | Sensores do router (Freebox) |
| `box.devices.total`, `box.devices.active` | Número de dispositivos, lido a cada 5 minutos |
| `box.devices.new` | Dispositivos que o agente nunca tinha visto, contados durante uma hora após a primeira aparição; a primeira leitura regista a lista sem contar nada, e um dispositivo que o router esquece e volta a aprender não conta (agente 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | O que o router abre, e o que está fora da referência aceite |

## Defesa do anfitrião

Só deteção: o agente não bloqueia nada nem altera nenhuma firewall.

**Portas à escuta.** As portas TCP à escuta e as portas UDP abertas num endereço de rede do anfitrião, com o respetivo processo. O loopback (127.0.0.1, ::1) não conta. Uma porta UDP do intervalo efémero é um cliente (resolução DNS, NTP): ignorada. Uma porta TCP do intervalo efémero muda a cada arranque (RPC, NFS, serviços Windows): é seguida pelo nome do seu processo. «À escuta na rede» não quer dizer «acessível a partir da Internet»: a firewall do anfitrião ou o router podem fechá-la. As portas cliente de DHCP (68) e DHCPv6 (546) também são ignoradas. O intervalo efémero é o do sistema: `ip_local_port_range` no Linux, as definições TCP e UDP no Windows, que podem fazê-lo começar muito abaixo de 49152; num anfitrião assim, uma porta nova de um processo que já estava à escuta não conta, só conta um processo novo à escuta. No Windows, as duas portas UDP reservadas (512 a 1023) que o cliente NFS abre como System mudam a cada arranque: são seguidas como porta variável de System. Uma referência definida pelos agentes 0.17.0 a 0.17.2 passa para estas regras na primeira leitura do agente 0.17.3, sem anunciar nada.

**Falhas de autenticação.** Lidas nos registos que o agente já recolhe: SSH, SMTP autenticado do Postfix, IMAP e POP do Dovecot e, no Windows, os inícios de sessão do canal Security (4625 falhados, 4624 bem-sucedidos). O agente lê estes dois eventos por predefinição, no anfitrião: nenhuma destas linhas é enviada. Para as encontrar também no HYPHA, liste o canal (exemplo abaixo). As falhas que o Exchange regista sem endereço de origem (SMTP, IMAP e POP autenticados) contam para o limiar global. Aviso quando um endereço ultrapassa o limiar na janela, ou quando todos juntos ultrapassam o limiar global (ataque distribuído). Crítico quando um início de sessão tem êxito a partir de um endereço que acabara de falhar. No macOS, o agente não conta as falhas de autenticação: não lê o registo unificado.

**Sondagens web.** O agente lê no local os registos de acesso do nginx e do Apache (formatos common, combined e vhost_combined): nenhuma linha é enviada. Um pedido conta como sondagem se visar um ficheiro sensível (`.env`, `.git`, cópias de configuração) ou um ficheiro do sistema (`etc/passwd`), segundo as listas públicas do OWASP Core Rule Set, ou se subir na árvore de pastas (`../`, codificado ou não). No arranque, a leitura começa no fim de cada registo. `max_read_mb` limita o que uma passagem lê.

**Suricata.** Se o Suricata correr no anfitrião, cada alerta de gravidade alta torna-se um evento HYPHA, agrupado por assinatura, pelo anfitrião que abriu o fluxo e por destino, no máximo uma vez por hora. O anfitrião retido é o que abriu o fluxo, não o emissor do pacote assinalado: um servidor que responde aos seus pedidos nunca é apontado como origem.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## Referência de exposição

Na primeira leitura, o agente define uma referência: tudo o que está aberto é aceite, e um evento dá a lista completa, para que nada já aberto passe despercebido. Depois, qualquer elemento aberto fora da referência põe a verificação (`box.exposure` ou `defense.listeners`) em aviso. O alerta desaparece assim que o elemento fecha, ou quando o aceita no anfitrião do agente:

```bash
sudo hypha-agent exposition                     # o que está aberto; «+» = fora da referência
sudo hypha-agent exposition accepter listeners  # aceita as portas do anfitrião
sudo hypha-agent exposition accepter box-freebox
```

## Monitores e painéis prontos

Modelos de monitores: «Router inacessível ou leitura recusada», «Linha de Internet do router cortada», «O router abre algo novo para a Internet», «Router demasiado quente», «Novo dispositivo no router», «Nova porta à escuta na rede», «Rajada de falhas de autenticação», «Rajada de sondagens web». Painéis prontos: «Router do operador» e «Defesa do anfitrião». Veja também [Segurança](/pt/docs/security/).

## Limites

Lido em routers reais: Freebox Delta (Freebox OS 4.13) e Livebox 7. Ainda não testado num router real: uma abertura UPnP (o UPnP está desativado nos nossos routers), a Freebox Pop, Ultra e Pro, e o comando `freebox-autoriser`, que exige carregar no router (testado contra um router simulado). A defesa assinala; não garante que nenhum ataque passe.
