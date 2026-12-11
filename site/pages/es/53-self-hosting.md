---
id: self-hosting
path: /es/docs/self-hosting/
title: Autoalojamiento
nav: Autoalojamiento
section: Administrar
order: 53
updated: 2026-11-21
description: Instala HYPHA en tu propio servidor con Docker Compose (plan Libre): requisitos, instalación, cuentas, IA local, actualización, copia de seguridad. Tus datos se quedan contigo.
lead: El mismo software que hypha.s33d.fr, en tu máquina, gratis y sin límites. Tus métricas, registros y trazas se quedan en tu base de datos PostgreSQL.
---
## Requisitos

- Un servidor Linux de 64 bits (amd64 o arm64) con Docker y Docker Compose.
- Memoria y disco según el número de hosts monitorizados y la retención de registros.
- Un nombre DNS y su certificado TLS (`fullchain.pem`, `privkey.pem`) o, para una prueba, un certificado autofirmado (consulta [Prueba en una red local](#prueba-en-una-red-local)). Solo se publica el puerto HTTPS.

## Instalar

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Rellena `.env`. Los cuatro valores obligatorios:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Instala el certificado y arranca:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

En el primer arranque, HYPHA crea la base de datos, la organización (`HYPHA_ORG_NAME`), la cuenta de administración (`HYPHA_ADMIN_LOGIN`, `admin` por defecto) y seis monitores básicos. Abre `HYPHA_PUBLIC_URL` e inicia sesión.

Después, instala los agentes desde **Ajustes › Instalar el agente**: el comando descarga el agente desde tu servidor y lo vincula a él (`HYPHA_URL`).

## Prueba en una red local

Sin nombre DNS ni autoridad de certificación, basta con un certificado autofirmado para la dirección del servidor (aquí `192.0.2.20`, sustitúyela por la tuya):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` pasa a ser `https://192.0.2.20`. Tu navegador marca este certificado en la primera visita. La página **Ajustes › Instalar el agente** lo reconoce: sus comandos fijan la clave pública de tu servidor (`HYPHA_TLS_PIN`), que el instalador y después el agente comprueban en cada conexión. En Windows, el comando descarga con `curl.exe`, incluido desde Windows Server 2019 y Windows 10 1803.

Para renovar este certificado sin tocar los agentes, conserva la misma clave: `-key certs/privkey.pem` en lugar de `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, y después `docker compose restart nginx`.

## Qué contiene el kit

| Servicio | Función |
|---|---|
| `db` | PostgreSQL 18; datos en el volumen `hypha-db` |
| `migrate` | actualiza el esquema y después se detiene |
| `api` | API de HYPHA e ingesta de agentes |
| `worker` | monitores, pruebas sintéticas, notificaciones, particiones de la base de datos |
| `nginx` | interfaz, binarios firmados del agente, el único puerto publicado (HTTPS) |

Imágenes públicas: `registre-vm.s33d.fr/hypha/server` y `registre-vm.s33d.fr/hypha/web`, para amd64 y arm64.

## Ajustes útiles

| Variable | Utilidad |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | envío de alertas por correo |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | inicio de sesión con OpenID Connect, además de las cuentas locales; solo entran las cuentas invitadas |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | notificaciones push a móviles y ordenadores: clave generada con `docker compose exec api python -m hypha vapid-key` (consulta [Aplicación móvil](/es/docs/mobile-app/)); vacía, el canal está desactivado |
| `HYPHA_PUSH_RELAY` | notificaciones de las apps HYPHA para iPhone y Android: `https://hypha.s33d.fr` las hace pasar por el relé de S33D, que recibe un ticket de dispositivo y una notificación cifrada de extremo a extremo que no puede leer; vacío (por defecto), estas notificaciones están desactivadas, y el inicio de sesión y la consulta desde las apps funcionan igualmente |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | tu servidor de modelos de tipo Ollama, accesible desde el contenedor `api`, y el nombre del modelo en él, para las explicaciones de caídas y los postmortems; vacía, la funcionalidad está desactivada |
| `HYPHA_LLM_TIMEOUT_S` | espera máxima de una respuesta del modelo, en segundos (90 por defecto); sin GPU, un modelo pequeño tarda varios minutos en leer el contexto de una caída: 600 (900 como máximo detrás del nginx del kit) |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | permite pruebas sintéticas y webhooks hacia direcciones internas |
| `HYPHA_LOG_LEVEL` | nivel de registro del servidor |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | trazas del propio servidor, a través del relé OTLP de un agente |

## Cuentas

Si autoaloja, las cuentas son locales. Añádelas desde **Ajustes › Miembros** o desde la línea de comandos:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Actualizar

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

El servicio `migrate` ejecuta las migraciones antes de que se reinicie la API. El kit sirve los binarios firmados del agente y su firma: tus agentes se actualizan desde tu servidor (consulta [Flota y actualizaciones](/es/docs/fleet/)).

## Copia de seguridad

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licencias

El servidor y la interfaz se distribuyen bajo la licencia **AGPL v3** y el agente bajo la licencia **Apache 2.0**. El plan Libre no tiene límites ni facturación. El soporte con tiempos de respuesta garantizados forma parte del plan Entreprise del servicio alojado.
