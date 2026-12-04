---
id: synthetics
path: /cs/docs/synthetics/
title: Syntetické testy
nav: Syntetické testy
section: Sledování
order: 33
updated: 2026-11-19
description: "Syntetické testy HYPHA: HTTP, TCP, TLS, DNS, ICMP, vícekrokové scénáře, SMTP, IMAP, okružní cesta pošty a DNS pošty, ze S33D nebo z vašich agentů."
lead: HYPHA v pravidelných intervalech zkouší vaše weby, API a poštu, ze S33D nebo zevnitř vaší sítě.
---
## Typy testů

| Typ | Co kontroluje |
|---|---|
| `http` | očekávaný stav, očekávaný text, dobu trvání, přesměrování, vypršení certifikátu |
| `multistep` | scénář z několika požadavků s asercemi a proměnnými extrahovanými z jednoho kroku do dalšího |
| `tcp` | port je otevřený |
| `ssl` | předkládaný certifikát (řetězec, název, vypršení), včetně za STARTTLS (SMTP, IMAP, POP3) |
| `dns` | odpověď na záznam (typ, dotazovaný server, očekávaná hodnota) |
| `icmp` | odpověď na ping |
| `smtp`, `imap` | banner, schopnosti, STARTTLS nebo TLS podle portu, certifikát |
| `mail_roundtrip` | ověřené odeslání a poté stažení zprávy přes IMAP; nebo přes externí echo, jehož zpráva SPF a DKIM se čte |
| `mail_dns` | MX, SPF (jediný, koncový kvalifikátor, nejvýše 10 vyhledání), DMARC, DKIM pro zadané selektory, seznamy blokování |

Interval: 30 sekund až 24 hodin; alespoň 5 minut pro `mail_roundtrip` a `mail_dns`.

## Aserce

Testy `http`, `ssl` a každý krok `multistep` přijímají aserce:

| Aserce | Příklad |
|---|---|
| `status` | rovná se 200 |
| `header` | `content-type` obsahuje `json` |
| `body_contains` | tělo obsahuje `Order confirmed` |
| `json_path` | `$.stock` větší než 0 |
| `latency_ms` | méně než 800 |

Operátory: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Vícekrokové scénáře

Každý krok může extrahovat hodnotu (`json_path`, hlavičku nebo regulární výraz) a později ji znovu použít jako `{{name}}` v adrese, hlavičkách nebo těle. Příklad: získat token a poté s ním volat API. Výsledek podrobně uvádí dobu trvání, stav a aserce každého kroku.

## Místa měření

- **S33D**: test běží ze serverů S33D, pouze na veřejné adresy.
- **Vaši agenti** (soukromé místo měření): test běží ze sítě hostitele, včetně interních adres. Zapněte `synthetics.enabled: true` na agentu; ten přijímá své testy řídicím kanálem a vrací výsledky. `max_concurrent` omezuje souběžné testy (ve výchozím stavu 4). Adresy metadat cloudu (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) jsou odmítnuty, včetně přesměrování, aby test nemohl číst přihlašovací údaje hostitele; `synthetics.allow_link_local: true` v konfiguraci agenta je povolí.

Test může běžet z více míst měření; stránka testu zobrazuje výsledky podle místa a monitor může vyvolat výstrahu až od daného počtu selhávajících míst. Testy `mail_roundtrip` a `mail_dns` běží pouze ze S33D.

## Pošta

Pro poštu monitorovanou od začátku do konce:

1. `smtp` na každém MX (port 25) a na odesílání (587);
2. `imap` na 993;
3. `ssl` se STARTTLS pro vypršení certifikátu;
4. `mail_roundtrip`: vyhrazená schránka si pošle zprávu a stáhne ji; každý běh maže pouze svou vlastní zprávu;
5. `mail_dns` na každé z vašich domén: SPF, DMARC, DKIM a seznamy blokování.

Heslo testovací schránky vrací API zamaskované a nikdy se nezobrazuje.

## Výstrahy

Šablona **Syntetický test selhává** vyvolá výstrahu po N po sobě jdoucích selháních (ve výchozím stavu 2). Certifikáty shromážděné testy se objevují také na stránce **Certifikáty**.

## Co tarify počítají

Testy spouštěné ze S33D se počítají podle tarifu; testy spouštěné z vašich agentů nejsou nikdy omezeny. Viz [ceník](/cs/pricing/).
