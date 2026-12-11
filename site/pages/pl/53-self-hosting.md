---
id: self-hosting
path: /pl/docs/self-hosting/
title: Własny hosting
nav: Własny hosting
section: Administracja
order: 53
updated: 2026-11-21
description: Zainstaluj HYPHA na własnym serwerze z Docker Compose (formuła Libre): wymagania, instalacja, konta, lokalne AI, aktualizacja, kopia zapasowa. Twoje dane zostają u Ciebie.
lead: To samo oprogramowanie co hypha.s33d.fr, na Twojej maszynie, bezpłatnie i bez limitów. Twoje metryki, logi i ślady zostają w Twojej bazie PostgreSQL.
---
## Wymagania

- 64-bitowy serwer Linux (amd64 lub arm64) z Docker i Docker Compose.
- Pamięć i dysk zależnie od liczby monitorowanych hostów i retencji logów.
- Nazwa DNS i jej certyfikat TLS (`fullchain.pem`, `privkey.pem`) albo, na próbę, certyfikat samopodpisany (zobacz [Próba w sieci lokalnej](#proba-w-sieci-lokalnej)). Publikowany jest tylko port HTTPS.

## Instalacja

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Uzupełnij `.env`. Cztery wymagane wartości:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Zainstaluj certyfikat, a następnie uruchom:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Przy pierwszym uruchomieniu HYPHA tworzy bazę danych, organizację (`HYPHA_ORG_NAME`), konto administracyjne (`HYPHA_ADMIN_LOGIN`, domyślnie `admin`) i sześć monitorów podstawowych. Otwórz `HYPHA_PUBLIC_URL` i zaloguj się.

Następnie zainstaluj agentów z **Ustawienia › Instalacja agenta**: polecenie pobiera agenta z Twojego serwera i łączy go z nim (`HYPHA_URL`).

## Próba w sieci lokalnej

Bez nazwy DNS ani urzędu certyfikacji wystarczy certyfikat samopodpisany dla adresu serwera (tu `192.0.2.20`, zastąp go swoim):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` ma wtedy wartość `https://192.0.2.20`. Twoja przeglądarka oznaczy ten certyfikat przy pierwszej wizycie. Strona **Ustawienia › Instalacja agenta** go rozpoznaje: jej polecenia przypinają klucz publiczny Twojego serwera (`HYPHA_TLS_PIN`), który instalator, a potem agent sprawdzają przy każdym połączeniu. W Windows polecenie pobiera przez `curl.exe`, dołączony od Windows Server 2019 i Windows 10 1803.

Aby odnowić ten certyfikat bez ruszania agentów, zachowaj ten sam klucz: `-key certs/privkey.pem` zamiast `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, a następnie `docker compose restart nginx`.

## Co zawiera zestaw

| Usługa | Rola |
|---|---|
| `db` | PostgreSQL 18; dane w woluminie `hypha-db` |
| `migrate` | aktualizuje schemat, a potem się zatrzymuje |
| `api` | API HYPHA i przyjmowanie danych od agentów |
| `worker` | monitory, testy syntetyczne, powiadomienia, partycje bazy danych |
| `nginx` | interfejs, podpisane pliki binarne agentów, jedyny opublikowany port (HTTPS) |

Obrazy publiczne: `registre-vm.s33d.fr/hypha/server` i `registre-vm.s33d.fr/hypha/web`, dla amd64 i arm64.

## Przydatne ustawienia

| Zmienna | Przeznaczenie |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | wysyłanie alertów e-mailem |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | logowanie OpenID Connect, oprócz kont lokalnych; wchodzą tylko zaproszone konta |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | powiadomienia push na telefony i komputery: klucz generowany przez `docker compose exec api python -m hypha vapid-key` (zobacz [Aplikacja mobilna](/pl/docs/mobile-app/)); puste, kanał jest wyłączony |
| `HYPHA_PUSH_RELAY` | powiadomienia aplikacji HYPHA na iPhone'a i Androida: `https://hypha.s33d.fr` kieruje je przez przekaźnik S33D, który otrzymuje bilet urządzenia i powiadomienie zaszyfrowane end-to-end, którego nie może odczytać; puste (domyślnie) wyłącza te powiadomienia, a logowanie i przeglądanie w aplikacjach nadal działają |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | Twój serwer modeli w stylu Ollama, osiągalny z kontenera `api`, i nazwa modelu na nim, dla wyjaśnień awarii i postmortemów; puste, funkcja jest wyłączona |
| `HYPHA_LLM_TIMEOUT_S` | maksymalne oczekiwanie na odpowiedź modelu, w sekundach (domyślnie 90); bez GPU mały model czyta kontekst awarii przez kilka minut: 600 (najwyżej 900 za nginx z zestawu) |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | zezwala na testy syntetyczne i webhooki w stronę adresów wewnętrznych |
| `HYPHA_LOG_LEVEL` | poziom logów serwera |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | ślady samego serwera, przez przekaźnik OTLP agenta |

## Konta

Przy własnym hostingu konta są lokalne. Dodaj je z **Ustawienia › Członkowie** lub z wiersza poleceń:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Aktualizacja

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Usługa `migrate` uruchamia migracje przed restartem API. Zestaw serwuje podpisane pliki binarne agentów i ich podpis: Twoi agenci aktualizują się z Twojego serwera (zobacz [Flota i aktualizacje](/pl/docs/fleet/)).

## Kopia zapasowa

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licencje

Serwer i interfejs są dystrybuowane na licencji **AGPL v3**, agent na licencji **Apache 2.0**. Formuła Libre nie ma limitów ani rozliczeń. Wsparcie z gwarantowanymi czasami reakcji wchodzi w skład formuły Entreprise usługi hostowanej.
