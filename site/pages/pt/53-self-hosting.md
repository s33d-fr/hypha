---
id: self-hosting
path: /pt/docs/self-hosting/
title: Alojamento próprio
nav: Alojamento próprio
section: Administrar
order: 53
updated: 2026-11-21
description: Instalar o HYPHA no seu próprio servidor com Docker Compose (fórmula Libre): pré-requisitos, instalação, contas, IA local, atualização, cópia de segurança. Os seus dados ficam consigo.
lead: O mesmo software que hypha.s33d.fr, na sua máquina, gratuito e sem limites. As suas métricas, registos e rastreios ficam na sua base de dados PostgreSQL.
---
## Pré-requisitos

- Um servidor Linux de 64 bits (amd64 ou arm64) com Docker e Docker Compose.
- Memória e disco consoante o número de anfitriões monitorizados e a retenção dos registos.
- Um nome DNS e o seu certificado TLS (`fullchain.pem`, `privkey.pem`) ou, para um ensaio, um certificado autoassinado (consulte [Ensaio numa rede local](#trial-on-a-local-network)). Só a porta HTTPS é publicada.

## Instalar

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Preencha o `.env`. Os quatro valores obrigatórios:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Instale o certificado e arranque:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

No primeiro arranque, o HYPHA cria a base de dados, a organização (`HYPHA_ORG_NAME`), a conta de administração (`HYPHA_ADMIN_LOGIN`, `admin` por omissão) e seis monitores de base. Abra `HYPHA_PUBLIC_URL` e inicie sessão.

Instale depois os agentes a partir de **Definições › Instalar o agente**: o comando transfere o agente a partir do seu servidor e liga-o a ele (`HYPHA_URL`).

## Ensaio numa rede local

Sem nome DNS nem autoridade de certificação, basta um certificado autoassinado para o endereço do servidor (aqui `192.0.2.20`, substitua pelo seu):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` passa então a `https://192.0.2.20`. O seu navegador assinala este certificado na primeira visita. A página **Definições › Instalar o agente** reconhece-o: os seus comandos fixam a chave pública do seu servidor (`HYPHA_TLS_PIN`), que o instalador e depois o agente verificam a cada ligação. No Windows, o comando transfere com o `curl.exe`, incluído desde o Windows Server 2019 e o Windows 10 1803.

Para renovar este certificado sem tocar nos agentes, conserve a mesma chave: `-key certs/privkey.pem` em vez de `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, e depois `docker compose restart nginx`.

## O que o kit contém

| Serviço | Função |
|---|---|
| `db` | PostgreSQL 18; dados no volume `hypha-db` |
| `migrate` | atualiza o esquema e pára depois |
| `api` | API do HYPHA e receção dos agentes |
| `worker` | monitores, testes sintéticos, notificações, partições da base de dados |
| `nginx` | interface, binários de agente assinados, a única porta publicada (HTTPS) |

Imagens públicas: `registre-vm.s33d.fr/hypha/server` e `registre-vm.s33d.fr/hypha/web`, para amd64 e arm64.

## Definições úteis

| Variável | Função |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | envio de alertas por correio eletrónico |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | início de sessão OpenID Connect, além das contas locais; só entram as contas convidadas |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | notificações push para telemóveis e computadores: chave gerada por `docker compose exec api python -m hypha vapid-key` (consulte [Aplicação móvel](/pt/docs/mobile-app/)); vazia, o canal está desativado |
| `HYPHA_PUSH_RELAY` | notificações das aplicações HYPHA para iPhone e Android: `https://hypha.s33d.fr` fá-las passar pelo relay da S33D, que recebe um bilhete do dispositivo e uma notificação cifrada de ponta a ponta que não consegue ler; vazio (predefinição), estas notificações ficam desligadas, e o início de sessão e a consulta nas aplicações funcionam na mesma |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | o seu servidor de modelos de tipo Ollama, acessível a partir do contentor `api`, e o nome do modelo nele, para as explicações de avarias e as análises post-mortem; vazio, a funcionalidade está desativada |
| `HYPHA_LLM_TIMEOUT_S` | espera máxima por uma resposta do modelo, em segundos (90 por omissão); sem GPU, um modelo pequeno demora vários minutos a ler o contexto de uma avaria: 600 (900 no máximo atrás do nginx do kit) |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | permitir testes sintéticos e webhooks para endereços internos |
| `HYPHA_LOG_LEVEL` | nível de registo do servidor |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | rastreios do próprio servidor, através do relé OTLP de um agente |

## Contas

Em alojamento próprio, as contas são locais. Acrescente-as em **Definições › Membros**, ou na linha de comandos:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Atualizar

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

O serviço `migrate` executa as migrações antes de a API reiniciar. O kit serve os binários de agente assinados e a sua assinatura: os seus agentes atualizam-se a partir do seu servidor (consulte [Frota e atualizações](/pt/docs/fleet/)).

## Cópia de segurança

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licenças

O servidor e a interface são distribuídos sob a licença **AGPL v3**, o agente sob a licença **Apache 2.0**. A fórmula Libre não tem limite nem faturação. O suporte com prazos de resposta garantidos faz parte da fórmula Entreprise do serviço alojado.
