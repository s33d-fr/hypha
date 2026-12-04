---
id: terms
kind: page
path: /sv/terms/
title: HYPHA:s försäljningsvillkor
updated: 2026-11-19
description: "Allmänna försäljningsvillkor för S33D:s hostade tjänst HYPHA: planerna Découverte, Pro och Entreprise, priser, användningsbaserad fakturering, betalning, uppsägning, data, ansvar."
lead: Dessa villkor reglerar användningen av tjänsten HYPHA som hostas av S33D på hypha.s33d.fr. Version från den 19 november 2026. Denna svenska översättning tillhandahålls för information; den franska versionen har företräde.
---

> Denna översättning är avsedd som information. Endast den franska versionen är juridiskt bindande.

## 1. Syfte

Dessa allmänna försäljningsvillkor (”Villkoren”) reglerar tillhandahållandet av övervakningstjänsten **HYPHA**, som hostas av S33D och finns på hypha.s33d.fr (”Tjänsten”), i planerna **Découverte**, **Pro** och **Entreprise**. Att skapa en miljö eller teckna en plan innebär att man godtar de gällande Villkoren.

Planen **Libre** (programvaran som kunden installerar på sina egna servrar) är inte en tjänst som tillhandahålls av S33D: den regleras av programvarulicenserna, AGPL v3 för servern och gränssnittet, Apache 2.0 för agenten, och inte av dessa Villkor.

## 2. Leverantör

Tjänsten tillhandahålls av **S33D**, en fransk SARL med ett aktiekapital på 1 000 €, registrerad i handels- och bolagsregistret i Douai under nummer 131 908 329, EU-momsnummer FR16131908329, med säte på 6 Résidence Beauséjour, 59310 Faumont, Frankrike. Kontakt: [contact@s33d.fr](mailto:contact@s33d.fr). Se den [juridiska informationen](/sv/legal-notice/).

## 3. Kunder

Tjänsten riktar sig till företag, ideella organisationer, utbildnings- och forskningsinstitutioner, lokala myndigheter och privatpersoner. Bestämmelserna som är särskilda för konsumenter (avsnitt 10 och 16) gäller bara en kund som agerar utanför all yrkesverksamhet.

## 4. Konto och miljö

Åtkomst sker via ett S33D-konto. Den första inloggningen skapar en **miljö** i planen Découverte, vars användare är dess **ägare**. Bara ägaren väljer plan och hanterar faktureringen; ägaren ansvarar för de medlemmar som hen bjuder in. Kunden håller sina inloggningsuppgifter och nycklar konfidentiella och återkallar varje komprometterad nyckel.

## 5. Beskrivning av Tjänsten

Tjänsten samlar in, lagrar och visar de övervakningsdata som kunden skickar via sina agenter, kopplingar och program: mätvärden, loggar, spårningar, kontroller, händelser, inventering. Den utvärderar övervakare, skickar aviseringar, skriver förklaringar och efteranalyser med S33D:s modell för artificiell intelligens och kör, efter kundens godkännande, fjärråtgärder som tillåts av konfigurationen för dess agenter. Innehållet i varje plan beskrivs på sidan [Priser](/sv/pricing/) som gäller på teckningsdagen.

Funktioner som på sidan Priser aviseras som ”under förberedelse” eller ”kommer” (SAML-SSO, SMS-aviseringar) är först skyldiga när de görs tillgängliga.

## 6. Priser

Priserna anges i euro **exklusive moms**. Fransk moms enligt gällande sats (20 %) läggs till. En företagskund som är etablerad i en annan medlemsstat i Europeiska unionen och vars momsnummer är validerat faktureras utan moms enligt mekanismen för omvänd skattskyldighet.

- **Découverte**: gratis, utan betalningssätt. Den är begränsad (antal värdar och enheter, daglig volym loggar och spårningar, syntetiska tester, AI-förklaringar, statussidor, lagringstider) enligt vad som anges på sidan Priser. Det som överskrider en begränsning avvisas och rapporteras, faktureras aldrig.
- **Pro**: 2 € exkl. moms per värd och månad, utan bindning eller minimum; 1,50 € exkl. moms per värd och månad vid årsplan (18 € exkl. moms per bunden värd och år). Nätverksenheter och molnresurser, volym loggar och spårningar utöver den inkluderade, förlängd lagringstid, syntetiska körningar utöver de inkluderade testerna och sms faktureras enligt vad som anges på sidan Priser.
- **Entreprise**: Pro-priset, plus en avgift på 250 € exkl. moms per månad.
- **Rabatter**: ideella organisationer, utbildnings- och forskningsinstitutioner: −50 % på Pro-värdar, med underlag, tillämpad av S33D. Lokala myndigheter: Pro-pris.

## 7. Beräkning av användningen

- En värd, enhet eller molnresurs räknas för varje timme under vilken den skickar data, över faktureringsperioden, inte efter topp.
- Volymen loggar och spårningar är den volym som Tjänsten har tagit emot och lagrat, i decimala gigabyte. Inkluderade volymer (10 GB loggar och 5 GB spårningar per värd och månad) poolas över miljön.
- Periodens användning kan när som helst ses i **Inställningar › Plan och fakturering**, med en uppskattning av fakturan. Tjänstens register är utslagsgivande.

## 8. Beställning och betalning

Teckning sker i **Inställningar › Plan och fakturering**. Betalningen hanteras av **Stripe**, med kort eller de medel som Stripe erbjuder på betalningssidan; S33D har aldrig tillgång till kundens bankuppgifter. Planen Entreprise kan betalas med inköpsorder eller fransk offentlig betalningsanvisning (mandat administratif).

- **Månadsvis**: perioden löper från den 1:a till månadens sista dag (UTC). Periodens användning faktureras vid periodens slut och debiteras det registrerade betalningssättet.
- **Årsvis**: det bundna antalet värdar betalas i förskott för tolv månader. Värdar utöver bindningen faktureras varje månad till månadspriset.
- Fakturor utfärdas av S33D och finns i betalningsportalen (**Betalning och fakturor**).

Om en betalning misslyckas presenterar Stripe den på nytt. Om alla försök misslyckas återgår miljön till begränsningarna i Découverte fram till betalning; förfallna belopp förblir betalningspliktiga. Varje sen betalning från en företagskund medför påföljder motsvarande tre gånger den franska lagstadgade räntan och den fasta ersättningen för indrivningskostnader på 40 € (artikel L.441-10 i den franska Code de commerce).

## 9. Löptid, planbyte och uppsägning

- Månadsplanen är **utan bindning** och förnyas varje månad.
- Årsplanen binder det valda antalet värdar i tolv månader.
- Övergången från Pro till Entreprise gäller omedelbart, och avgiften faktureras proportionellt för den pågående månaden; återgången från Entreprise till Pro ger en proportionell kredit.
- Kunden säger upp när som helst med **Tillbaka till Découverte**. Prenumerationen upphör vid slutet av den pågående perioden eller vid slutet av den årliga bindningen. Periodens användning förblir förfallen till betalning; en period som betalats i förskott återbetalas inte, med förbehåll för avsnitt 10.
- Efter uppsägning fortsätter miljön på Découverte, med dess begränsningar och lagringstider.

## 10. Konsumentens ångerrätt

En konsument har fjorton dagar från teckningen av en betald plan på sig att frånträda avtalet, utan att ange skäl, genom att skriva till [contact@s33d.fr](mailto:contact@s33d.fr) (artikel L.221-18 och följande i den franska Code de la consommation). Eftersom Tjänsten påbörjas vid teckningen på kundens begäran betalar kunden, vid ångerrätt, det belopp som motsvarar den Tjänst som tillhandahållits tills hens beslut meddelades (artikel L.221-25). Belopp som betalats i förskott utöver detta belopp återbetalas inom fjorton dagar.

## 11. S33D:s skyldigheter

S33D vidtar rimliga åtgärder för att säkerställa Tjänstens tillgänglighet, säkerhet och konfidentialitet, som den hostar på sin egen infrastruktur i Frankrike. Tjänsten kan avbrytas för underhåll, om möjligt utanför kontorstid. Om inte annat har avtalats i planen Entreprise (support på franska med garanterade svarstider, enligt de villkor som avtalats med kunden) har S33D en skyldighet att göra sitt bästa.

Förklaringar, efteranalyser och åtgärder som föreslås av artificiell intelligens är beslutsstöd: de kan vara ofullständiga eller felaktiga och måste kontrolleras. Ingen åtgärd körs utan en användares godkännande och tillstånd från konfigurationen för den berörda agenten.

## 12. Kundens skyldigheter

Kunden:

- installerar bara agenter och ansluter bara kopplingar på system och konton som kunden har rätt att övervaka;
- väljer de data som skickas och innehar de rättigheter som krävs för att behandla dem; kunden använder filtrerings- och maskeringsverktygen för att hålla borta det som kunden inte vill anförtro åt Tjänsten;
- använder inte Tjänsten för att sondera eller angripa tredje parts system, eller för någon olaglig användning;
- gör rimlig användning av funktioner som aviserats som obegränsade; en tydligt onormal användning (till exempel automatiserad för ändamål som inte har med övervakning att göra) kan begränsas efter att kunden har informerats;
- håller sina faktureringsuppgifter korrekta.

S33D kan stänga av en miljö vars användning äventyrar Tjänsten eller tredje part, efter att ägaren har informerats utom i en nödsituation.

## 13. Kundens data

Kunden förblir ägare till sina data. S33D använder dem bara för att tillhandahålla Tjänsten och varken säljer dem eller använder dem för andra ändamål. För de personuppgifter som finns i övervakningsdata agerar S33D som **personuppgiftsbiträde** för kunden, i den mening som avses i artikel 28 i GDPR:

- det behandlar dessa data bara på kundens instruktioner, uttryckta genom kundens konfiguration och användning av Tjänsten;
- de personer som har åtkomst till dem är bundna av tystnadsplikt;
- det genomför de säkerhetsåtgärder som beskrivs i [dokumentationen](/sv/docs/security/);
- det anlitar ett annat biträde bara på de villkor som anges i [integritetspolicyn](/sv/privacy/), som förtecknar dem;
- det hjälper kunden att besvara de registrerades begäranden och att uppfylla sina säkerhetsskyldigheter;
- det underrättar kunden utan onödigt dröjsmål om varje personuppgiftsincident som rör kunden efter att ha fått kännedom om den;
- vid Tjänstens slut raderas data när lagringstiderna löper ut; kunden kan begära tidigare radering;
- det tillhandahåller den information som krävs för att visa att dessa skyldigheter efterlevs.

Planen Entreprise omfattar ett undertecknat personuppgiftsbiträdesavtal (DPA) som specificerar dessa åtaganden. S33D:s behandling av personuppgifter som personuppgiftsansvarig beskrivs i [integritetspolicyn](/sv/privacy/).

## 14. Ansvar

S33D ansvarar inte för indirekta skador (förlust av intäkter, kunder eller data som inte har säkerhetskopierats på annat håll), inte heller för följderna av ett larm som inte utfärdats eller av en åtgärd som godkänts av kunden. Gentemot en företagskund är S33D:s sammanlagda ansvar enligt Tjänsten begränsat till de belopp som kunden har betalat för Tjänsten under de tolv månader som föregick den utlösande händelsen. Dessa begränsningar gäller inte vid grov vårdslöshet eller uppsåt, vid personskada, och inte heller gentemot en konsument utöver vad lagen tillåter.

## 15. Immateriella rättigheter

Programvaran HYPHA distribueras under licenserna AGPL v3 (server och gränssnitt) och Apache 2.0 (agent). Varumärkena HYPHA och S33D samt webbplatsens texter och bilder förblir S33D:s egendom.

## 16. Klagomål och medling

Varje klagomål ska först skickas till [contact@s33d.fr](mailto:contact@s33d.fr). I enlighet med artikel L.612-1 i den franska Code de la consommation kan en konsument därefter kostnadsfritt vända sig till den konsumentmedlare som S33D har utsett, vars uppgifter anges i försäljningsvillkoren på [www.s33d.fr](https://www.s33d.fr/cgv), inom ett år från sitt skriftliga klagomål.

## 17. Ändring av Villkoren och priserna

S33D kan ändra Villkoren och priserna. Varje ogynnsam ändring aviseras med e-post till miljöns ägare minst trettio dagar innan den träder i kraft; kunden kan säga upp före det datumet utan annan kostnad än den användning som redan uppstått. Pågående årliga bindningar behåller sitt pris tills de upphör.

## 18. Force majeure

Ingen av parterna ansvarar för en underlåtenhet som orsakas av en force majeure-händelse i den mening som avses i artikel 1218 i den franska Code civil.

## 19. Tillämplig lag och domstol

Villkoren regleras av fransk rätt. Om en minnesgod lösning inte nås, och i förekommande fall efter hänskjutande till medlaren, faller varje tvist med en företagskund under den exklusiva behörigheten hos **handelsdomstolen i Douai** (Tribunal de commerce de Douai). En konsument kan vända sig till domstolen på sin hemort eller den domstol som lagen anger.
