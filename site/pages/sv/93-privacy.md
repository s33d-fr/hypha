---
id: privacy
kind: page
path: /sv/privacy/
title: HYPHA:s integritetspolicy
updated: 2026-12-04
description: "Hur S33D behandlar personuppgifter i tjänsten HYPHA: konto- och faktureringsdata, kunders övervakningsdata, lagringstider, biträden, hosting i Frankrike, de registrerades rättigheter."
lead: HYPHA hostas av S33D på den egna infrastrukturen, i Frankrike. Den här sidan anger vilka data vi behandlar, varför, hur länge, med vem och hur du utövar dina rättigheter. Version från den 4 december 2026. Denna svenska översättning tillhandahålls för information; den franska versionen har företräde.
---

> Denna översättning är avsedd som information. Endast den franska versionen är juridiskt bindande.

## 1. Vem som behandlar dina data

**S33D**, en fransk SARL med ett aktiekapital på 1 000 €, handels- och bolagsregistret i Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Frankrike. Kontakt för alla frågor om dina data: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D agerar i två egenskaper:

| Data | S33D:s roll |
|---|---|
| Konton, medlemmar, fakturering, support, säkerhet och mätning av webbplatsen och gränssnittet | **personuppgiftsansvarig** |
| Övervakningsdata som kunder skickar (mätvärden, loggar, spårningar, inventering, händelser) | **personuppgiftsbiträde** åt kunden, som är personuppgiftsansvarig |

Vid egen drift (planen Libre) tar S33D inte emot några data: allt stannar på kundens server.

## 2. Data för vilka S33D är personuppgiftsansvarig

| Data | Ändamål | Rättslig grund | Lagringstid |
|---|---|---|---|
| Konto: identifierare, e-postadress, namn, datum för senaste inloggning | skapa och säkra åtkomst, koppla till miljöer | fullgörande av avtal | så länge kontot finns; radering på begäran, eller inom 25 timmar efter att du raderat ditt S33D-konto |
| Miljöer: medlemskap, roll, inbjudningar | hantera rättigheter inom en miljö | fullgörande av avtal | så länge miljön finns; ditt medlemskap upphör med ditt konto |
| Session: cookien `__Host-hypha_session`, IP-adress och webbläsare för sessionen | hålla dig inloggad | fullgörande av avtal | 7 dagar |
| Granskningslogg: upphovsperson, åtgärd, objekt, datum, IP-adress, webbläsare | säkerhet, bevis för ändringar | berättigat intresse | 13 månader; när du raderar ditt konto förlorar dina poster ditt namn, din IP-adress och din webbläsare |
| Fakturering: företagsnamn, e-postadress för fakturor, land, momsnummer, prenumeration, användning, fakturor | fakturera betalda planer | fullgörande av avtal, rättslig förpliktelse | 10 år för bokföringshandlingar |
| Kontakter med supporten | besvara förfrågningar | fullgörande av avtal, berättigat intresse | 3 år efter den senaste kontakten |
| Tekniska serverloggar: IP-adress, datum, begärd sida, webbläsare | säkerhet och tjänstens korrekta funktion | berättigat intresse, rättslig förpliktelse | högst 1 år |
| Mätning av gränssnittet: sidvisningar, laddningstider, JavaScript-fel, utan adressparametrar | åtgärda långsamhet och fel i gränssnittet | berättigat intresse | 30 dagar |

S33D-kontot används för att logga in på flera S33D-tjänster. Om du väljer att logga in med Google, Microsoft, Apple, Facebook eller GitHub får S33D bara din identifierare, verifierade e-postadress och ditt namn från den leverantören; det har aldrig tillgång till ditt lösenord.

S33D säljer inga data och använder dem inte för reklam.

## 3. Övervakningsdata

De data som kunden skickar till Tjänsten kan innehålla personuppgifter: användarnamn eller IP-adresser i loggar, e-postadresser, maskinnamn, attribut i spårningar, adresser till sidor som visats av besökarna på en webbplats som följs med RUM. För dessa data gäller:

- **kunden är personuppgiftsansvarig**: kunden väljer vad som skickas, informerar de berörda personerna och besvarar deras begäranden;
- **S33D är personuppgiftsbiträde**: det behandlar dessa data bara för att tillhandahålla Tjänsten, enligt kundens konfiguration, enligt avsnitt 13 i [försäljningsvillkoren](/sv/terms/); planen Entreprise omfattar ett undertecknat personuppgiftsbiträdesavtal;
- förklaringar och efteranalyser skrivs av S33D:s AI-modell, på dess egna servrar i Frankrike. Data som skickas till modellen går inte till någon AI-leverantör och används inte för att träna en modell;
- kunden har verktyg för att begränsa det som skickas: maskering vid ankomst (regeln `secrets` på som standard; kort, IBAN, e-postadresser, telefonnummer, publika IP-adresser, personnummer efter val), uteslutningsfilter, rader som agenten släpper före varje utskick.

### Lagringstider

Visningstiden beror på planen; data raderas sedan när den regelbundna rensningen av databasen körs, angiven i sista kolumnen.

| Data | Découverte | Pro och Entreprise | Raderas senast |
|---|---|---|---|
| Loggar och spårningar | 3 dagar | 15 dagar; 30 eller 90 dagar med tillvalet förlängd lagringstid | 16 dagar efter mottagandet; med tillvalet 31 eller 91 dagar |
| Mätvärden i full upplösning | 1 dag | 15 dagar | 16 dagar |
| Mätvärden per 5 minuter | 30 dagar | 92 dagar | 93 dagar |
| Mätvärden per timme | visas inte | 15 månader | 16 månader |
| Databasfrågor (DBM) | 15 dagar | 15 dagar | 16 dagar |
| RUM-händelser för övervakade webbplatser | 30 dagar | 30 dagar | 31 dagar |
| Processer, nätverksanslutningar, containrar | 3 dagar | 3 dagar | 4 dagar |
| Kontrollresultat | 30 dagar | 30 dagar | 31 dagar |
| Resultat av syntetiska tester | 92 dagar | 92 dagar | 93 dagar |
| Händelser och tillståndsändringar för larm | 13 månader | 13 månader | 14 månader |
| Hårdvaru- och mjukvaruinventering | senaste rapporten för varje värd | senaste rapporten för varje värd | när värden eller miljön tas bort |

Miljöns inställningar (övervakare, instrumentpaneler, kanaler, incidenter) sparas så länge miljön finns. På ägarens begäran raderas miljön och dess data utan att vänta på dessa tidsfrister, med förbehåll för faktureringshandlingar.

När du raderar ditt S33D-konto raderar HYPHA under normala förhållanden inom 25 timmar ditt konto och varje miljö där du var den enda medlemmen, med dess data. En delad miljö stannar hos de andra medlemmarna: om du var dess enda ägare blir den administratör som funnits längst ägare; API-nycklarna du skapat raderas och din adress ersätts med en neutral markering i incidenterna och granskningsloggen. Aviseringskanalerna förblir som miljön har ställt in dem. Faktureringsunderlag sparas i 10 år, utan företagsnamn, faktura-e-post eller momsregistreringsnummer.

## 4. Mottagare och biträden

Data är bara åtkomliga för den S33D-personal som behöver dem för Tjänsten, och för miljöns medlemmar enligt deras roll. S33D anlitar följande biträden:

| Biträde | Roll | Data | Plats |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | betalning och fakturering av betalda planer | faktureringsidentitet, e-postadress, land, momsnummer, betalningssätt (angivet hos Stripe), belopp | Irland; möjliga överföringar till USA, täckta av Europeiska kommissionens standardavtalsklausuler |
| OVH SAS | hosting av S33D:s två e-postreläservrar | e-postmeddelanden med aviseringar och rapporter (mottagarens adress, larmets innehåll) | Frankrike |

Inget annat biträde tar emot data från Tjänsten: inget verktyg för publikmätning, inget annonsnätverk, ingen AI-leverantör. SMS-aviseringar, som aviserats som kommande, leder till en uppdatering av den här listan innan de öppnas.

De aviseringskanaler som kunden konfigurerar (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhooks) tar emot larm på kundens instruktioner; det är kundens egna leverantörer. På samma sätt läser molnkopplingar de konton som kunden pekar ut, från kundens egna agenter.

S33D kan lämna ut data till myndigheter som begär det inom en rättslig ram.

## 5. Hosting och överföringar

Tjänsten och dess data hostas på S33D:s egen infrastruktur, i Frankrike. De enda möjliga överföringarna utanför Europeiska unionen är Stripes, som beskrivs ovan, och de som kunden utlöser genom att välja en aviseringskanal som ligger utanför unionen.

## 6. Säkerhet

S33D krypterar utbytena (HTTPS), sparar bara fingeravtrycket för API-nycklar, registrerar varje ändring i granskningsloggen, åtskiljer data per miljö och tillämpar de åtgärder som beskrivs på sidan [Säkerhet](/sv/docs/security/). Ingen åtgärd undanröjer all risk: S33D underrättar kunden utan onödigt dröjsmål om varje personuppgiftsincident som rör kunden.

## 7. Cookies och lagring i webbläsaren

| Namn | Typ | Ändamål | Varaktighet |
|---|---|---|---|
| `__Host-hypha_session` (`hypha_session` på en egendriftad server utan HTTPS) | cookie, nödvändig | inloggning i gränssnittet | 7 dagar |
| `__Host-hypha_oidc` (`hypha_oidc` utan HTTPS) | cookie, nödvändig | skydda inloggningen med S33D-kontot | 10 minuter |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | lokal lagring | valt språk, tema, meny och uppdatering | tills du rensar dem |
| `hypha_rum_sid` | sessionslagring | mätning av gränssnittets prestanda | 30 minuters inaktivitet, och stängning av fliken |

Ingen reklam- eller sociala nätverks-cookie. Stripes betalningssida sätter egna cookies, som styrs av Stripes policy.

RUM-skriptet som kunden placerar på sina egna webbplatser sätter ingen cookie; det sparar en sessionsidentifierare i besökarens flik (`sessionStorage`) och tar som standard bort adressparametrar. Kunden informerar sina besökare om den här mätningen.

## 8. Dina rättigheter

Du har rätt till tillgång, rättelse, radering, begränsning, dataportabilitet och invändning, samt rätt att lämna anvisningar om vad som ska hända med dina data efter din död. Skriv till [contact@s33d.fr](mailto:contact@s33d.fr); vi svarar inom en månad. Identitetshandling kan begäras om det råder tvivel om din identitet.

För övervakningsdata, kontakta först kunden som använder HYPHA: kunden är personuppgiftsansvarig. S33D vidarebefordrar varje begäran det får till kunden.

Du kan lämna in ett klagomål till CNIL, den franska dataskyddsmyndigheten (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), eller till myndigheten i ditt eget land.

## 9. Ändringar

Den här policyn kan ändras, särskilt vid nya funktioner. Versionens datum står överst på sidan; viktiga ändringar aviseras med e-post till miljöernas ägare.
