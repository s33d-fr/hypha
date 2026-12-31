---
id: mobile
path: /pt/docs/mobile-app/
title: "O HYPHA no seu telemóvel: aplicação instalável e notificações push"
nav: Aplicação móvel
section: Alertar e agir
order: 47
updated: 2026-12-30
description: Instalar o HYPHA como aplicação no Android, no iPhone (iOS 16.4 ou posterior) ou num computador, ativar as notificações push, receber um alerta, ler a causa e reconhecer o problema a partir da notificação.
lead: Uma aplicação de prevenção, a partir das lojas ou do navegador. O HYPHA instala-se a partir do navegador, toca no seu telemóvel, abre o problema com a explicação da sua causa e reconhece-se com um toque.
---
## A partir da App Store ou do Google Play

A aplicação HYPHA está na [App Store](https://apps.apple.com/app/id6844237104) (iPhone) e no [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Mostra os problemas, a sua causa e os anfitriões, reconhece um alerta e recebe notificações cifradas só para o seu telefone. A partir da versão 1.1, o separador **Explorar** abre as outras páginas do seu HYPHA: métricas, registos, monitores, incidentes, painéis e definições.

No primeiro arranque, mantenha hypha.s33d.fr ou toque em **Outro servidor** para introduzir o endereço do seu próprio servidor e inicie sessão. O resto desta página descreve a instalação a partir do navegador.

## Instalar o HYPHA

A interface do HYPHA instala-se como aplicação: um ícone no ecrã principal, a sua própria janela, a abrir diretamente em **Problemas**, atalhos para Problemas e Incidentes (pressão longa no ícone, no Android e nos computadores).

### Android

1. Abra https://hypha.s33d.fr no Chrome (ou Edge, Samsung Internet) e inicie sessão.
2. Menu **⋮** › **Instalar aplicação** (consoante a versão: **Adicionar ao ecrã principal**). O botão **Instalar o HYPHA** em **Definições › Perfil** faz o mesmo quando o navegador o propõe.
3. Abra o HYPHA a partir do seu ícone.

### iPhone e iPad (iOS 16.4 ou posterior)

No iPhone e no iPad, as notificações só funcionam na aplicação adicionada ao ecrã principal, não num separador do Safari.

1. Abra https://hypha.s33d.fr no **Safari**.
2. Botão **Partilhar** › **Adicionar ao ecrã principal** › **Adicionar**.
3. Abra o HYPHA a partir do novo ícone, inicie sessão e ative depois as notificações (abaixo).

### Computador

No Chrome ou no Edge, o ícone de instalação aparece no fim da barra de endereços (ou menu › **Instalar o HYPHA**). O Firefox e o Safari no computador também recebem notificações push num separador, sem instalar.

## Ativar as notificações num dispositivo

Em **Definições › Perfil**, bloco **Notificações push neste dispositivo**:

1. **Ativar as notificações neste dispositivo**: o navegador pede autorização; aceite.
2. **Enviar um teste**: uma «HYPHA · notificação de teste» chega em poucos segundos.

**Os meus dispositivos** lista os dispositivos subscritos na sua conta (último envio bem-sucedido, último erro); **Remover** cancela a subscrição de um. No máximo dez dispositivos por pessoa. Um dispositivo pertence a uma pessoa, não a um espaço de trabalho: recebe os canais de todos os espaços de trabalho que nomeiem essa pessoa. **Terminar sessão** no HYPHA cancela a subscrição do dispositivo, para que um dispositivo partilhado deixe de receber os seus alertas.

Se as notificações foram recusadas uma vez, o navegador não volta a perguntar: autorize-as nas definições do sítio (cadeado na barra de endereços, ou Definições › Notificações do telemóvel) e volte depois ao seu perfil.

## O canal «Notificações push»

Um administrador cria o canal em **Definições › Canais de notificação** › **Novo canal**, tipo **Notificações push**:

- **Todos os membros do espaço de trabalho**, ou **Membros selecionados**;
- cada destinatário recebe nos dispositivos que ativou; um membro removido do espaço de trabalho já não recebe nada;
- associe o canal a monitores (ou escalonamentos) como qualquer outro canal; **Enviar um teste** indica-lhe a quantos dispositivos o teste foi enviado.

## A notificação

- **Título**: estado, prioridade e monitor, por exemplo «Alerta · P1 · Disco quase cheio»; um lembrete, um escalonamento ou um monitor oscilante di-lo primeiro.
- **Texto**: o anfitrião e a mensagem do monitor (400 carateres no máximo).
- **Tocar na notificação** abre o HYPHA em **Problemas**, no espaço de trabalho do problema, com a **explicação da causa** pela IA da S33D (quando está ativa para o espaço de trabalho).
- **Reconhecer** (Android e computadores) reconhece o problema sem abrir a aplicação, com a sessão do seu navegador: nenhum token é colocado na notificação. Precisa pelo menos da função de **membro** no espaço de trabalho. Se a sua sessão expirou, a notificação di-lo: abra o HYPHA, inicie sessão de novo e reconheça depois. O iPhone e o iPad não mostram botões nestas notificações: toque nela e reconheça depois em **Problemas**.
- O regresso a OK substitui a notificação do alerta; um lembrete volta a tocar no dispositivo.

## Privacidade e limites

- A mensagem é cifrada para o dispositivo (RFC 8291) antes de sair: o serviço push do navegador (Google para Chrome e Android, Apple, Mozilla, Microsoft) transporta-a sem a poder ler.
- O serviço push conserva uma mensagem durante 24 horas enquanto o dispositivo estiver offline. Se um alerta e a sua recuperação ocorrerem nesse intervalo, só o último estado é entregue.
- No Android, uma prevenção fiável exige que a poupança de bateria não retenha o navegador (Definições › Aplicações › Chrome › Bateria › Sem restrições).
- Sem rede, a aplicação mostra uma página «O HYPHA está offline»; não conserva nenhum dado no dispositivo, apenas os ficheiros da interface, renovados a cada atualização do HYPHA.

## Alojamento próprio

As notificações push precisam de uma chave VAPID específica do seu servidor:

```bash
docker compose exec api python -m hypha vapid-key
```

Acrescente a linha apresentada (`HYPHA_VAPID_PRIVATE_KEY=…`) ao ficheiro `.env` e depois `docker compose up -d`. Alterar esta chave obriga todos os utilizadores a ativar de novo as notificações nos seus dispositivos. `HYPHA_VAPID_SUBJECT` (opcional) indica o contacto do operador aos serviços push (`mailto:` ou `https:`); por omissão, o endereço público do HYPHA.

A interface tem de ser servida em HTTPS com um certificado em que os dispositivos confiem (um certificado autoassinado impede o service worker), e o servidor tem de alcançar os serviços push dos navegadores em HTTPS (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
