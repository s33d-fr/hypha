---
id: self-hosting
path: /sk/docs/self-hosting/
title: Vlastné hostovanie
nav: Vlastné hostovanie
section: Správa
order: 53
updated: 2026-11-21
description: "Nainštalujte HYPHA na vlastný server pomocou Docker Compose (plán Libre): požiadavky, inštalácia, účty, miestna AI, aktualizácia, záloha. Vaše údaje zostávajú u vás."
lead: Rovnaký softvér ako hypha.s33d.fr, na vašom stroji, zadarmo a bez obmedzení. Vaše metriky, záznamy a trasy zostávajú vo vašej databáze PostgreSQL.
---
## Požiadavky

- 64-bitový linuxový server (amd64 alebo arm64) s Dockerom a Docker Compose.
- Pamäť a disk podľa počtu sledovaných hostiteľov a uchovávania záznamov.
- Názov DNS a jeho certifikát TLS (`fullchain.pem`, `privkey.pem`), alebo na vyskúšanie certifikát podpísaný sám sebou (pozrite [Skúška v miestnej sieti](#trial-on-a-local-network)). Zverejňuje sa len port HTTPS.

## Inštalácia

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Vyplňte `.env`. Štyri povinné hodnoty:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Nainštalujte certifikát a potom spustite:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Pri prvom spustení HYPHA vytvorí databázu, organizáciu (`HYPHA_ORG_NAME`), účet správcu (`HYPHA_ADMIN_LOGIN`, predvolene `admin`) a šesť základných monitorov. Otvorte `HYPHA_PUBLIC_URL` a prihláste sa. Táto adresa je aj očakávaným pôvodom zápisov z rozhrania (ochrana proti sfalšovaniu požiadaviek): HYPHA otvárajte cez ňu.

Potom nainštalujte agentov z **Nastavenia › Nainštalovať agenta**: príkaz stiahne agenta z vášho servera a prepojí ho s ním (`HYPHA_URL`).

## Skúška v miestnej sieti

Bez názvu DNS alebo certifikačnej autority stačí certifikát podpísaný sám sebou pre adresu servera (tu `192.0.2.20`, nahraďte ju svojou):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` je potom `https://192.0.2.20`. Váš prehliadač tento certifikát pri prvej návšteve označí. Stránka **Nastavenia › Nainštalovať agenta** ho pozná: jej príkazy pripnú verejný kľúč vášho servera (`HYPHA_TLS_PIN`), ktorý inštalátor a potom agent kontrolujú pri každom spojení. Vo Windowse príkaz sťahuje pomocou `curl.exe`, ktorý je súčasťou od Windows Server 2019 a Windows 10 1803.

Ak chcete tento certifikát obnoviť bez zásahu do agentov, ponechajte rovnaký kľúč: `-key certs/privkey.pem` namiesto `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, potom `docker compose restart nginx`.

## Čo súprava obsahuje

| Služba | Úloha |
|---|---|
| `db` | PostgreSQL 18; údaje v zväzku `hypha-db` |
| `migrate` | aktualizuje schému a potom sa zastaví |
| `api` | API HYPHA a príjem údajov od agentov |
| `worker` | monitory, syntetické testy, oznámenia, oddiely databázy |
| `nginx` | rozhranie, podpísané binárne súbory agenta, jediný zverejnený port (HTTPS) |

Verejné obrazy: `registre-vm.s33d.fr/hypha/server` a `registre-vm.s33d.fr/hypha/web`, pre amd64 a arm64.

## Užitočné nastavenia

| Premenná | Účel |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | odosielanie výstrah e-mailom |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | prihlásenie cez OpenID Connect popri miestnych účtoch; dovnútra sa dostanú len pozvané účty |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | push oznámenia do telefónov a počítačov: kľúč vygenerovaný príkazom `docker compose exec api python -m hypha vapid-key` (pozrite [Mobilná aplikácia](/sk/docs/mobile-app/)); prázdne, kanál je vypnutý |
| `HYPHA_PUSH_RELAY` | upozornenia aplikácií HYPHA pre iPhone a Android: `https://hypha.s33d.fr` ich posiela cez relé S33D, ktoré dostáva tiket zariadenia a end-to-end šifrované upozornenie, ktoré nemôže prečítať; prázdne (predvolené) tieto upozornenia vypína, prihlásenie a prezeranie v aplikáciách fungujú aj tak |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | váš server s modelom typu Ollama, dosiahnuteľný z kontajnera `api`, a názov modelu na ňom, pre vysvetlenia výpadkov a postmortemy; prázdne, funkcia je vypnutá |
| `HYPHA_LLM_TIMEOUT_S` | najdlhšie čakanie na odpoveď modelu v sekundách (predvolene 90); bez GPU malý model číta kontext výpadku niekoľko minút: 600 (najviac 900 za nginxom súpravy) |
| `HYPHA_INGEST_RATE_PER_MIN` | požiadaviek za minútu na kľúč na príjem údajov a na proces API; 0 (predvolené pri vlastnom hostovaní): bez obmedzenia. Nad limit odpoveď 429 a agent odošle znova neskôr |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | povoliť syntetické testy a webhooky na interné adresy |
| `HYPHA_LOG_LEVEL` | úroveň záznamov servera |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | trasy samotného servera cez prenos OTLP agenta |

## Účty

Pri vlastnom hostovaní sú účty miestne. Pridávajte ich z **Nastavenia › Členovia** alebo z príkazového riadka:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Aktualizácia

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Služba `migrate` spúšťa migrácie skôr, než sa API reštartuje. Súprava poskytuje podpísané binárne súbory agenta a ich podpis: vaši agenti sa aktualizujú z vášho servera (pozrite [Flotila a aktualizácie](/sk/docs/fleet/)).

## Záloha

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licencie

Server a rozhranie sa šíria pod licenciou **AGPL v3**, agent pod licenciou **Apache 2.0**. Plán Libre nemá žiadny limit ani fakturáciu. Podpora s garantovanými časmi odozvy je súčasťou plánu Entreprise hostovanej služby.
