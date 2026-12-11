---
id: self-hosting
path: /hu/docs/self-hosting/
title: Saját üzemeltetés
nav: Saját üzemeltetés
section: Adminisztráció
order: 53
updated: 2026-11-21
description: "Telepítsd a HYPHA-t a saját szervereden Docker Compose-szal (Libre csomag): követelmények, telepítés, fiókok, helyi MI, frissítés, mentés. Az adataid nálad maradnak."
lead: Ugyanaz a szoftver, mint a hypha.s33d.fr, a te gépeden, ingyen és korlátok nélkül. A metrikáid, naplóid és nyomkövetéseid a te PostgreSQL-adatbázisodban maradnak.
---
## Követelmények

- Egy 64 bites Linux szerver (amd64 vagy arm64), Dockerrel és Docker Compose-szal.
- Memória és lemez a megfigyelt gazdagépek számának és a naplómegőrzésnek megfelelően.
- Egy DNS-név és a TLS-tanúsítványa (`fullchain.pem`, `privkey.pem`), vagy kipróbáláshoz egy önaláírt tanúsítvány (lásd: [Kipróbálás helyi hálózaton](#trial-on-a-local-network)). Csak a HTTPS-port van közzétéve.

## Telepítés

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Töltsd ki a `.env` fájlt. A négy kötelező érték:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Telepítsd a tanúsítványt, majd indítsd el:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Az első indításkor a HYPHA létrehozza az adatbázist, a szervezetet (`HYPHA_ORG_NAME`), a rendszergazdai fiókot (`HYPHA_ADMIN_LOGIN`, alapértelmezés szerint `admin`) és hat alapmonitort. Nyisd meg a `HYPHA_PUBLIC_URL` címet, és jelentkezz be. Ez a cím a felületi írások várt eredete is (védelem a kéréshamisítás ellen): ezen keresztül nyisd meg a HYPHA-t.

Ezután telepítsd az ügynököket a **Beállítások › Ügynök telepítése** oldalról: a parancs letölti az ügynököt a szerveredről, és hozzá köti (`HYPHA_URL`).

## Kipróbálás helyi hálózaton

DNS-név vagy hitelesítésszolgáltató nélkül elég egy önaláírt tanúsítvány a szerver címére (itt `192.0.2.20`, cseréld a sajátodra):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

A `HYPHA_PUBLIC_URL` ekkor `https://192.0.2.20`. A böngésződ az első látogatáskor figyelmeztet erre a tanúsítványra. A **Beállítások › Ügynök telepítése** oldal felismeri: a parancsai rögzítik a szervered nyilvános kulcsát (`HYPHA_TLS_PIN`), amelyet a telepítő, majd az ügynök minden kapcsolódáskor ellenőriz. Windowson a parancs a `curl.exe` segítségével tölt le, amely a Windows Server 2019 és a Windows 10 1803 óta része a rendszernek.

A tanúsítvány megújításához az ügynökök érintése nélkül tartsd meg ugyanazt a kulcsot: `-key certs/privkey.pem` a `-newkey rsa:2048 -nodes -keyout certs/privkey.pem` helyett, majd `docker compose restart nginx`.

## Mit tartalmaz a telepítőkészlet

| Szolgáltatás | Szerep |
|---|---|
| `db` | PostgreSQL 18; az adatok a `hypha-db` kötetben |
| `migrate` | frissíti a sémát, majd leáll |
| `api` | a HYPHA API-ja és az ügynökök betöltése |
| `worker` | monitorok, szintetikus tesztek, értesítések, adatbázis-partíciók |
| `nginx` | felület, aláírt ügynökbinárisok, az egyetlen közzétett port (HTTPS) |

Nyilvános képek: `registre-vm.s33d.fr/hypha/server` és `registre-vm.s33d.fr/hypha/web`, amd64-re és arm64-re.

## Hasznos beállítások

| Változó | Cél |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | riasztások küldése e-mailben |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | OpenID Connect bejelentkezés a helyi fiókok mellett; csak a meghívott fiókok léphetnek be |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | push-értesítések telefonokra és számítógépekre: a kulcsot a `docker compose exec api python -m hypha vapid-key` generálja (lásd: [Mobilalkalmazás](/hu/docs/mobile-app/)); üresen a csatorna ki van kapcsolva |
| `HYPHA_PUSH_RELAY` | a HYPHA iPhone- és Android-alkalmazásainak értesítései: `https://hypha.s33d.fr` az S33D továbbítóján küldi őket, amely egy eszközjegyet és egy végponttól végpontig titkosított, általa olvashatatlan értesítést kap; üresen (alapértelmezés) ezek az értesítések ki vannak kapcsolva, a bejelentkezés és a böngészés az alkalmazásokban nélkülük is működik |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | a saját, Ollama-típusú modellszervered, amely az `api` konténerből elérhető, és azon a modell neve, a leállások magyarázatához és az utólagos elemzésekhez; üresen a funkció ki van kapcsolva |
| `HYPHA_LLM_TIMEOUT_S` | a modell válaszára való várakozás maximuma másodpercben (alapértelmezés szerint 90); GPU nélkül egy kis modell több percig olvassa a leállás környezetét: 600 (legfeljebb 900 a telepítőkészlet nginx-e mögött) |
| `HYPHA_INGEST_RATE_PER_MIN` | kérés percenként és betöltési kulcsonként, API-folyamatonként; 0 (saját üzemeltetésű alapérték): nincs korlát. Fölötte 429-es válasz, és az ügynök később újra küld |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | szintetikus tesztek és webhookok engedélyezése belső címekre |
| `HYPHA_LOG_LEVEL` | a szerver naplószintje |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | maga a szerver nyomkövetései, egy ügynök OTLP-továbbításán keresztül |

## Fiókok

Saját üzemeltetésnél a fiókok helyiek. Add hozzá őket a **Beállítások › Tagok** oldalon, vagy parancssorból:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Frissítés

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

A `migrate` szolgáltatás lefuttatja a migrációkat, mielőtt az API újraindul. A telepítőkészlet kiszolgálja az aláírt ügynökbinárisokat és az aláírásukat: az ügynökeid a te szerveredről frissülnek (lásd: [Géppark és frissítések](/hu/docs/fleet/)).

## Mentés

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licencek

A szerver és a felület az **AGPL v3** licenc alatt jelenik meg, az ügynök az **Apache 2.0** licenc alatt. A Libre csomagnak nincs korlátja és nincs számlázása. A garantált válaszidejű támogatás az üzemeltetett szolgáltatás Entreprise csomagjának része.
