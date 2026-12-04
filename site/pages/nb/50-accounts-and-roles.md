---
id: accounts
path: /nb/docs/accounts-and-roles/
title: Kontoer, roller, nøkler og revisjonslogg
nav: Kontoer og roller
section: Administrer
order: 50
updated: 2026-11-19
description: Administrer medlemmene i et HYPHA-arbeidsområde, rollene deres, innsamlings- og applikasjonsnøkler og revisjonsloggen.
lead: Fire roller, to typer nøkler og en oversikt over hver endring.
---
## Arbeidsområder og pålogging

- På hypha.s33d.fr logger du inn med en S33D-konto (enkel pålogging). Én konto kan tilhøre flere arbeidsområder; velgeren øverst på skjermen bytter mellom dem.
- Ved egendrift er kontoene lokale (brukernavn og passord), og en pålogging med OpenID Connect kan legges til.
- En økt varer i 7 dager.

## Roller

| Rolle | Kan |
|---|---|
| Leser (`viewer`) | se alt, be om en forklaring |
| Medlem (`member`) | også: overvåkere, dashbord, nedetider, incidenter, visninger, syntetiske tester, SLO-er, rapporter, foreslå en handling |
| Administrator (`admin`) | også: kanaler, nøkler, medlemmer, maskering av logger, serverpark, godkjenning av handlinger, statussider, offentlig deling av dashbord |
| Eier (`owner`) | alt; bare en eier kan utnevne en annen eier |

## Inviter

**Innstillinger › Medlemmer**: en e-postadresse og en rolle. Invitasjonen blir aktiv når personen logger inn med den adressen. En administrator kan når som helst endre en rolle eller fjerne et medlem.

## Nøkler

**Innstillinger › API-nøkler**:

| Nøkkel | Brukes til | Header |
|---|---|---|
| Innsamling | sende data: agenter, OpenTelemetry | `X-Hypha-Api-Key` (eller `Authorization: Bearer` for OTLP) |
| Applikasjon | kalle grensesnittets API fra et skript | `X-Hypha-App-Key` |

- En nøkkel begynner med `hph_`, etterfulgt av 40 tegn. Den vises bare én gang, ved opprettelsen: HYPHA beholder bare avtrykket.
- En applikasjonsnøkkel handler med rollen til personen som opprettet den.
- En innsamlingsnøkkel åpner ikke grensesnittets API.
- En nøkkel tilbakekalles med ett klikk; agenter som bruker den blir avvist umiddelbart. For å erstatte den oppretter du den nye, installerer den (`HYPHA_FORCE_CONF=1` ved ominstallering) og tilbakekaller deretter den gamle.

## Revisjonslogg

**Innstillinger › Revisjon** (administrator): hver skriving gjort gjennom grensesnittet eller API-et føres inn: opprettelse, endring, sletting, kvittering, nedetid, godkjenning eller avvisning av en handling, testsending, nøkkelrotasjon, pålogging, utlogging. For hver oppføring: dato, forfatter, objekt, sammendrag, tilstand før og etter, IP-adresse. Filtre etter periode, forfatter, objekttype, handling og tekst.

Oppføringene beholdes i 13 måneder.

## Forbruk

**Innstillinger › Forbruk** viser, dag for dag, mottatte logglinjer og volumet deres, metrikkpunkter, spans, RUM-hendelser og kontroller, samt antall verter, enheter og serier, og de mest pratsomme tjenestene. Se også [Abonnement og fakturering](/nb/docs/plans-and-billing/).

## Profil

**Innstillinger › Profil**: kontoen din, arbeidsområdet ditt, driften av det, og språk (22 å velge mellom) og tema (mørkt eller lyst) du foretrekker, lagret i nettleseren.
