---
id: self-hosting
path: /de/docs/self-hosting/
title: Selbst hosten
nav: Selbst hosten
section: Verwalten
order: 53
updated: 2026-11-21
description: "HYPHA mit Docker Compose auf Ihrem eigenen Server installieren (Tarif Libre): Voraussetzungen, Installation, Konten, lokale KI, Update, Backup. Ihre Daten bleiben bei Ihnen."
lead: Dieselbe Software wie hypha.s33d.fr, auf Ihrer Maschine, kostenlos und ohne Limits. Ihre Metriken, Logs und Traces bleiben in Ihrer PostgreSQL-Datenbank.
---
## Voraussetzungen

- Ein 64-Bit-Linux-Server (amd64 oder arm64) mit Docker und Docker Compose.
- Speicher und Datenträger je nach Anzahl der überwachten Hosts und der Log-Aufbewahrung.
- Ein DNS-Name und sein TLS-Zertifikat (`fullchain.pem`, `privkey.pem`) oder, für einen Test, ein selbstsigniertes Zertifikat (siehe [Test im lokalen Netzwerk](#test-im-lokalen-netzwerk)). Nur der HTTPS-Port wird veröffentlicht.

## Installieren

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Füllen Sie `.env` aus. Die vier erforderlichen Werte:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Installieren Sie das Zertifikat und starten Sie dann:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Beim ersten Start legt HYPHA die Datenbank, die Organisation (`HYPHA_ORG_NAME`), das Administratorkonto (`HYPHA_ADMIN_LOGIN`, standardmäßig `admin`) und sechs Basis-Monitore an. Öffnen Sie `HYPHA_PUBLIC_URL` und melden Sie sich an.

Installieren Sie danach die Agents über **Einstellungen › Agent installieren**: Der Befehl lädt den Agent von Ihrem Server herunter und verknüpft ihn mit diesem (`HYPHA_URL`).

## Test im lokalen Netzwerk

Ohne DNS-Namen oder Zertifizierungsstelle genügt ein selbstsigniertes Zertifikat für die Adresse des Servers (hier `192.0.2.20`, ersetzen Sie sie durch Ihre):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` lautet dann `https://192.0.2.20`. Ihr Browser beanstandet dieses Zertifikat beim ersten Besuch. Die Seite **Einstellungen › Agent installieren** erkennt es: Ihre Befehle pinnen den öffentlichen Schlüssel Ihres Servers (`HYPHA_TLS_PIN`), den der Installer und danach der Agent bei jeder Verbindung prüfen. Unter Windows lädt der Befehl mit `curl.exe` herunter, das seit Windows Server 2019 und Windows 10 1803 enthalten ist.

Um dieses Zertifikat zu erneuern, ohne die Agents anzufassen, behalten Sie denselben Schlüssel: `-key certs/privkey.pem` statt `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, danach `docker compose restart nginx`.

## Was das Kit enthält

| Service | Rolle |
|---|---|
| `db` | PostgreSQL 18; Daten im Volume `hypha-db` |
| `migrate` | aktualisiert das Schema und stoppt dann |
| `api` | HYPHA-API und Agent-Eingang |
| `worker` | Monitore, Synthetic-Tests, Benachrichtigungen, Datenbank-Partitionen |
| `nginx` | Oberfläche, signierte Agent-Binärdateien, der einzige veröffentlichte Port (HTTPS) |

Öffentliche Images: `registre-vm.s33d.fr/hypha/server` und `registre-vm.s33d.fr/hypha/web`, für amd64 und arm64.

## Nützliche Einstellungen

| Variable | Zweck |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | Versand von Alarmen per E-Mail |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | Anmeldung über OpenID Connect zusätzlich zu lokalen Konten; nur eingeladene Konten kommen hinein |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | Push-Benachrichtigungen auf Smartphones und Computer: Schlüssel, der mit `docker compose exec api python -m hypha vapid-key` erzeugt wird (siehe [Mobile App](/de/docs/mobile-app/)); leer, ist der Kanal aus |
| `HYPHA_PUSH_RELAY` | Benachrichtigungen der HYPHA-Apps für iPhone und Android: `https://hypha.s33d.fr` leitet sie über das Relay von S33D, das ein Geräteticket und eine Ende-zu-Ende-verschlüsselte Benachrichtigung erhält, die es nicht lesen kann; leer (Standard) sind diese Benachrichtigungen aus, Anmeldung und Ansicht in den Apps funktionieren trotzdem |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | Ihr Modellserver im Stil von Ollama, vom Container `api` aus erreichbar, und der Modellname darauf, für Störungserklärungen und Postmortems; leer, ist die Funktion aus |
| `HYPHA_LLM_TIMEOUT_S` | maximale Wartezeit auf eine Modellantwort, in Sekunden (standardmäßig 90); ohne GPU braucht ein kleines Modell mehrere Minuten, um den Kontext einer Störung zu lesen: 600 (höchstens 900 hinter dem nginx des Kits) |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | Synthetic-Tests und Webhooks zu internen Adressen erlauben |
| `HYPHA_LOG_LEVEL` | Log-Level des Servers |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | Traces des Servers selbst, über das OTLP-Relay eines Agents |

## Konten

Beim Selbst-Hosting sind Konten lokal. Fügen Sie sie unter **Einstellungen › Mitglieder** oder über die Befehlszeile hinzu:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Aktualisieren

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Der Service `migrate` führt Migrationen aus, bevor die API neu startet. Das Kit stellt die signierten Agent-Binärdateien und ihre Signatur bereit: Ihre Agents aktualisieren sich von Ihrem Server (siehe [Flotte und Updates](/de/docs/fleet/)).

## Sichern

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Lizenzen

Der Server und die Oberfläche werden unter der Lizenz **AGPL v3** vertrieben, der Agent unter der Lizenz **Apache 2.0**. Der Tarif Libre hat kein Limit und keine Abrechnung. Support mit garantierten Reaktionszeiten gehört zum Tarif Entreprise des gehosteten Dienstes.
