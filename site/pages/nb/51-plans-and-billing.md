---
id: billing
path: /nb/docs/plans-and-billing/
title: Abonnementer, grenser og fakturering
nav: Abonnement og fakturering
section: Administrer
order: 51
updated: 2026-11-19
description: Velg og bytt HYPHA-abonnement, forstå grensene i Découverte, bruksbasert fakturering i Pro, årsforpliktelsen, mva., fakturaer og tilbakegangen til Découverte.
lead: Siden Innstillinger › Abonnement og fakturering viser abonnementet ditt, grensene dine, forbruket ditt og estimatet for perioden. Prisene står på siden Priser.
---
{{video:7-formule-et-consommation}}

## Abonnementene i korte trekk

| Abonnement | For | Pris eks. mva. |
|---|---|---|
| Libre | egendrift, uten grense | 0 € |
| Découverte | driftet tjeneste, for å prøve eller for en liten serverpark | 0 €, uten kredittkort |
| Pro | driftet tjeneste, bruksbasert | 2 € per vert og måned, 1,50 € ved årsabonnement |
| Entreprise | Pro med garantert support og en GDPR-avtale | Pro + 250 € per måned |

Hvert abonnement er beskrevet på siden [Priser](/nb/pricing/), og de avtalemessige reglene i [salgsvilkårene](/nb/terms/).

## Siden Abonnement og fakturering

**Innstillinger › Abonnement og fakturering** viser:

- abonnementet ditt, abonnementets tilstand, inneværende periode, mva. som brukes, valgt oppbevaringstid;
- **Grenser og forbruk**: verter og enheter aktive den siste timen, logger og sporinger mottatt i dag, tester kjørt fra S33D, statussider, forklaringer denne måneden;
- **verter avvist** av en grense de siste 24 timene;
- **estimatet for inneværende periode**, beregnet som fakturaen, og i Découverte hva Pro ville kostet denne måneden med forbruket ditt.

Bare **eieren** av arbeidsområdet velger abonnement og administrerer faktureringen.

## Når en grense i Découverte nås

HYPHA fakturerer aldri i det stille: en grense som nås avviser det som går utover den, melder fra om det og fakturerer ingenting.

| Grense | Hva som skjer |
|---|---|
| 5 aktive verter | verter som allerede er der, beholder plassen sin; én vert til blir avvist og dataene lagres ikke. En vert som er stum i en time, frigjør plassen sin. |
| 10 enheter eller skyressurser | samme regel |
| 500 MB logger og sporinger per dag | sendinger blir avvist til midnatt UTC; avviste linjer telles |
| 10 tester kjørt fra S33D, hvert 5. minutt som oftest | å opprette én test til blir avvist; en test kjørt av agentene dine er ikke begrenset |
| 30 KI-forklaringer per måned | tilgjengelig igjen den 1. i måneden |
| 1 statusside | å opprette én side til blir avvist |

Et banner i grensesnittet og meldingen som returneres til agenten sier hvilken grense som er nådd. Agenten forkaster da den avviste sendingen uten å lagre den, for ikke å fylle bufferen sin.

Oppbevaring i Découverte: logger og sporinger synlige i 3 dager, metrikker i 1 dag med full oppløsning og i 30 dager med oppløsning på 5 minutter.

## Beskyttelsesgrenser for tjenesten

I tillegg til grensene i abonnementet har et arbeidsområde i abonnementet Découverte daglige tak (UTC-døgn) som beskytter den delte tjenesten: de er satt minst ti ganger over det største arbeidsområdet som er målt, og vanlig bruk kommer ikke i nærheten av dem. Abonnementene Pro og Entreprise, betalt per vert, har ingen, og det har heller ikke S33Ds interne abonnement og egendrift.

| Signal | Tak per dag |
|---|---|
| Metrikkpunkter | 450 millioner |
| Kontrollresultater | 30 millioner |
| Hendelser | 1 million |
| Prosessrader | 30 millioner |
| Rader for nettverkstilkoblinger | 50 millioner |
| Containerrader | 20 millioner |
| Inventarpakker | 5 millioner |
| Databasespørringer (DBM) | 2 millioner |
| RUM-hendelser | 20 millioner per arbeidsområde, 5 millioner per applikasjon |
| Aktive metrikkserier (sett på 24 t) | 200 000 |

Et tak som nås, avviser sendingene for det signalet til midnatt UTC (svar 402, som agenten forkaster), teller dem, skriver en hendelse i arbeidsområdet og viser et banner i **Innstillinger › Abonnement og fakturering**. Ved taket for serier blir bare nye serier avvist: kjente serier fortsetter. Uansett abonnement er hver innsamlingsnøkkel også begrenset til 6 000 forespørsler per minutt og per tjenesteprosess (svar 429, som agenten sender på nytt senere). Skriv til [contact@s33d.fr](mailto:contact@s33d.fr) hvis et tak er til hinder for vanlig bruk.

## Bytt til Pro

1. **Innstillinger › Abonnement og fakturering › Velg Pro**.
2. Velg månedlig fakturering (uten forpliktelse) eller årlig fakturering (et antall forpliktede verter, betalt på forhånd).
3. Oppgi fakturerings-e-posten, landet, og for et foretak firmanavnet og EU-mva.-nummeret.
4. Betalingen skjer på Stripes sikre side. Abonnementet slås på så snart Stripe bekrefter betalingen.

## Slik faktureres Pro

- **Verter etter faktisk bruk**, regnet per time, ikke ved toppen: en vert som er til stede en halv måned, teller som en halv vertsmåned.
- **Nettverksenheter og skyressurser**: 0,50 € eks. mva. per stykk og måned, også regnet per time.
- **Logger og sporinger**: 10 GB logger og 5 GB sporinger inkludert per vert og måned, slått sammen i arbeidsområdet; utover det 0,10 € eks. mva. per mottatt GB.
- **Utvidet oppbevaring** (tilvalg): 30 dager (+0,05 € eks. mva. per mottatt GB) eller 90 dager (+0,15 € eks. mva. per mottatt GB), for logger og sporinger mottatt fra og med dagen for valget.
- **Tester kjørt fra S33D**: 50 tester inkludert; utover det 1 € eks. mva. per 10 000 kjøringer.
- Månedsperioden går fra den 1. til siste dag i måneden. Forbruket sendes til Stripe hver time; månedens faktura tar totalen.
- **Årlig**: forpliktede verter betales på forhånd (18 € eks. mva. per vert og år); timer utover forpliktelsen følger månedsprisen.

## Mva. og fakturaer

- Prisene er eksklusive mva. Fransk mva. på 20 %.
- Et foretak i et annet EU-land med et gyldig mva.-nummer (kontrollert av Stripe med VIES): omvendt avgiftsplikt, oppgitt nederst på fakturaen.
- Fakturaer og betalingsmåte: knappen **Betaling og fakturaer**, som åpner Stripes portal.
- HYPHA ser aldri bankopplysningene dine.

## Rabatter

- Ideelle organisasjoner, utdanning, forskning: −50 % på Pro-verter, på forespørsel til S33D med dokumentasjon; S33D bruker rabatten på arbeidsområdet ditt.
- Offentlige myndigheter: Pro-pris, betaling med fransk offentlig forvaltningsanvisning er mulig.

## Endre eller avslutte

- **Bytt til Entreprise**: månedsgebyret på 250 € eks. mva. legges til, forholdsmessig for inneværende måned. **Tilbake til Pro** fjerner det med en forholdsmessig kreditt.
- **Tilbake til Découverte**: abonnementet avsluttes ved slutten av inneværende periode (eller av årsforpliktelsen). Forbruket i perioden faktureres fortsatt, deretter gjelder grensene i Découverte.
