---
id: accounts
path: /hr/docs/accounts-and-roles/
title: Računi, uloge, ključevi i revizijski dnevnik
nav: Računi i uloge
section: Administracija
order: 50
updated: 2026-11-19
description: Upravljajte članovima prostora HYPHA, njihovim ulogama, ključevima za unos i aplikacijskim ključevima te revizijskim dnevnikom.
lead: Četiri uloge, dvije vrste ključeva i zapis svake promjene.
---
## Prostori i prijava

- Na hypha.s33d.fr prijavljujete se računom S33D (jedinstvena prijava). Jedan račun može pripadati većem broju prostora; birač na vrhu zaslona prebacuje među njima.
- Kod vlastitog hostinga računi su lokalni (prijava i lozinka), a može se dodati prijava OpenID Connect.
- Sesija traje 7 dana.

## Uloge

| Uloga | Može |
|---|---|
| Čitatelj (`viewer`) | vidjeti sve, zatražiti objašnjenje |
| Član (`member`) | također: monitori, nadzorne ploče, vremena nedostupnosti, incidenti, prikazi, sintetički testovi, SLO-ovi, izvješća, predlaganje radnje |
| Administrator (`admin`) | također: kanali, ključevi, članovi, maskiranje dnevnika, flota, odobravanje radnji, stranice statusa, javno dijeljenje nadzorne ploče |
| Vlasnik (`owner`) | sve; samo vlasnik može imenovati drugog vlasnika |

## Pozivnica

**Postavke › Članovi**: adresa e-pošte i uloga. Pozivnica postaje aktivna kad se osoba prijavi tom adresom. Administrator može u svakom trenutku promijeniti ulogu ili ukloniti člana.

## Ključevi

**Postavke › API ključevi**:

| Ključ | Služi za | Zaglavlje |
|---|---|---|
| Unos | slanje podataka: agenti, OpenTelemetry | `X-Hypha-Api-Key` (ili `Authorization: Bearer` za OTLP) |
| Aplikacija | pozivanje API-ja sučelja iz skripte | `X-Hypha-App-Key` |

- Ključ počinje s `hph_`, a slijedi 40 znakova. Prikazuje se samo jednom, pri stvaranju: HYPHA čuva samo njegov otisak.
- Aplikacijski ključ djeluje s ulogom osobe koja ga je stvorila.
- Ključ za unos ne otvara API sučelja.
- Ključ se opoziva jednim klikom; agenti koji ga koriste odmah se odbijaju. Za zamjenu stvorite novi, instalirajte ga (`HYPHA_FORCE_CONF=1` pri ponovnoj instalaciji), a zatim opozovite stari.

## Revizijski dnevnik

**Postavke › Revizija** (administrator): u njega ulazi svaki zapis napravljen preko sučelja ili API-ja: stvaranje, promjena, brisanje, potvrda, vrijeme nedostupnosti, odobravanje ili odbijanje radnje, testno slanje, rotacija ključa, prijava, odjava. Za svaki: datum, autor, objekt, sažetak, stanje prije i poslije, IP adresa. Filtri po razdoblju, autoru, vrsti objekta, radnji i tekstu.

Zapisi se čuvaju 13 mjeseci.

## Potrošnja

**Postavke › Potrošnja** prikazuje, dan po dan, primljene retke dnevnika i njihov volumen, točke metrika, spanove, RUM događaje i provjere, kao i broj hostova, uređaja i serija te najgovorljivije servise. Vidi i [Paketi i naplata](/hr/docs/plans-and-billing/).

## Profil

**Postavke › Profil**: vaš račun, vaš prostor, njegov hosting te vaše postavke jezika (22 na izbor) i teme (tamna ili svijetla), pohranjene u pregledniku.
