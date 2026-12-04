---
id: logs
path: /cs/docs/logs/
title: Záznamy
nav: Záznamy
section: Sledování
order: 31
updated: 2026-11-19
description: "Shromažďujte, prohledávejte a řiďte záznamy v HYPHA: syntaxe vyhledávání, fasety, vzory, živé sledování, vylučovací filtry, parsování při příchodu, maskování, metriky ze záznamů."
lead: Každý záznam flotily na jednom místě, prohledávaný jedním řádkem, při příchodu parsovaný a maskovaný, s kontrolou nad jejich objemem.
---
## Odkud záznamy pocházejí

- **Linux**: žurnál systemd a soubory deklarované v `logs.files`.
- **Windows**: protokoly událostí (ve výchozím stavu System a Application; další kanály a filtry: viz [Windows](/cs/docs/windows/)).
- **Aplikace**: OpenTelemetry (`/v1/logs`), přímo nebo přes relay agenta.
- Řádek JSON agent dekóduje: `message` nebo `msg`, `level` nebo `severity`, zbytek jako atributy.

Viz [konfigurace záznamů](/cs/docs/configuration/#logs).

{{video:2-journaux}}

## Vyhledávání

| Syntaxe | Účinek |
|---|---|
| `timeout connection` | řádky obsahující obě slova (implicitní logický součin, bez rozlišení velikosti písmen) |
| `"exact phrase"` | fráze tak, jak je |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | rovnost pole; `service:shop*` pro předponu |
| `@http.status_code:502` | hodnota atributu |
| `-service:sshd` | vyloučení |
| `status:error OR status:critical` | jedno či druhé |

Stavy: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Stránka zobrazuje histogram podle stavu a fasety: stav, služba, hostitel, zdroj a, pokud jsou přítomné, kód a metoda HTTP. Kliknutí na hodnotu ji přidá do dotazu.

- **Živě**: nové řádky přicházejí každé 2 sekundy.
- **Kontext**: řádky téhož hostitele a téže služby kolem řádku.
- **Vzory**: podobné zprávy seskupené do šablon (čísla, identifikátory, adresy a cesty nahrazeny), spočítané, s jejich podílem a stavy. Kliknutí filtruje podle vzoru.
- **Zobrazení**: vyhledávání lze uložit a znovu najít v nabídce Zobrazení.
- **Vysvětlit**: z detailu řádku AI od S33D popíše, co se děje (viz [Vysvětlení a oprava](/cs/docs/explain-and-repair/)).

## Parsování při příchodu

HYPHA parsuje běžné formáty do atributů, aniž by přepsala existující atribut:

- přístupové záznamy uvicorn, nginx a Apache (formát combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Řádek info s kódem HTTP 500 nebo vyšším se stane chybou, s kódem 400 nebo vyšším upozorněním. Závažnější již nastavený stav se nikdy nesníží.

## Vylučovací filtry a vzorkování

Přístupové záznamy a sondy zdraví často tvoří většinu objemu. **Nastavení › Záznamy** ukazuje objem podle služby a hostitele a nastavuje filtry použité při příchodu, před zápisem:

- **Vyloučit**: řádky odpovídající dotazu se zahodí.
- **Vzorkovat**: ponechá se podíl řádků (například 10 %), vybraný stabilním způsobem.
- Rozhoduje první odpovídající filtr; pořadí změníte přetažením.
- Před uložením náhled uvede počet dotčených řádků za hodinu, jejich podíl na celku a pět příkladů.
- Chyby a závažnější řádky se vzorkováním nikdy nezahazují, pouze výslovným vyloučením podle stavu.

Na stránce Záznamy tlačítko **Vyloučit tyto řádky** předvyplní filtr aktuálním dotazem. Zahozené řádky se nepočítají do vaší spotřeby.

## Maskování citlivých dat

Používá se při příchodu, před zápisem, na zprávu a textové atributy záznamů a na další data, která mohou nést tajný údaj: příkazové řádky procesů, zpráva spanu, zdroj a atributy, text dotazů databáze (DBM), adresa, název a atributy události RUM, název a text události, výstup vzdálené akce. Kontext odesílaný modelu (vysvětlení, postmortem) také prochází aktivními pravidly, včetně starších dat. Mimo záznamy se pravidlo používá bez svého rozsahu, kterým je dotaz na záznamy. Maskovaná data se změní na `[masqué:<rule>]`.

| Pravidlo | Co maskuje | Stav v novém prostoru |
|---|---|---|
| `secrets` | tokeny Bearer, `password=…`, hesla zadaná jako argumenty (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) nebo v URL (`postgresql://account:…@host`), klíče AWS, GitHub a Slack, klíče HYPHA, tokeny JWT, soukromé klíče PEM | zapnuto |
| `credit_card` | čísla karet (kontrola Luhn) | nabízeno |
| `iban` | čísla IBAN | nabízeno |
| `email` | e-mailové adresy | nabízeno |
| `phone_fr` | francouzská telefonní čísla | nabízeno |
| `ipv4_public` | veřejné adresy IPv4 | nabízeno |
| `fr_nir` | francouzská čísla sociálního pojištění | nabízeno |

Správce pravidla zapíná a zkouší na ukázkovém textu v **Nastavení › Záznamy**.

Vlastní pravidlo je regulární výraz, který běží v enginu RE2 v lineárním čase: žádný řádek, jakkoli dlouhý, nezpomalí příjem. RE2 nemá zpětné reference (`\1`) ani lookahead či lookbehind (`(?=…)`, `(?<=…)`) a jeho `\w`, `\d` a `\b` odpovídají pouze ASCII. Odmítnutý výraz je odmítnut již při uložení, s uvedením důvodu; již uložené pravidlo, které se přestane kompilovat, se ignoruje a oznámí ho událost (zdroj `hypha`). Aserce syntetických testů používají stejný engine, engine agenta.

## Metriky ze záznamů

Dotaz na záznamy může živit metriku: počet řádků nebo rozdělení atributu (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), podle skupiny. Tyto metriky se vykreslují a výstrahy nad nimi se nastavují jako u kterékoli jiné a zůstávají i po skončení uchovávání záznamů.

## Chyby aplikací

Řádek chyby nesoucí výpis zásobníku (Python, Java, Go, Node) nebo atributy `error.kind` a `error.stack` živí stránku **Chyby** spolu s chybami z tras a prohlížečů. Viz [Trasy](/cs/docs/traces/#error-tracking).

## Uchovávání

Uchovávání závisí na tarifu: viz [ceník](/cs/pricing/). Při vlastním hostování si je nastavujete sami.
