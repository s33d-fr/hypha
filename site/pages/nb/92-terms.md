---
id: terms
kind: page
path: /nb/terms/
title: Salgsvilkår for HYPHA
updated: 2026-11-19
description: "Alminnelige salgsvilkår for den driftede tjenesten HYPHA fra S33D: abonnementene Découverte, Pro og Entreprise, priser, bruksbasert fakturering, betaling, oppsigelse, data, ansvar."
lead: Disse vilkårene regulerer bruken av tjenesten HYPHA som drives av S33D på hypha.s33d.fr. Versjon av 19. november 2026. Denne norske oversettelsen er gitt for å gjøre det enklere; den franske versjonen gjelder foran.
---

> Denne oversettelsen er ment som informasjon. Kun den franske versjonen er juridisk bindende.

## 1. Formål

Disse alminnelige salgsvilkårene («Vilkårene») regulerer leveringen av overvåkingstjenesten **HYPHA**, som drives av S33D og er tilgjengelig på hypha.s33d.fr («Tjenesten»), i abonnementene **Découverte**, **Pro** og **Entreprise**. Å opprette et arbeidsområde eller tegne et abonnement innebærer aksept av de gjeldende Vilkårene.

Abonnementet **Libre** (programvaren som kunden installerer på sine egne servere) er ikke en tjeneste levert av S33D: det reguleres av programvarelisensene, AGPL v3 for serveren og grensesnittet, Apache 2.0 for agenten, og ikke av disse Vilkårene.

## 2. Leverandør

Tjenesten leveres av **S33D**, et fransk SARL med en aksjekapital på 1 000 €, registrert i handels- og foretaksregisteret i Douai under nummer 131 908 329, EU-mva.-nummer FR16131908329, med forretningsadresse 6 Résidence Beauséjour, 59310 Faumont, Frankrike. Kontakt: [contact@s33d.fr](mailto:contact@s33d.fr). Se [juridisk informasjon](/nb/legal-notice/).

## 3. Kunder

Tjenesten henvender seg til foretak, ideelle organisasjoner, utdannings- og forskningsinstitusjoner, offentlige myndigheter og privatpersoner. Bestemmelsene som gjelder særskilt forbrukere (punkt 10 og 16), gjelder bare for en kunde som handler utenfor enhver yrkesmessig virksomhet.

## 4. Konto og arbeidsområde

Tilgang skjer med en S33D-konto. Den første påloggingen oppretter et **arbeidsområde** i abonnementet Découverte, der brukeren er **eier**. Bare eieren velger abonnement og administrerer faktureringen; eieren svarer for medlemmene vedkommende inviterer. Kunden holder påloggingsopplysninger og nøkler fortrolige og tilbakekaller enhver kompromittert nøkkel.

## 5. Beskrivelse av Tjenesten

Tjenesten samler inn, lagrer og viser overvåkingsdataene som kunden sender gjennom sine agenter, koblinger og applikasjoner: metrikker, logger, sporinger, kontroller, hendelser, inventar. Den evaluerer overvåkere, sender varsler, skriver forklaringer og etteranalyser med kunstig intelligens-modellen til S33D, og kjører, etter kundens godkjenning, handlinger på avstand som konfigurasjonen til agentene tillater. Innholdet i hvert abonnement er beskrevet på siden [Priser](/nb/pricing/) som gjelder på tegningsdatoen.

Funksjoner som er varslet som «under utvikling» eller «kommer» på siden Priser (SAML SSO, SMS-varsler), skyldes først når de er gjort tilgjengelige.

## 6. Priser

Prisene er oppgitt i euro **eksklusive mva.** Fransk mva. til gjeldende sats (20 %) kommer i tillegg. En kunde som er et foretak etablert i en annen EU-medlemsstat, og som har et validert mva.-nummer, faktureres uten mva. etter ordningen med omvendt avgiftsplikt.

- **Découverte**: gratis, uten betalingsmåte. Det er begrenset (antall verter og enheter, daglig volum av logger og sporinger, syntetiske tester, KI-forklaringer, statussider, oppbevaringstider) slik det står på siden Priser. Det som overskrider en grense, blir avvist og meldt, aldri fakturert.
- **Pro**: 2 € eks. mva. per vert og måned, uten forpliktelse eller minimum; 1,50 € eks. mva. per vert og måned ved årsabonnement (18 € eks. mva. per forpliktet vert og år). Nettverksenheter og skyressurser, volum av logger og sporinger utover det som er inkludert, utvidet oppbevaring, syntetiske kjøringer utover de inkluderte testene og SMS faktureres slik det står på siden Priser.
- **Entreprise**: Pro-prisen, pluss et gebyr på 250 € eks. mva. per måned.
- **Rabatter**: ideelle organisasjoner, utdannings- og forskningsinstitusjoner: −50 % på Pro-verter, mot dokumentasjon, innvilget av S33D. Offentlige myndigheter: Pro-pris.

## 7. Beregning av forbruk

- En vert, enhet eller skyressurs telles for hver time den sender data, over faktureringsperioden, ikke ved toppen.
- Volumet av logger og sporinger er volumet som er mottatt og lagret av Tjenesten, i desimale gigabyte. De inkluderte volumene (10 GB logger og 5 GB sporinger per vert og måned) slås sammen i arbeidsområdet.
- Forbruket i perioden er synlig når som helst i **Innstillinger › Abonnement og fakturering**, med et estimat av fakturaen. Tjenestens registre er avgjørende.

## 8. Bestilling og betaling

Tegning skjer i **Innstillinger › Abonnement og fakturering**. Betalingen behandles av **Stripe**, med kort eller de midlene Stripe tilbyr på betalingssiden; S33D har aldri tilgang til kundens bankopplysninger. Abonnementet Entreprise kan betales med bestilling eller fransk offentlig forvaltningsanvisning.

- **Månedlig**: perioden går fra den 1. til siste dag i måneden (UTC). Forbruket i perioden faktureres ved slutten av den og belastes den registrerte betalingsmåten.
- **Årlig**: det forpliktede antallet verter betales på forhånd for tolv måneder. Verter utover forpliktelsen faktureres hver måned til månedsprisen.
- Fakturaer utstedes av S33D og er tilgjengelige i betalingsportalen (**Betaling og fakturaer**).

Hvis en betaling mislykkes, presenterer Stripe den på nytt. Hvis alle forsøk mislykkes, går arbeidsområdet tilbake til grensene i Découverte inntil betaling; skyldige beløp forblir forfalt til betaling. Enhver forsinket betaling fra en kunde som er et foretak, medfører forsinkelsesgebyr til tre ganger den franske lovfestede renten og det faste inndrivelsesgebyret på 40 € (artikkel L.441-10 i den franske handelsloven, Code de commerce).

## 9. Varighet, bytte av abonnement og oppsigelse

- Det månedlige abonnementet er **uten forpliktelse** og fornyes hver måned.
- Årsabonnementet forplikter det valgte antallet verter i tolv måneder.
- Overgangen fra Pro til Entreprise trer i kraft umiddelbart, og gebyret faktureres forholdsmessig for inneværende måned; tilbakegang fra Entreprise til Pro gir en forholdsmessig kreditt.
- Kunden sier opp når som helst med **Tilbake til Découverte**. Abonnementet avsluttes ved slutten av inneværende periode, eller ved slutten av årsforpliktelsen. Forbruket i perioden forblir skyldig; en periode som er betalt på forhånd, refunderes ikke, bortsett fra etter punkt 10.
- Etter oppsigelsen fortsetter arbeidsområdet i Découverte, med grensene og oppbevaringstidene der.

## 10. Forbrukerens angrerett

En kunde som er forbruker, har fjorten dager fra tegningen av et betalt abonnement til å angre, uten å oppgi grunn, ved å skrive til [contact@s33d.fr](mailto:contact@s33d.fr) (artikkel L.221-18 og følgende i den franske forbrukerloven, Code de la consommation). Ettersom Tjenesten starter ved tegningen etter kundens ønske, betaler kunden ved angrerett beløpet som svarer til Tjenesten som er levert fram til beslutningen ble meddelt (artikkel L.221-25). Beløp som er betalt på forhånd utover dette beløpet, refunderes innen fjorten dager.

## 11. S33Ds forpliktelser

S33D setter inn rimelige midler for å sikre tilgjengeligheten, sikkerheten og fortroligheten til Tjenesten, som S33D driver på sin egen infrastruktur i Frankrike. Tjenesten kan avbrytes for vedlikehold, om mulig utenom arbeidstid. Med mindre noe annet er avtalt i abonnementet Entreprise (support på fransk med garanterte responstider, på vilkårene som er avtalt med kunden), har S33D en innsatsforpliktelse.

Forklaringer, etteranalyser og handlinger som foreslås av kunstig intelligens, er beslutningsstøtte: de kan være ufullstendige eller unøyaktige og må kontrolleres. Ingen handling kjøres uten en brukers godkjenning og tillatelse fra konfigurasjonen til den aktuelle agenten.

## 12. Kundens forpliktelser

Kunden:

- installerer bare agenter og kobler bare til koblinger på systemer og kontoer som kunden har rett til å overvåke;
- velger dataene den sender, og har de rettighetene som trengs for å behandle dem; den bruker filtrerings- og maskeringsverktøyene for å holde utenfor det den ikke ønsker å overlate til Tjenesten;
- bruker ikke Tjenesten til å sondere eller angripe tredjeparts systemer, eller til noen ulovlig bruk;
- bruker funksjoner som er varslet som ubegrensede på en rimelig måte; en klart unormal bruk (for eksempel automatisert til formål som ikke har noe med overvåking å gjøre) kan begrenses etter at kunden er underrettet;
- holder faktureringsopplysningene sine korrekte.

S33D kan suspendere et arbeidsområde hvis bruk setter Tjenesten eller tredjeparter i fare, etter å ha underrettet eieren unntatt i en nødssituasjon.

## 13. Kundens data

Kunden forblir eier av dataene sine. S33D bruker dem bare til å levere Tjenesten og verken selger dem eller bruker dem til andre formål. For personopplysningene som finnes i overvåkingsdata, opptrer S33D som **databehandler** for kunden, i henhold til artikkel 28 i GDPR:

- S33D behandler disse dataene bare etter kundens instruks, uttrykt gjennom konfigurasjonen og bruken av Tjenesten;
- personene som har tilgang til dem, er bundet av taushetsplikt;
- S33D gjennomfører sikkerhetstiltakene som er beskrevet i [dokumentasjonen](/nb/docs/security/);
- S33D bruker en annen databehandler bare på vilkårene i [personvernerklæringen](/nb/privacy/), som oppgir dem;
- S33D hjelper kunden med å besvare henvendelser fra de registrerte og med å oppfylle sine sikkerhetsforpliktelser;
- S33D underretter kunden om ethvert brudd på personopplysningssikkerheten som gjelder kunden, uten ugrunnet opphold etter å ha fått kjennskap til det;
- ved opphør av Tjenesten slettes dataene når oppbevaringstidene utløper; kunden kan be om tidligere sletting;
- S33D gjør tilgjengelig den informasjonen som trengs for å påvise at disse forpliktelsene er oppfylt.

Abonnementet Entreprise omfatter en signert databehandleravtale (DPA) som beskriver disse forpliktelsene nærmere. S33Ds behandling av personopplysninger som behandlingsansvarlig er beskrevet i [personvernerklæringen](/nb/privacy/).

## 14. Ansvar

S33D er ikke ansvarlig for indirekte tap (tapt omsetning, tapte kunder eller data som ikke er sikkerhetskopiert andre steder), og heller ikke for følgene av en alarm som ikke er sendt eller av en handling som kunden har godkjent. Overfor en kunde som er et foretak er S33Ds samlede ansvar etter Tjenesten begrenset til beløpene kunden har betalt for Tjenesten i løpet av de tolv månedene før den utløsende hendelsen. Disse begrensningene gjelder ikke ved grov uaktsomhet eller forsett, ved personskade, eller overfor en forbruker utover det loven tillater.

## 15. Immaterielle rettigheter

Programvaren HYPHA distribueres under lisensene AGPL v3 (server og grensesnitt) og Apache 2.0 (agent). Varemerkene HYPHA og S33D, tekstene og de visuelle elementene på nettstedet forblir S33Ds eiendom.

## 16. Klager og mekling

Enhver klage skal først sendes til [contact@s33d.fr](mailto:contact@s33d.fr). I samsvar med artikkel L.612-1 i den franske forbrukerloven kan en kunde som er forbruker deretter kostnadsfritt bringe saken inn for forbrukermegleren som S33D har utpekt, og hvis opplysninger står i salgsvilkårene på [www.s33d.fr](https://www.s33d.fr/cgv), innen ett år etter den skriftlige klagen.

## 17. Endringer i Vilkårene og prisene

S33D kan endre Vilkårene og prisene. Enhver ugunstig endring varsles med e-post til eieren av arbeidsområdet minst tretti dager før den trer i kraft; kunden kan si opp før denne datoen uten andre kostnader enn forbruket som allerede er påløpt. Pågående årsforpliktelser beholder prisen sin til de utløper.

## 18. Force majeure

Ingen av partene er ansvarlig for en svikt som skyldes en force majeure-hendelse i henhold til artikkel 1218 i den franske sivilloven (Code civil).

## 19. Gjeldende rett og verneting

Vilkårene reguleres av fransk rett. Hvis en minnelig avtale uteblir, og eventuelt etter henvisning til megleren, hører enhver tvist med en kunde som er et foretak, under den eksklusive jurisdiksjonen til **handelsretten i Douai** (Tribunal de commerce de Douai). En kunde som er forbruker, kan bringe saken inn for retten på sitt bosted eller for retten som loven fastsetter.
