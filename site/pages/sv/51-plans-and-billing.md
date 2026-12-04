---
id: billing
path: /sv/docs/plans-and-billing/
title: Planer, begränsningar och fakturering
nav: Planer och fakturering
section: Administrera
order: 51
updated: 2026-11-19
description: Välj och byt HYPHA-plan, förstå begränsningarna i Découverte, den användningsbaserade faktureringen i Pro, den årliga bindningen, moms, fakturor och återgången till Découverte.
lead: Sidan Inställningar › Plan och fakturering visar din plan, dina begränsningar, din användning och uppskattningen för perioden. Priserna finns på sidan Priser.
---
{{video:7-formule-et-consommation}}

## Planerna i korthet

| Plan | För | Pris exkl. moms |
|---|---|---|
| Libre | egen drift, utan begränsning | 0 € |
| Découverte | hostad tjänst, för att prova eller för en liten serverpark | 0 €, inget kreditkort |
| Pro | hostad tjänst, användningsbaserad | 2 € per värd och månad, 1,50 € vid årsplan |
| Entreprise | Pro med garanterad support och ett GDPR-avtal | Pro + 250 € per månad |

Varje plan beskrivs på sidan [Priser](/sv/pricing/), och de avtalsmässiga reglerna finns i [försäljningsvillkoren](/sv/terms/).

## Sidan Plan och fakturering

**Inställningar › Plan och fakturering** visar:

- din plan, prenumerationens tillstånd, den pågående perioden, den tillämpade momsen, den valda lagringstiden;
- **Begränsningar och användning**: värdar och enheter som varit aktiva den senaste timmen, loggar och spårningar som tagits emot i dag, tester som körts från S33D, statussidor, månadens förklaringar;
- **värdar som avvisats** av en begränsning de senaste 24 timmarna;
- **uppskattningen för den pågående perioden**, beräknad som fakturan, och i Découverte vad Pro skulle kosta den här månaden med din användning.

Bara miljöns **ägare** väljer plan och hanterar faktureringen.

## När en begränsning i Découverte nås

HYPHA debiterar aldrig i tysthet: en nådd begränsning avvisar det som överskrider den, rapporterar det och fakturerar ingenting.

| Begränsning | Vad som händer |
|---|---|
| 5 aktiva värdar | värdar som redan finns behåller sin plats; ytterligare en värd avvisas och dess data lagras inte. En värd som varit tyst i en timme frigör sin plats. |
| 10 enheter eller molnresurser | samma regel |
| 500 MB loggar och spårningar per dag | utskick avvisas till midnatt UTC; avvisade rader räknas |
| 10 tester som körs från S33D, högst var 5:e minut | att skapa ytterligare ett test avvisas; ett test som körs av dina agenter är inte begränsat |
| 30 AI-förklaringar per månad | tillgängliga igen den 1:a i månaden |
| 1 statussida | att skapa ytterligare en sida avvisas |

Ett fält i gränssnittet och meddelandet som agenten får tillbaka anger vilken begränsning som nåtts. Agenten släpper då det avvisade utskicket utan att lagra det, för att inte fylla sin buffert.

Lagringstid i Découverte: loggar och spårningar synliga i 3 dagar, mätvärden 1 dag i full upplösning och 30 dagar i upplösning på 5 minuter.

## Skyddstak för tjänsten

Utöver planens begränsningar har en miljö med planen Découverte dagliga tak (UTC-dygn) som skyddar den delade tjänsten: de ligger minst tio gånger över den största uppmätta miljön, och normal användning kommer inte i närheten. Planerna Pro och Entreprise, som betalas per värd, har inga, och det har inte heller S33D:s interna plan och egen drift.

| Signal | Tak per dag |
|---|---|
| Mätpunkter | 450 miljoner |
| Kontrollresultat | 30 miljoner |
| Händelser | 1 miljon |
| Processrader | 30 miljoner |
| Rader för nätverksanslutningar | 50 miljoner |
| Containerrader | 20 miljoner |
| Inventeringspaket | 5 miljoner |
| Databasfrågor (DBM) | 2 miljoner |
| RUM-händelser | 20 miljoner per miljö, 5 miljoner per program |
| Aktiva mätvärdesserier (sedda inom 24 tim) | 200 000 |

Ett nått tak avvisar den signalens utskick till midnatt UTC (svar 402, som agenten släpper), räknar dem, skriver en händelse i miljön och visar ett fält i **Inställningar › Plan och fakturering**. Vid taket för serier avvisas bara nya serier: kända serier fortsätter. Oavsett plan är varje inmatningsnyckel också begränsad till 6 000 förfrågningar per minut och per tjänsteprocess (svar 429, som agenten skickar igen senare). Skriv till [contact@s33d.fr](mailto:contact@s33d.fr) om ett tak hindrar normal användning.

## Gå över till Pro

1. **Inställningar › Plan och fakturering › Välj Pro**.
2. Välj månadsfakturering (ingen bindning) eller årsfakturering (ett antal bundna värdar, betalda i förskott).
3. Ange fakturans e-postadress, landet och, för ett företag, företagsnamnet och EU-momsnumret.
4. Betalningen sker på Stripes säkra sida. Planen aktiveras så snart Stripe bekräftar betalningen.

## Hur Pro faktureras

- **Värdar efter faktisk användning**, räknade per timme, inte efter topp: en värd som finns med halva månaden räknas som en halv värdmånad.
- **Nätverksenheter och molnresurser**: 0,50 € exkl. moms styck och månad, också räknade per timme.
- **Loggar och spårningar**: 10 GB loggar och 5 GB spårningar ingår per värd och månad, poolade över miljön; därutöver 0,10 € exkl. moms per mottaget GB.
- **Förlängd lagringstid** (tillval): 30 dagar (+0,05 € exkl. moms per mottaget GB) eller 90 dagar (+0,15 € exkl. moms per mottaget GB), för loggar och spårningar som tas emot från och med den dag valet görs.
- **Tester som körs från S33D**: 50 tester ingår; därutöver 1 € exkl. moms per 10 000 körningar.
- Månadsperioden löper från den 1:a till månadens sista dag. Användningen skickas till Stripe varje timme; månadens faktura tar totalen.
- **Årsvis**: bundna värdar betalas i förskott (18 € exkl. moms per värd och år); timmar utöver bindningen följer månadspriset.

## Moms och fakturor

- Priserna är exklusive moms. Fransk moms på 20 %.
- Ett företag i ett annat land i Europeiska unionen med ett giltigt momsnummer (kontrolleras av Stripe via VIES): omvänd skattskyldighet, anges längst ned på fakturan.
- Fakturor och betalningssätt: knappen **Betalning och fakturor**, som öppnar Stripes portal.
- HYPHA ser aldrig dina bankuppgifter.

## Rabatter

- Ideella organisationer, utbildning, forskning: −50 % på Pro-värdar, på begäran hos S33D med underlag; S33D tillämpar rabatten på din miljö.
- Lokala myndigheter: Pro-pris, betalning via fransk offentlig betalningsanvisning (mandat administratif) möjlig.

## Ändra eller avsluta

- **Gå över till Entreprise**: den månatliga avgiften på 250 € exkl. moms läggs till, proportionellt för den pågående månaden. **Tillbaka till Pro** tar bort den med en proportionell kredit.
- **Tillbaka till Découverte**: prenumerationen upphör vid slutet av den pågående perioden (eller av den årliga bindningen). Periodens användning faktureras fortfarande, därefter gäller begränsningarna i Découverte.
