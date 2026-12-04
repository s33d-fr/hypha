---
id: accounts
path: /sk/docs/accounts-and-roles/
title: Účty, roly, kľúče a protokol auditu
nav: Účty a roly
section: Správa
order: 50
updated: 2026-11-19
description: Správa členov priestoru HYPHA, ich rolí, kľúčov na príjem údajov a kľúčov aplikácií a protokolu auditu.
lead: Štyri roly, dva druhy kľúčov a záznam o každej zmene.
---
## Priestory a prihlásenie

- Na hypha.s33d.fr sa prihlasujete účtom S33D (jednotné prihlásenie). Jeden účet môže patriť do viacerých priestorov; volič v hornej časti obrazovky medzi nimi prepína.
- Pri vlastnom hostovaní sú účty miestne (prihlasovacie meno a heslo) a možno pridať prihlásenie cez OpenID Connect.
- Relácia trvá 7 dní.

## Roly

| Rola | Môže |
|---|---|
| Čitateľ (`viewer`) | vidieť všetko, požiadať o vysvetlenie |
| Člen (`member`) | aj: monitory, prístrojové panely, výpadky, incidenty, zobrazenia, syntetické testy, SLO, zostavy, navrhnúť akciu |
| Správca (`admin`) | aj: kanály, kľúče, členov, maskovanie záznamov, flotilu, schvaľovanie akcií, stavové stránky, verejné zdieľanie prístrojového panela |
| Vlastník (`owner`) | všetko; ďalšieho vlastníka môže vymenovať len vlastník |

## Pozvanie

**Nastavenia › Členovia**: e-mailová adresa a rola. Pozvanie sa aktivuje, keď sa osoba prihlási s touto adresou. Správca môže kedykoľvek zmeniť rolu alebo člena odobrať.

## Kľúče

**Nastavenia › Kľúče API**:

| Kľúč | Na čo slúži | Hlavička |
|---|---|---|
| Príjem údajov | odosielanie údajov: agenti, OpenTelemetry | `X-Hypha-Api-Key` (alebo `Authorization: Bearer` pre OTLP) |
| Aplikácia | volanie API rozhrania zo skriptu | `X-Hypha-App-Key` |

- Kľúč začína `hph_` a nasleduje 40 znakov. Zobrazí sa len raz, pri vytvorení: HYPHA uchováva iba jeho odtlačok.
- Kľúč aplikácie koná s rolou osoby, ktorá ho vytvorila.
- Kľúč na príjem údajov neotvára API rozhrania.
- Kľúč sa zruší jedným kliknutím; agenti, ktorí ho používajú, sú okamžite odmietnutí. Pri výmene vytvorte nový, nainštalujte ho (`HYPHA_FORCE_CONF=1` pri preinštalovaní) a až potom starý zrušte.

## Protokol auditu

**Nastavenia › Audit** (správca): zapisuje sa každý zápis vykonaný cez rozhranie alebo API: vytvorenie, zmena, odstránenie, potvrdenie, výpadok, schválenie alebo zamietnutie akcie, odoslanie testu, rotácia kľúča, prihlásenie, odhlásenie. Pri každom: dátum, autor, objekt, zhrnutie, stav pred a po, adresa IP. Filtre podľa obdobia, autora, typu objektu, akcie a textu.

Záznamy sa uchovávajú 13 mesiacov.

## Spotreba

**Nastavenia › Spotreba** ukazuje deň po dni riadky záznamov a ich objem, body metrík, spany, udalosti RUM a prijaté kontroly, ďalej počet hostiteľov, zariadení a radov a služby s najväčším objemom. Pozrite tiež [Plány a fakturácia](/sk/docs/plans-and-billing/).

## Profil

**Nastavenia › Profil**: váš účet, váš priestor, jeho hostovanie a vaše predvoľby jazyka (na výber 22) a motívu (tmavý alebo svetlý), uložené v prehliadači.
