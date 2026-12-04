---
id: accounts
path: /sv/docs/accounts-and-roles/
title: Konton, roller, nycklar och granskningslogg
nav: Konton och roller
section: Administrera
order: 50
updated: 2026-11-19
description: Hantera medlemmarna i en HYPHA-miljö, deras roller, inmatnings- och programnycklar samt granskningsloggen.
lead: Fyra roller, två slags nycklar och en logg över varje ändring.
---
## Miljöer och inloggning

- På hypha.s33d.fr loggar du in med ett S33D-konto (enkel inloggning). Ett konto kan tillhöra flera miljöer; väljaren högst upp på skärmen växlar mellan dem.
- Vid egen drift är kontona lokala (användarnamn och lösenord) och en inloggning med OpenID Connect kan läggas till.
- En session varar i 7 dagar.

## Roller

| Roll | Kan |
|---|---|
| Läsare (`viewer`) | se allt, begära en förklaring |
| Medlem (`member`) | även: övervakare, instrumentpaneler, driftstopp, incidenter, vyer, syntetiska tester, SLO:er, rapporter, föreslå en åtgärd |
| Administratör (`admin`) | även: kanaler, nycklar, medlemmar, maskering av loggar, serverpark, godkännande av åtgärder, statussidor, publik delning av instrumentpaneler |
| Ägare (`owner`) | allt; bara en ägare kan utse en annan ägare |

## Bjuda in

**Inställningar › Medlemmar**: en e-postadress och en roll. Inbjudan blir aktiv när personen loggar in med den adressen. En administratör kan ändra en roll eller ta bort en medlem när som helst.

## Nycklar

**Inställningar › API-nycklar**:

| Nyckel | Används för att | Rubrik |
|---|---|---|
| Inmatning | skicka data: agenter, OpenTelemetry | `X-Hypha-Api-Key` (eller `Authorization: Bearer` för OTLP) |
| Program | anropa gränssnittets API från ett skript | `X-Hypha-App-Key` |

- En nyckel börjar med `hph_`, följt av 40 tecken. Den visas bara en gång, när den skapas: HYPHA sparar bara dess fingeravtryck.
- En programnyckel agerar med rollen hos den som skapade den.
- En inmatningsnyckel öppnar inte gränssnittets API.
- En nyckel återkallas med ett klick; agenter som använder den avvisas direkt. För att ersätta den skapar du den nya, installerar den (`HYPHA_FORCE_CONF=1` vid ominstallation) och återkallar sedan den gamla.

## Granskningslogg

**Inställningar › Granskning** (administratör): varje skrivning via gränssnittet eller API:et hamnar där: skapande, ändring, borttagning, kvittering, driftstopp, godkännande eller avslag av en åtgärd, testutskick, nyckelrotation, inloggning, utloggning. För varje post: datum, upphovsperson, objekt, sammanfattning, tillstånd före och efter, IP-adress. Filter efter period, upphovsperson, objekttyp, åtgärd och text.

Posterna sparas i 13 månader.

## Användning

**Inställningar › Användning** visar, dag för dag, mottagna loggrader och deras volym, mätpunkter, span, RUM-händelser och kontroller, samt antalet värdar, enheter och serier och de mest pratglada tjänsterna. Se även [Planer och fakturering](/sv/docs/plans-and-billing/).

## Profil

**Inställningar › Profil**: ditt konto, din miljö, dess hosting samt dina inställningar för språk (22 att välja mellan) och tema (mörkt eller ljust), som sparas i webbläsaren.
