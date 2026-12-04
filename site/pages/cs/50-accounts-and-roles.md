---
id: accounts
path: /cs/docs/accounts-and-roles/
title: Účty, role, klíče a protokol auditu
nav: Účty a role
section: Správa
order: 50
updated: 2026-11-19
description: Správa členů prostoru HYPHA, jejich rolí, klíčů pro příjem dat a klíčů aplikací a protokolu auditu.
lead: Čtyři role, dva druhy klíčů a záznam o každé změně.
---
## Prostory a přihlášení

- Na hypha.s33d.fr se přihlašujete účtem S33D (jednotné přihlášení). Jeden účet může patřit do několika prostorů; volič v horní části obrazovky mezi nimi přepíná.
- Při vlastním hostování jsou účty místní (přihlašovací jméno a heslo) a lze přidat přihlášení přes OpenID Connect.
- Relace trvá 7 dní.

## Role

| Role | Může |
|---|---|
| Čtenář (`viewer`) | vidět vše, požádat o vysvětlení |
| Člen (`member`) | také: monitory, řídicí panely, výpadky, incidenty, zobrazení, syntetické testy, SLO, sestavy, navrhnout akci |
| Správce (`admin`) | také: kanály, klíče, členy, maskování záznamů, flotilu, schvalování akcí, stavové stránky, veřejné sdílení řídicího panelu |
| Vlastník (`owner`) | vše; dalšího vlastníka může jmenovat jen vlastník |

## Pozvání

**Nastavení › Členové**: e-mailová adresa a role. Pozvání se aktivuje, když se osoba přihlásí s touto adresou. Správce může kdykoli změnit roli nebo člena odebrat.

## Klíče

**Nastavení › Klíče API**:

| Klíč | K čemu slouží | Hlavička |
|---|---|---|
| Příjem dat | odesílání dat: agenti, OpenTelemetry | `X-Hypha-Api-Key` (nebo `Authorization: Bearer` pro OTLP) |
| Aplikace | volání API rozhraní ze skriptu | `X-Hypha-App-Key` |

- Klíč začíná `hph_` a následuje 40 znaků. Zobrazí se jen jednou, při vytvoření: HYPHA uchovává pouze jeho otisk.
- Klíč aplikace jedná s rolí osoby, která ho vytvořila.
- Klíč pro příjem dat neotevírá API rozhraní.
- Klíč se zruší jedním kliknutím; agenti, kteří ho používají, jsou ihned odmítnuti. Při výměně vytvořte nový, nainstalujte ho (`HYPHA_FORCE_CONF=1` při přeinstalaci) a teprve potom starý zrušte.

## Protokol auditu

**Nastavení › Audit** (správce): zapisuje se každý zápis provedený přes rozhraní nebo API: vytvoření, změna, smazání, potvrzení, výpadek, schválení nebo zamítnutí akce, odeslání testu, rotace klíče, přihlášení, odhlášení. U každého: datum, autor, objekt, shrnutí, stav před a po, adresa IP. Filtry podle období, autora, typu objektu, akce a textu.

Záznamy se uchovávají 13 měsíců.

## Spotřeba

**Nastavení › Spotřeba** ukazuje den po dni řádky záznamů a jejich objem, body metrik, spany, události RUM a přijaté kontroly, dále počet hostitelů, zařízení a řad a služby s největším objemem. Viz také [Tarify a fakturace](/cs/docs/plans-and-billing/).

## Profil

**Nastavení › Profil**: váš účet, váš prostor, jeho hostování a vaše předvolby jazyka (na výběr 22) a motivu (tmavý nebo světlý), uložené v prohlížeči.
