---
id: faq
kind: page
path: /sv/faq/
title: Vanliga frågor om HYPHA
updated: 2026-11-19
description: "Svar på vanliga frågor om HYPHA: pris, planer, hosting av data, agent, säkerhet, AI, egen drift, uppsägning."
lead: Korta svar på de frågor vi får oftast. Dokumentationen har detaljerna.
---
## Produkten

### Vad är HYPHA?

HYPHA är S33D:s övervakningsplattform: servermätvärden, loggar, spårningar, nätverk, moln, larm och statussidor på ett ställe. Den berättar den troliga orsaken till ett avbrott med belägg, på ditt språk, och föreslår sedan reparationen, som du godkänner med ett klick.

### Vad kan den övervaka?

Linux- och Windows-servrar, Docker-containrar, Kubernetes-kluster, databaser (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), webb- och e-postservrar, switchar, NAS, skrivare och UPS via SNMP, konton hos AWS, Azure, Google Cloud, OVHcloud och Scaleway, hypervisorer från vSphere, Proxmox, Hyper-V och KVM, webbplatser och API:er via syntetiska tester, och dina program via OpenTelemetry.

### Ersätter HYPHA våra nuvarande verktyg?

HYPHA täcker infrastrukturövervakning, loggar, spårningar, syntetiska tester, larm, incidenter och statussidor. Dess mätvärdesnamn följer Datadogs konventioner, och den tar emot OpenTelemetry och StatsD: dina instrumentpaneler och instrumenterade program hittar snabbt rätt.

### På vilka språk?

Gränssnittet, dokumentationen och förklaringarna av avbrott finns på 22 språk.

## Priser och planer

### Är HYPHA gratis?

Ja, på två sätt: planen **Libre** (programvaran på din server, utan begränsningar) och planen **Découverte** (hostad av S33D, 5 värdar, inget kreditkort). Planen **Pro** kostar 2 € exkl. moms per värd och månad, eller 1,50 € vid årsplan. Se [priser](/sv/pricing/).

### Hur räknas värdar?

Efter faktisk användning, per timme, över månaden, inte efter topp. En server som körs tio av trettio dagar räknas som en tredjedels värdmånad. En SNMP-enhet eller en molnresurs som läses av en koppling kostar 0,50 € exkl. moms per månad på Pro.

### Vad händer när jag når en begränsning i Découverte?

Det som överskrider den avvisas och gränssnittet talar om det för dig: en sjätte värd lagras inte, loggar över 500 MB avvisas till midnatt UTC, förklaringarna kommer tillbaka den 1:a i månaden. Ingenting faktureras någonsin utan att du går över till en betald plan.

### Finns det en bindning?

Inte på månadsplanen: du slutar när du vill, prenumerationen löper till slutet av den pågående månaden. Årsplanen binder ett antal värdar i ett år, betalda i förskott, i utbyte mot 25 % rabatt.

### Är priserna med eller utan moms?

Utan. Fransk moms på 20 % läggs till; ett företag i ett annat land i Europeiska unionen med ett giltigt momsnummer omfattas av omvänd skattskyldighet.

### Finns det rabatter?

Ja: −50 % på Pro för ideella organisationer, utbildning och forskning, med underlag. Lokala myndigheter betalar Pro-priset och kan betala via fransk offentlig betalningsanvisning (mandat administratif).

### Hur betalar jag?

Med kort, på Stripes säkra sida. S33D ser aldrig dina bankuppgifter. Planen Entreprise godtar inköpsorder och franska offentliga betalningsanvisningar (mandat administratif).

## Data och säkerhet

### Var hostas mina data?

På S33D:s egen infrastruktur, i Frankrike. AI-förklaringar skrivs på S33D:s servrar: ingenting går till en AI-leverantör. Vid egen drift lämnar ingenting din server.

### Hur länge sparas mina data?

Det beror på planen: i Découverte loggar och spårningar 3 dagar, mätvärden 30 dagar; i Pro loggar och spårningar 15 dagar (30 eller 90 dagar som tillval), mätvärden upp till 15 månader i upplösning på en timme. Se [integritetspolicyn](/sv/privacy/).

### Är agenten säker?

Den öppnar ingen port: den skickar sina data via HTTPS och frågar själv servern efter instruktioner. Dess uppdateringar är signerade och kontrolleras. Kopplingar använder skrivskyddade konton. Reparationer är avstängda som standard och släpper, när de är på, bara igenom namngivna åtgärder som du tillåter. Se [Säkerhet](/sv/docs/security/).

### Kan vi undvika att skicka känsliga data?

Ja. Maskeringsregeln `secrets` tar som standard bort token, lösenord och nycklar ur loggar, innan de skrivs. Andra regler (kort, IBAN, e-postadresser, telefonnummer, IP-adresser, personnummer) slås på med ett klick. Uteslutningsfilter släpper hela rader, och agenten kan få veta att den aldrig ska skicka vissa rader.

### Måste vi ge administratörsåtkomst till våra moln?

Nej. Varje koppling ber om den minsta läsbehörigheten: rollen Reader hos Azure, `compute.viewer` hos Google, några `Describe`-åtgärder hos AWS, `GET`-förfrågningar hos OVHcloud.

## AI och reparation

### Hur fungerar förklaringen av ett avbrott?

På ett larm, en värd, en loggrad eller en spårning samlar HYPHA loggar, mätvärden, kontroller, händelser och processer, och sedan beskriver S33D:s modell vad som händer, den troliga orsaken med belägg, åtgärden och hur man förebygger det. Räkna med 10 till 90 sekunder.

### Agerar AI:n på egen hand på mina servrar?

Nej. Den föreslår en namngiven åtgärd (till exempel att starta om en tjänst). En människa godkänner den med ett klick, och agenten kör den bara om värdens konfiguration tillåter det.

## Installation

### Hur installerar jag agenten?

Med ett kommando på Linux eller Windows, som anges i **Inställningar › Installera agenten**. Det finns också `.deb`- och `.rpm`-paket och en Docker-avbild. Se [Kom igång](/sv/docs/getting-started/).

### Gör agenten mina servrar långsammare?

Den siktar på mindre än en procent av en kärna och mindre än 60 MB minne, körs med låg prioritet, och systemd sätter tak för den om den skenar.

### Kan vi hosta HYPHA själva?

Ja, med Docker Compose: det är planen Libre, gratis och utan begränsningar. Se [Egen drift](/sv/docs/self-hosting/).

## Konto

### Hur slutar jag?

Gå tillbaka till Découverte från **Inställningar › Plan och fakturering**: prenumerationen upphör vid periodens slut. För att radera ditt konto och dina data skriver du till [contact@s33d.fr](mailto:contact@s33d.fr).

### Vem kontaktar jag?

S33D, på [contact@s33d.fr](mailto:contact@s33d.fr).
