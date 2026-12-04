---
id: accounts
path: /nl/docs/accounts-and-roles/
title: Accounts, rollen, sleutels en auditlogboek
nav: Accounts en rollen
section: Beheren
order: 50
updated: 2026-11-19
description: Beheer de leden van een HYPHA-omgeving, hun rollen, ingestie- en applicatiesleutels en het auditlogboek.
lead: Vier rollen, twee soorten sleutels en een overzicht van elke wijziging.
---
## Omgevingen en aanmelden

- Op hypha.s33d.fr meld je je aan met een S33D-account (single sign-on). Eén account kan tot meerdere omgevingen behoren; de keuzelijst bovenaan het scherm schakelt ertussen.
- Bij zelf hosten zijn accounts lokaal (login en wachtwoord) en kan een aanmelding via OpenID Connect worden toegevoegd.
- Een sessie duurt 7 dagen.

## Rollen

| Rol | Kan |
|---|---|
| Lezer (`viewer`) | alles zien, een uitleg aanvragen |
| Lid (`member`) | daarnaast: monitoren, dashboards, downtimes, incidenten, weergaven, synthetische tests, SLO’s, rapporten, een actie voorstellen |
| Beheerder (`admin`) | daarnaast: kanalen, sleutels, leden, maskering van logboeken, serverpark, goedkeuring van acties, statuspagina’s, openbare deling van dashboards |
| Eigenaar (`owner`) | alles; alleen een eigenaar kan een andere eigenaar aanwijzen |

## Uitnodigen

**Instellingen › Leden**: een e-mailadres en een rol. De uitnodiging wordt actief wanneer de persoon zich met dat adres aanmeldt. Een beheerder kan op elk moment een rol wijzigen of een lid verwijderen.

## Sleutels

**Instellingen › API-sleutels**:

| Sleutel | Dient om | Header |
|---|---|---|
| Ingestie | gegevens te sturen: agents, OpenTelemetry | `X-Hypha-Api-Key` (of `Authorization: Bearer` voor OTLP) |
| Applicatie | de API van de interface aan te roepen vanuit een script | `X-Hypha-App-Key` |

- Een sleutel begint met `hph_`, gevolgd door 40 tekens. Hij wordt maar één keer getoond, bij het aanmaken: HYPHA bewaart alleen de vingerafdruk ervan.
- Een applicatiesleutel handelt met de rol van de persoon die hem heeft aangemaakt.
- Een ingestiesleutel geeft geen toegang tot de API van de interface.
- Een sleutel wordt met één klik ingetrokken; agents die hem gebruiken worden meteen geweigerd. Om hem te vervangen maak je de nieuwe aan, installeer je die (`HYPHA_FORCE_CONF=1` bij herinstallatie) en trek je daarna de oude in.

## Auditlogboek

**Instellingen › Audit** (beheerder): elke schrijfactie via de interface of de API komt erin: aanmaken, wijzigen, verwijderen, bevestigen, downtime, goedkeuring of afwijzing van een actie, testverzending, sleutelrotatie, aanmelden, afmelden. Per vermelding: datum, auteur, object, samenvatting, status vóór en na, IP-adres. Filters op periode, auteur, objecttype, actie en tekst.

Vermeldingen worden 13 maanden bewaard.

## Verbruik

**Instellingen › Verbruik** toont, dag per dag, de ontvangen logregels en hun volume, metriekpunten, spans, RUM-gebeurtenissen en controles, evenals het aantal hosts, apparaten en reeksen, en de spraakzaamste services. Zie ook [Abonnementen en facturering](/nl/docs/plans-and-billing/).

## Profiel

**Instellingen › Profiel**: je account, je omgeving, de hosting ervan, en je voorkeuren voor taal (22 om uit te kiezen) en thema (donker of licht), die in de browser worden bewaard.
