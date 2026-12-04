---
id: accounts
path: /sl/docs/accounts-and-roles/
title: Računi, vloge, ključi in dnevnik revizije
nav: Računi in vloge
section: Upravljanje
order: 50
updated: 2026-11-19
description: Upravljajte člane prostora HYPHA, njihove vloge, ključe za zajem in ključe aplikacije ter dnevnik revizije.
lead: Štiri vloge, dve vrsti ključev in zapis vsake spremembe.
---
## Prostori in prijava

- Na hypha.s33d.fr se prijavite z računom S33D (enotna prijava). En račun lahko pripada več prostorom; izbirnik na vrhu zaslona preklaplja med njimi.
- Pri lastnem gostovanju so računi lokalni (uporabniško ime in geslo), dodati pa je mogoče prijavo OpenID Connect.
- Seja traja 7 dni.

## Vloge

| Vloga | Lahko |
|---|---|
| Bralec (`viewer`) | vidi vse, zahteva razlago |
| Član (`member`) | tudi: monitorji, nadzorne plošče, časi nedelovanja, incidenti, pogledi, sintetični testi, SLO, poročila, predlaganje dejanja |
| Skrbnik (`admin`) | tudi: kanali, ključi, člani, maskiranje dnevnikov, flota, odobritev dejanj, strani stanja, javna skupna raba nadzorne plošče |
| Lastnik (`owner`) | vse; samo lastnik lahko imenuje drugega lastnika |

## Vabilo

**Nastavitve › Člani**: e-poštni naslov in vloga. Vabilo postane aktivno, ko se oseba prijavi s tem naslovom. Skrbnik lahko kadar koli spremeni vlogo ali odstrani člana.

## Ključi

**Nastavitve › Ključi API**:

| Ključ | Služi za | Glava |
|---|---|---|
| Zajem | pošiljanje podatkov: agenti, OpenTelemetry | `X-Hypha-Api-Key` (ali `Authorization: Bearer` za OTLP) |
| Aplikacija | klic API-ja vmesnika iz skripta | `X-Hypha-App-Key` |

- Ključ se začne s `hph_`, sledi 40 znakov. Prikazan je samo enkrat, ob ustvaritvi: HYPHA hrani le njegov prstni odtis.
- Ključ aplikacije deluje z vlogo osebe, ki ga je ustvarila.
- Ključ za zajem ne odpre API-ja vmesnika.
- Ključ se prekliče z enim klikom; agenti, ki ga uporabljajo, so takoj zavrnjeni. Za zamenjavo ustvarite novega, ga namestite (`HYPHA_FORCE_CONF=1` pri ponovni namestitvi), nato prekličite starega.

## Dnevnik revizije

**Nastavitve › Revizija** (skrbnik): vanj gre vsak zapis, narejen prek vmesnika ali API-ja: ustvaritev, sprememba, izbris, potrditev, čas nedelovanja, odobritev ali zavrnitev dejanja, preizkusno pošiljanje, zasuk ključa, prijava, odjava. Za vsakega: datum, avtor, predmet, povzetek, stanje pred in po, naslov IP. Filtri po obdobju, avtorju, vrsti predmeta, dejanju in besedilu.

Zapisi se hranijo 13 mesecev.

## Poraba

**Nastavitve › Poraba** prikazuje dan za dnem prejete vrstice dnevnika in njihov obseg, točke metrik, spane, dogodke RUM in preverjanja, pa tudi število gostiteljev, naprav in serij ter najbolj zgovorne storitve. Glejte tudi [Paketi in obračun](/sl/docs/plans-and-billing/).

## Profil

**Nastavitve › Profil**: vaš račun, vaš prostor, njegovo gostovanje ter vaši nastavitvi jezika (22 na izbiro) in teme (temna ali svetla), shranjeni v brskalniku.
