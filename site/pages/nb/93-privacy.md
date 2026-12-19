---
id: privacy
kind: page
path: /nb/privacy/
title: Personvernerklæring for HYPHA
updated: 2026-12-19
description: "Hvordan S33D behandler personopplysninger i tjenesten HYPHA: konto- og faktureringsdata, kundenes overvåkingsdata, oppbevaringstider, databehandlere, drift i Frankrike, de registrertes rettigheter."
lead: HYPHA drives av S33D på egen infrastruktur, i Frankrike. Denne siden forteller hvilke data vi behandler, hvorfor, hvor lenge, med hvem, og hvordan du utøver rettighetene dine. Versjon av 17. desember 2026. Denne norske oversettelsen er gitt for å gjøre det enklere; den franske versjonen gjelder foran.
---

> Denne oversettelsen er ment som informasjon. Kun den franske versjonen er juridisk bindende.

## 1. Hvem behandler dataene dine

**S33D**, et fransk SARL med en aksjekapital på 1 000 €, handels- og foretaksregisteret i Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Frankrike. Kontakt for ethvert spørsmål om dataene dine: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D opptrer i to egenskaper:

| Data | S33Ds rolle |
|---|---|
| Kontoer, medlemmer, fakturering, support, sikkerhet og måling av nettstedet og grensesnittet | **behandlingsansvarlig** |
| Overvåkingsdata som kundene sender (metrikker, logger, sporinger, inventar, hendelser) | **databehandler** for kunden, som er behandlingsansvarlig |

Ved egendrift (abonnementet Libre) mottar S33D ingen data: alt blir på kundens server.

## 2. Data som S33D er behandlingsansvarlig for

| Data | Formål | Rettslig grunnlag | Oppbevaring |
|---|---|---|---|
| Konto: identifikator, e-postadresse, navn, dato for siste pålogging | opprette og sikre tilgang, knytte til arbeidsområder | oppfyllelse av avtalen | så lenge kontoen finnes; sletting på forespørsel, eller innen 25 timer etter at du har slettet S33D-kontoen din |
| Arbeidsområder: medlemskap, rolle, invitasjoner | administrere rettigheter i et arbeidsområde | oppfyllelse av avtalen | så lenge arbeidsområdet finnes; medlemskapet ditt opphører med kontoen din |
| Økt: informasjonskapselen `__Host-hypha_session`, IP-adresse og nettleser for økten | holde deg pålogget | oppfyllelse av avtalen | 7 dager |
| Økt i iOS- og Android-appene: påloggingstoken lagret i enhetens nøkkelring (iOS) eller krypterte lagring (Android), IP-adresse og appversjon | holde appen pålogget | oppfyllelse av avtalen | 90 dager, fornyet så lenge appen brukes; slettet ved avlogging |
| Varsler på enheten: enhetstoken (app) eller abonnementsadresse (nettleser), nøkler for kryptering av varsler, språk | sende varslene du har valgt | oppfyllelse av avtalen | så lenge varslene er slått på; slettet så snart Apple, Google eller nettleserens utgiver melder at enheten er borte |
| Revisjonslogg: forfatter, handling, objekt, dato, IP-adresse, nettleser | sikkerhet, bevis for endringer | berettiget interesse | 13 måneder; når du sletter kontoen din, mister oppføringene dine navnet, IP-adressen og nettleseren din |
| Fakturering: firmanavn, fakturerings-e-post, land, mva.-nummer, abonnement, forbruk, fakturaer | fakturere betalte abonnementer | oppfyllelse av avtalen, rettslig forpliktelse | 10 år for regnskapsdokumenter |
| Henvendelser til support | besvare forespørsler | oppfyllelse av avtalen, berettiget interesse | 3 år etter siste henvendelse |
| Tekniske serverlogger: IP-adresse, dato, forespurt side, nettleser | sikkerhet og forsvarlig drift av tjenesten | berettiget interesse, rettslig forpliktelse | 1 år på det meste |
| Måling av grensesnittet: sidevisninger, innlastingstider, JavaScript-feil, uten adresseparametere | rette opp treghet og feil i grensesnittet | berettiget interesse | 30 dager |
| Måling av iOS- og Android-appen, etter ditt samtykke: åpnede skjermer, bevegelser, feil og krasj, kall til hypha.s33d.fr (adresse uten parametere, status, varighet), kontonummeret ditt, enhetsmodell og systemversjon | rette problemer i appen | samtykke, som du når som helst kan trekke tilbake i appens Innstillinger | 30 dager |

S33D-kontoen brukes til å logge inn på flere tjenester fra S33D. Hvis du velger å logge inn med Google, Microsoft, Apple, Facebook eller GitHub, mottar S33D bare identifikatoren din, den verifiserte e-postadressen og navnet fra den leverandøren; S33D har aldri tilgang til passordet ditt.

S33D selger ingen data og bruker dem ikke til reklame.

## 3. Overvåkingsdata

Dataene som kunden sender til Tjenesten, kan inneholde personopplysninger: brukernavn eller IP-adresser i logger, e-postadresser, maskinnavn, attributter i sporinger, adresser til sider som er sett av besøkende på et nettsted som følges med RUM. For disse dataene:

- er **kunden behandlingsansvarlig**: den velger hva den sender, informerer de berørte personene og besvarer henvendelsene deres;
- er **S33D databehandler**: S33D behandler disse dataene bare for å levere Tjenesten, etter kundens konfigurasjon, i henhold til punkt 13 i [salgsvilkårene](/nb/terms/); abonnementet Entreprise omfatter en signert databehandleravtale;
- skrives forklaringer og etteranalyser av KI-modellen til S33D, på S33Ds egne servere i Frankrike. Data som sendes til modellen, går ikke til noen KI-leverandør og brukes ikke til å trene en modell;
- har kunden verktøy for å begrense det den sender: maskering ved ankomst (regelen `secrets` på som standard; kort, IBAN, e-postadresser, telefonnumre, offentlige IP-adresser, personnumre etter valg), ekskluderingsfiltre, linjer som agenten forkaster før noen sending.

### Oppbevaringstider

Visningstiden avhenger av abonnementet; dataene slettes deretter når den regelmessige utrenskingen av databasen kjøres, vist i siste kolonne.

| Data | Découverte | Pro og Entreprise | Slettet senest |
|---|---|---|---|
| Logger og sporinger | 3 dager | 15 dager; 30 eller 90 dager med tilvalget utvidet oppbevaring | 16 dager etter mottak; med tilvalget 31 eller 91 dager |
| Metrikker med full oppløsning | 1 dag | 15 dager | 16 dager |
| Metrikker med 5 minutter | 30 dager | 92 dager | 93 dager |
| Metrikker med én time | vises ikke | 15 måneder | 16 måneder |
| Databasespørringer (DBM) | 15 dager | 15 dager | 16 dager |
| RUM-hendelser fra overvåkede nettsteder | 30 dager | 30 dager | 31 dager |
| Brukerøkter fra overvåkede nettsteder og applikasjoner | 30 dager etter siste besøk | 30 dager etter siste besøk | 31 dager etter siste besøk |
| Prosesser, nettverkstilkoblinger, containere | 3 dager | 3 dager | 4 dager |
| Kontrollresultater | 30 dager | 30 dager | 31 dager |
| Resultater fra syntetiske tester | 92 dager | 92 dager | 93 dager |
| Hendelser og tilstandsendringer for alarmer | 13 måneder | 13 måneder | 14 måneder |
| Inventar over maskinvare og programvare | siste rapport fra hver vert | siste rapport fra hver vert | når verten eller arbeidsområdet slettes |

Innstillingene i arbeidsområdet (overvåkere, dashbord, kanaler, incidenter) oppbevares så lenge arbeidsområdet finnes. På eierens forespørsel slettes arbeidsområdet og dataene i det uten å vente på disse fristene, med forbehold for faktureringsdokumenter.

Når du sletter S33D-kontoen din, sletter HYPHA under normale forhold innen 25 timer kontoen din og hvert arbeidsområde der du var det eneste medlemmet, med dataene. Et delt arbeidsområde blir værende hos de andre medlemmene: var du eneste eier, blir administratoren som har vært med lengst, eier; API-nøklene du har opprettet, slettes, og adressen din erstattes med en nøytral merknad i incidentene og revisjonsloggen. Varslingskanalene forblir slik arbeidsområdet har satt dem opp. Faktureringsbilag oppbevares i 10 år, uten firmanavn, faktura-e-post eller MVA-nummer.

## 4. Mottakere og databehandlere

Dataene er bare tilgjengelige for de ansatte hos S33D som trenger dem for Tjenesten, og for medlemmer av arbeidsområdet etter rollen sin. S33D bruker følgende databehandlere:

| Databehandler | Rolle | Data | Sted |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | betaling og fakturering av betalte abonnementer | faktureringsidentitet, e-post, land, mva.-nummer, betalingsmåte (oppgitt hos Stripe), beløp | Irland; mulige overføringer til USA, dekket av standardkontraktsbestemmelsene til Europakommisjonen |
| OVH SAS | drift av S33Ds to servere for e-postvideresending | varsel- og rapport-e-poster (mottakeradresse, innhold i alarmer) | Frankrike |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) og nettleserens utgiver (Google, Mozilla, Apple, Microsoft) | levering av varsler til iPhone, iPad, Android-telefon eller nettleser | enhetstoken og et ende-til-ende-kryptert varsel som de ikke kan lese; på iPhone og iPad vises en generell tekst («Nytt varsel. Åpne HYPHA for å lese det.») hvis enheten ikke kan dekryptere det | USA; overføringer dekket av standardkontraktsbestemmelsene til Europakommisjonen |

Ingen annen databehandler mottar data fra Tjenesten: ikke noe verktøy for publikumsmåling, ikke noe annonsenettverk, ikke noen KI-leverandør. SMS-varsler, som er varslet som kommende, vil føre til en oppdatering av denne listen før de åpnes.

Varslingskanalene som kunden konfigurerer (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhooks), og kundens sakshåndteringsverktøy (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) mottar alarmer, og om kunden ønsker det også meldte incidenter og vedlikeholdsvinduer, etter kundens instruks; de er kundens egne leverandører. HYPHA leser også, i disse sakshåndteringsverktøyene, tilbake status og tildelt person for sakene HYPHA har åpnet. På samme måte leser skykoblingene kontoene som kunden peker ut, fra kundens egne agenter.

S33D kan utlevere data til myndigheter som ber om dem innenfor et rettslig rammeverk.

## 5. Drift og overføringer

Tjenesten og dataene i den drives på S33Ds egen infrastruktur, i Frankrike. De eneste mulige overføringene utenfor EU er Stripes, beskrevet ovenfor, og de som kunden utløser ved å velge en varslingskanal som ligger utenfor EU.

## 6. Sikkerhet

S33D krypterer utvekslingene (HTTPS), beholder bare avtrykket av API-nøklene, registrerer hver endring i revisjonsloggen, skiller data etter arbeidsområde og anvender tiltakene som er beskrevet på siden [Sikkerhet](/nb/docs/security/). Intet tiltak fjerner all risiko: S33D underretter kunden om ethvert brudd på personopplysningssikkerheten som gjelder kunden, uten ugrunnet opphold.

## 7. Informasjonskapsler og lagring i nettleseren

| Navn | Type | Formål | Varighet |
|---|---|---|---|
| `__Host-hypha_session` (`hypha_session` på en egendriftet server uten HTTPS) | informasjonskapsel, nødvendig | pålogging til grensesnittet | 7 dager |
| `__Host-hypha_oidc` (`hypha_oidc` uten HTTPS) | informasjonskapsel, nødvendig | beskytte påloggingen med S33D-kontoen | 10 minutter |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | lokal lagring | valgt språk, tema, meny og oppdatering | til du sletter dem |
| `hypha_rum_sid` | øktlagring | måling av ytelsen til grensesnittet | 30 minutters inaktivitet, og når fanen lukkes |
| `hypha_sid` | informasjonskapsel, publikumsmåling (etter ditt samtykke) | koble sidene i grensesnittet som du ser på, til forespørslene serveren mottar | 30 minutters inaktivitet |

Ingen informasjonskapsler for reklame eller sosiale nettverk. Betalingssiden til Stripe setter sine egne informasjonskapsler, som reguleres av Stripes retningslinjer.

RUM-skriptet som kunden plasserer på sine egne nettsteder, setter en informasjonskapsel `hypha_sid`: en tilfeldig trukket øktidentifikator, slettet etter 30 minutters inaktivitet, som tilgangsloggene på kundens server finner igjen (alternativet `data-cookie="false"` fjerner den). Det registrerer viste sider, klikk (navnet på elementet, aldri en inntastet verdi) og nettverkskall (adresse uten parametere, status, varighet), og fjerner adresseparametere som standard. SDK-ene for Android og iOS registrerer de samme dataene i kundens applikasjoner. Økter som gjenoppbygges fra tilgangslogger, beholder aldri verdien av en informasjonskapsel: bare et fingeravtrykk beregnet med en hemmelighet som er egen for arbeidsområdet. Kunden informerer de besøkende om denne målingen og innhenter samtykket deres der loven krever det. Når kunden sender tilgangsloggene fra serverne sine, teller publikumssiden også besøkene på kundens nettsteder og hvor de kommer fra: et fingeravtrykk av adressen og nettleseren, beregnet med den samme hemmeligheten, brukes til dette i høyst fire dager, deretter gjenstår bare tall per dag. Slik teller S33D også besøkene på hypha.s33d.fr.

## 8. Rettighetene dine

Du har rett til innsyn, retting, sletting, begrensning, dataportabilitet og innsigelse, og rett til å gi instrukser om skjebnen til dataene dine etter din død. Skriv til [contact@s33d.fr](mailto:contact@s33d.fr); vi svarer innen én måned. Det kan bli bedt om legitimasjon hvis det er tvil om identiteten din.

For overvåkingsdata må du først kontakte kunden som bruker HYPHA: den er behandlingsansvarlig. S33D videresender enhver henvendelse den mottar, til kunden.

Du kan sende en klage til CNIL, den franske datatilsynsmyndigheten (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), eller til myndigheten i ditt eget land.

### Slette kontoen din

HYPHA-kontoen din er S33D-kontoen din. Slik sletter du den, i en nettleser eller i HYPHA-appen (Innstillinger, «Slett kontoen min»):

1. åpne [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) og logg på;
2. bekreft slettingen.

Innen 25 timer sletter HYPHA kontoen din, øktene dine i nettleseren og appene, enhetene dine som er registrert for varsler, API-nøklene dine og hvert arbeidsområde der du var det eneste medlemmet, med dataene i det. Igjen blir faktureringsbilagene, 10 år, uten firmanavn, fakturerings-e-post eller mva-nummer, og linjene i revisjonsloggen, høyst 13 måneder, uten navnet ditt, IP-adressen din eller nettleseren din. For å slette en del av dataene dine uten å slette kontoen, skriv til [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Endringer

Denne erklæringen kan endres, særlig med nye funksjoner. Datoen for versjonen står øverst på siden; viktige endringer varsles med e-post til eierne av arbeidsområder.
