---
id: faq
kind: page
path: /nb/faq/
title: Vanlige spørsmål om HYPHA
updated: 2026-11-19
description: "Svar på vanlige spørsmål om HYPHA: pris, abonnementer, datalagring, agent, sikkerhet, KI, egendrift, oppsigelse."
lead: Korte svar på spørsmålene vi får oftest. Dokumentasjonen har detaljene.
---
## Produktet

### Hva er HYPHA?

HYPHA er overvåkingsplattformen til S33D: servermetrikker, logger, sporinger, nettverk, skytjenester, alarmer og statussider, på ett sted. Den forteller deg den sannsynlige årsaken til en driftsstans med bevisene, på ditt språk, og foreslår deretter utbedringen, som du godkjenner med ett klikk.

### Hva kan den overvåke?

Linux- og Windows-servere, Docker-containere, Kubernetes-klynger, databaser (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server …), web- og e-postservere, svitsjer, NAS, skrivere og UPS over SNMP, kontoer hos AWS, Azure, Google Cloud, OVHcloud og Scaleway, vSphere, hypervisorene Proxmox, Hyper-V og KVM, nettsteder og API-er gjennom syntetiske tester, og applikasjonene dine gjennom OpenTelemetry.

### Erstatter HYPHA verktøyene vi bruker i dag?

HYPHA dekker infrastrukturovervåking, logger, sporinger, syntetiske tester, alarmer, incidenter og statussider. Metrikknavnene følger konvensjonene til Datadog, og den mottar OpenTelemetry og StatsD: dashbordene og de instrumenterte applikasjonene dine finner raskt veien.

### På hvilke språk?

Grensesnittet, dokumentasjonen og forklaringene av driftsstans finnes på 22 språk.

## Priser og abonnementer

### Er HYPHA gratis?

Ja, på to måter: abonnementet **Libre** (programvaren på din server, uten grenser) og abonnementet **Découverte** (driftet av S33D, 5 verter, uten kredittkort). Abonnementet **Pro** koster 2 € eks. mva. per vert og måned, eller 1,50 € ved årsabonnement. Se [priser](/nb/pricing/).

### Hvordan telles verter?

Etter faktisk bruk, per time, over måneden, ikke ved toppen. En server som går ti dager av tretti, teller som en tredjedel av en vertsmåned. En SNMP-enhet eller en skyressurs lest av en kobling koster 0,50 € eks. mva. per måned i Pro.

### Hva skjer når jeg når en grense i Découverte?

Det som går utover grensen, blir avvist, og grensesnittet sier fra: en sjette vert lagres ikke, logger utover 500 MB blir avvist til midnatt UTC, forklaringer kommer tilbake den 1. i måneden. Ingenting faktureres noen gang uten at du bytter til et betalt abonnement.

### Er det noen forpliktelse?

Ikke i det månedlige abonnementet: du slutter når du vil, og abonnementet varer til slutten av inneværende måned. Årsabonnementet forplikter et antall verter for ett år, betalt på forhånd, mot 25 % rabatt.

### Er prisene med eller uten mva.?

Uten. Fransk mva. på 20 % kommer i tillegg; et foretak i et annet EU-land med et gyldig mva.-nummer har omvendt avgiftsplikt.

### Finnes det rabatter?

Ja: −50 % på Pro for ideelle organisasjoner, utdanning og forskning, med dokumentasjon. Offentlige myndigheter betaler Pro-prisen og kan betale med fransk offentlig forvaltningsanvisning.

### Hvordan betaler jeg?

Med kort, på Stripes sikre side. S33D ser aldri bankopplysningene dine. Abonnementet Entreprise godtar bestillinger og franske offentlige forvaltningsanvisninger.

## Data og sikkerhet

### Hvor lagres dataene mine?

På S33Ds egen infrastruktur, i Frankrike. KI-forklaringer skrives på S33Ds servere: ingenting går til en KI-leverandør. Ved egendrift forlater ingenting serveren din.

### Hvor lenge oppbevares dataene mine?

Det avhenger av abonnementet: i Découverte, logger og sporinger 3 dager, metrikker 30 dager; i Pro, logger og sporinger 15 dager (30 eller 90 dager som tilvalg), metrikker opptil 15 måneder med oppløsning på én time. Se [personvernerklæringen](/nb/privacy/).

### Er agenten trygg?

Den åpner ingen port: den sender dataene sine over HTTPS og spør selv serveren. Oppdateringene er signert og kontrollert. Koblingene bruker skrivebeskyttede kontoer. Utbedringer er av som standard og slipper, når de er på, bare gjennom navngitte handlinger som du tillater. Se [Sikkerhet](/nb/docs/security/).

### Kan vi unngå å sende sensitive data?

Ja. Maskeringsregelen `secrets` fjerner tokens, passord og nøkler fra logger som standard, før de skrives. Andre regler (kort, IBAN, e-postadresser, telefonnumre, IP-adresser, personnumre) slås på med ett klikk. Ekskluderingsfiltre forkaster hele linjer, og agenten kan få beskjed om aldri å sende enkelte linjer.

### Må vi gi administratortilgang til skytjenestene våre?

Nei. Hver kobling ber om den minste lesetillatelsen: rollen Reader hos Azure, `compute.viewer` hos Google, noen få `Describe`-handlinger hos AWS, `GET`-forespørsler hos OVHcloud.

## KI og utbedring

### Hvordan fungerer forklaringen av en driftsstans?

På en alarm, en vert, en logglinje eller en sporing samler HYPHA logger, metrikker, kontroller, hendelser og prosesser, og deretter beskriver modellen til S33D hva som skjer, den sannsynlige årsaken med bevisene, utbedringen og hvordan du hindrer at det skjer igjen. Regn med 10 til 90 sekunder.

### Handler KI-en på egen hånd på serverne mine?

Nei. Den foreslår en navngitt handling (for eksempel å starte en tjeneste på nytt). Et menneske godkjenner den med ett klikk, og agenten kjører den bare hvis vertens konfigurasjon tillater det.

## Installasjon

### Hvordan installerer jeg agenten?

Én kommando på Linux eller Windows, oppgitt i **Innstillinger › Installer agenten**. Det finnes også pakkene `.deb` og `.rpm` og et Docker-image. Se [Kom i gang](/nb/docs/getting-started/).

### Gjør agenten serverne mine tregere?

Den sikter mot under én prosent av en kjerne og under 60 MB minne, kjører med lav prioritet, og systemd setter tak for den hvis den løper løpsk.

### Kan vi drifte HYPHA selv?

Ja, med Docker Compose: det er abonnementet Libre, gratis og uten grenser. Se [Egendrift](/nb/docs/self-hosting/).

## Konto

### Hvordan slutter jeg?

Gå tilbake til Découverte fra **Innstillinger › Abonnement og fakturering**: abonnementet avsluttes ved slutten av perioden. For å slette kontoen din og dataene dine, skriv til [contact@s33d.fr](mailto:contact@s33d.fr).

### Hvem kontakter jeg?

S33D, på [contact@s33d.fr](mailto:contact@s33d.fr).
