---
id: privacy
kind: page
path: /cs/privacy/
title: Zásady ochrany osobních údajů HYPHA
updated: 2026-12-19
description: "Jak S33D zpracovává osobní údaje ve službě HYPHA: údaje o účtu a fakturaci, monitorovací data zákazníků, doby uchovávání, zpracovatelé, hostování ve Francii, práva subjektů údajů."
lead: "HYPHA je hostována společností S33D na její vlastní infrastruktuře ve Francii. Tato stránka říká, jaké údaje zpracováváme, proč, jak dlouho, s kým a jak uplatnit svá práva. Znění ze dne 17. prosince 2026. Tento překlad je poskytován pro pohodlí; rozhodující je francouzská verze."
---

> Tento překlad má informativní povahu. Právně závazná je pouze francouzská verze.

## 1. Kdo zpracovává vaše údaje

**S33D**, francouzská společnost s ručením omezeným (SARL) se základním kapitálem 1 000 €, obchodní rejstřík v Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Francie. Kontakt pro jakýkoli dotaz k vašim údajům: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D jedná ve dvou rolích:

| Údaje | Role S33D |
|---|---|
| Účty, členové, fakturace, podpora, bezpečnost a měření webu a rozhraní | **správce** |
| Monitorovací data odesílaná zákazníky (metriky, záznamy, trasy, inventář, události) | **zpracovatel** pro zákazníka, který je správcem |

Při vlastním hostování (tarif Libre) S33D nepřijímá žádná data: vše zůstává na serveru zákazníka.

## 2. Údaje, u nichž je S33D správcem

| Údaje | Účel | Právní základ | Uchovávání |
|---|---|---|---|
| Účet: identifikátor, e-mailová adresa, jméno, datum posledního přihlášení | vytvoření a zabezpečení přístupu, propojení s prostory | plnění smlouvy | dokud účet existuje; vymazání na žádost, nebo do 25 hodin po smazání vašeho účtu S33D |
| Prostory: členství, role, pozvání | správa práv v rámci prostoru | plnění smlouvy | dokud prostor existuje; vaše členství zaniká s vaším účtem |
| Relace: cookie `__Host-hypha_session`, adresa IP a prohlížeč relace | udržení vašeho přihlášení | plnění smlouvy | 7 dní |
| Relace aplikací pro iOS a Android: přihlašovací token uložený v klíčence (iOS) nebo v šifrovaném úložišti (Android) zařízení, IP adresa a verze aplikace | udržet aplikaci přihlášenou | plnění smlouvy | 90 dní, obnovováno, dokud se aplikace používá; smazáno při odhlášení |
| Oznámení v zařízení: token zařízení (aplikace) nebo adresa odběru (prohlížeč), klíče pro šifrování oznámení, jazyk | posílat upozornění, která jste zvolili | plnění smlouvy | dokud jsou oznámení zapnutá; smazáno, jakmile Apple, Google nebo vydavatel prohlížeče ohlásí, že zařízení zaniklo |
| Protokol auditu: autor, akce, objekt, datum, adresa IP, prohlížeč | bezpečnost, důkaz o změnách | oprávněný zájem | 13 měsíců; po smazání účtu vaše záznamy ztratí vaše jméno, adresu IP a prohlížeč |
| Fakturace: název firmy, e-mail pro fakturaci, země, číslo DPH, předplatné, spotřeba, faktury | fakturace placených tarifů | plnění smlouvy, zákonná povinnost | 10 let pro účetní doklady |
| Komunikace s podporou | vyřizování žádostí | plnění smlouvy, oprávněný zájem | 3 roky po poslední komunikaci |
| Technické záznamy serveru: adresa IP, datum, požadovaná stránka, prohlížeč | bezpečnost a řádné fungování služby | oprávněný zájem, zákonná povinnost | nejvýše 1 rok |
| Měření rozhraní: zobrazení stránek, doby načítání, chyby JavaScriptu, bez parametrů adresy | oprava pomalosti a chyb v rozhraní | oprávněný zájem | 30 dní |
| Měření aplikace pro iOS a Android, po vašem souhlasu: otevřené obrazovky, gesta, chyby a pády, volání na hypha.s33d.fr (adresa bez parametrů, stav, doba trvání), číslo vašeho účtu, model zařízení a verze systému | oprava problémů aplikace | souhlas, který můžete kdykoli odvolat v Nastavení aplikace | 30 dní |

Účet S33D slouží k přihlášení do několika služeb S33D. Pokud se přihlásíte přes Google, Microsoft, Apple, Facebook nebo GitHub, S33D od tohoto poskytovatele získá jen váš identifikátor, ověřenou e-mailovou adresu a jméno; k vašemu heslu nemá nikdy přístup.

S33D data neprodává a nepoužívá je k reklamě.

## 3. Monitorovací data

Data, která zákazník odesílá Službě, mohou obsahovat osobní údaje: uživatelská jména nebo adresy IP v záznamech, e-mailové adresy, názvy strojů, atributy tras, adresy stránek zobrazených návštěvníky webu sledovaného pomocí RUM. U těchto dat:

- **zákazník je správcem**: volí, co odesílá, informuje dotčené osoby a vyřizuje jejich žádosti;
- **S33D je zpracovatel**: tato data zpracovává jen k poskytování Služby, podle konfigurace zákazníka, na základě článku 13 [všeobecných obchodních podmínek](/cs/terms/); tarif Entreprise zahrnuje podepsanou smlouvu o zpracování osobních údajů;
- vysvětlení a postmortemy píše model AI od S33D na jejích vlastních serverech ve Francii. Data odeslaná modelu nejdou žádnému poskytovateli AI a nepoužívají se k trénování modelu;
- zákazník má nástroje k omezení toho, co odesílá: maskování při příchodu (pravidlo `secrets` je ve výchozím stavu zapnuté; karty, IBAN, e-maily, telefonní čísla, veřejné adresy IP, rodná čísla podle volby), vylučovací filtry, řádky zahozené agentem před jakýmkoli odesláním.

### Doby uchovávání

Doba zobrazení závisí na tarifu; data se poté vymažou při pravidelném čištění databáze, uvedeném v posledním sloupci.

| Údaje | Découverte | Pro a Entreprise | Vymazáno nejpozději |
|---|---|---|---|
| Záznamy a trasy | 3 dny | 15 dní; 30 nebo 90 dní s volbou prodlouženého uchovávání | 16 dní po přijetí; s volbou 31 nebo 91 dní |
| Metriky v plném rozlišení | 1 den | 15 dní | 16 dní |
| Metriky 5 minut | 30 dní | 92 dní | 93 dní |
| Metriky jedné hodiny | nezobrazují se | 15 měsíců | 16 měsíců |
| Databázové dotazy (DBM) | 15 dní | 15 dní | 16 dní |
| Události RUM sledovaných webů | 30 dní | 30 dní | 31 dní |
| Relace uživatelů sledovaných webů a aplikací | 30 dní po poslední návštěvě | 30 dní po poslední návštěvě | 31 dní po poslední návštěvě |
| Procesy, síťová spojení, kontejnery | 3 dny | 3 dny | 4 dny |
| Výsledky kontrol | 30 dní | 30 dní | 31 dní |
| Výsledky syntetických testů | 92 dní | 92 dní | 93 dní |
| Události a změny stavu výstrah | 13 měsíců | 13 měsíců | 14 měsíců |
| Inventář hardwaru a softwaru | poslední hlášení každého hostitele | poslední hlášení každého hostitele | při smazání hostitele nebo prostoru |

Nastavení prostoru (monitory, řídicí panely, kanály, incidenty) se uchovává, dokud prostor existuje. Na žádost vlastníka se prostor a jeho data vymažou, aniž by se čekalo na tyto lhůty, s výhradou fakturačních dokladů.

Když smažete svůj účet S33D, HYPHA za běžných podmínek do 25 hodin vymaže váš účet a každý prostor, jehož jste byli jediným členem, včetně jeho dat. Sdílený prostor zůstává ostatním členům: pokud jste byli jeho jediným vlastníkem, vlastníkem se stane nejdéle působící správce; klíče API, které jste vytvořili, se smažou a vaše adresa se v incidentech a v protokolu auditu nahradí neutrálním označením. Kanály oznámení zůstanou tak, jak je prostor nastavil. Fakturační doklady se uchovávají 10 let, bez obchodní firmy, fakturačního e-mailu a DIČ.

## 4. Příjemci a zpracovatelé

Data jsou přístupná jen zaměstnancům S33D, kteří je pro Službu potřebují, a členům prostoru podle jejich role. S33D využívá tyto zpracovatele:

| Zpracovatel | Úloha | Údaje | Umístění |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | platba a fakturace placených tarifů | fakturační identita, e-mail, země, číslo DPH, platební metoda (zadaná u Stripe), částky | Irsko; možné předávání do Spojených států, kryté standardními smluvními doložkami Evropské komise |
| OVH SAS | hostování dvou poštovních přenosových serverů S33D | e-maily s oznámeními a sestavami (adresa příjemce, obsah výstrahy) | Francie |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) a vydavatel prohlížeče (Google, Mozilla, Apple, Microsoft) | doručování oznámení do iPhonu, iPadu, telefonu s Androidem nebo prohlížeče | token zařízení a end-to-end šifrované oznámení, které nemohou přečíst; na iPhonu a iPadu se zobrazí obecný text („Nové oznámení. Otevřete HYPHA a přečtěte si ho.“), pokud jej zařízení nedokáže dešifrovat | Spojené státy; předávání kryté standardními smluvními doložkami Evropské komise |

Žádný jiný zpracovatel nepřijímá data ze Služby: žádný nástroj měření návštěvnosti, žádná reklamní síť, žádný poskytovatel AI. Oznámení SMS, oznámená jako připravovaná, povedou před svým otevřením k aktualizaci tohoto seznamu.

Kanály oznámení, které zákazník nastaví (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhooky), a jeho nástroje pro správu tiketů (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) přijímají výstrahy, a pokud si to přeje, i jeho nahlášené incidenty a údržby, na pokyn zákazníka; jsou to vlastní poskytovatelé zákazníka. HYPHA v těchto nástrojích pro správu tiketů také znovu načítá stav a přiřazenou osobu tiketů, které otevřel. Stejně tak cloudové konektory čtou účty, které zákazník určí, ze svých vlastních agentů.

S33D může zpřístupnit data orgánům, které o ně žádají v zákonném rámci.

## 5. Hostování a předávání

Služba a její data jsou hostovány na vlastní infrastruktuře S33D ve Francii. Jediná možná předávání mimo Evropskou unii jsou předávání společnosti Stripe, popsaná výše, a ta, která zákazník vyvolá volbou kanálu oznámení umístěného mimo Unii.

## 6. Bezpečnost

S33D šifruje komunikaci (HTTPS), uchovává jen otisk klíčů API, zapisuje každou změnu do protokolu auditu, odděluje data podle prostorů a uplatňuje opatření popsaná na stránce [Bezpečnost](/cs/docs/security/). Žádné opatření neodstraní veškeré riziko: S33D informuje zákazníka o každém porušení zabezpečení osobních údajů, které se ho týká, bez zbytečného odkladu.

## 7. Cookies a úložiště prohlížeče

| Název | Typ | Účel | Doba |
|---|---|---|---|
| `__Host-hypha_session` (`hypha_session` na vlastním serveru bez HTTPS) | cookie, nezbytné | přihlášení do rozhraní | 7 dní |
| `__Host-hypha_oidc` (`hypha_oidc` bez HTTPS) | cookie, nezbytné | ochrana přihlášení účtem S33D | 10 minut |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | místní úložiště | zvolený jazyk, motiv, nabídka a obnovování | dokud je nesmažete |
| `hypha_rum_sid` | úložiště relace | měření výkonu rozhraní | 30 minut nečinnosti a zavření karty |
| `hypha_sid` | cookie, měření návštěvnosti (po vašem souhlasu) | propojení stránek rozhraní, které si prohlížíte, s požadavky přijatými serverem | 30 minut nečinnosti |

Žádné reklamní cookie ani cookie sociálních sítí. Platební stránka Stripe nastavuje vlastní cookies, která se řídí zásadami Stripe.

Skript RUM, který zákazník umístí na své vlastní weby, nastavuje cookie `hypha_sid`: náhodně vygenerovaný identifikátor relace, mazaný po 30 minutách nečinnosti, který znovu nacházejí přístupové záznamy serveru zákazníka (volba `data-cookie="false"` toto cookie vypne). Zaznamenává zobrazené stránky, kliknutí (název prvku, nikdy zadanou hodnotu) a síťová volání (adresa bez parametrů, stav, doba trvání) a ve výchozím stavu odstraňuje parametry adresy. SDK pro Android a iOS zaznamenávají stejná data v aplikacích zákazníka. Relace rekonstruované z přístupových záznamů nikdy neuchovávají hodnotu cookie: pouze otisk vypočtený pomocí tajemství vlastního danému prostoru. Zákazník své návštěvníky o tomto měření informuje a tam, kde to zákon vyžaduje, získává jejich souhlas. Když zákazník odesílá protokoly přístupu svých serverů, stránka návštěvnosti počítá i návštěvy jeho webů a jejich původ: otisk adresy a prohlížeče, vypočtený se stejným tajemstvím, k tomu slouží nejvýše čtyři dny, pak zůstávají jen denní čísla. S33D takto počítá i návštěvy hypha.s33d.fr.

## 8. Vaše práva

Máte právo na přístup, opravu, výmaz, omezení zpracování a přenositelnost, právo vznést námitku a právo stanovit pokyny k osudu svých údajů po své smrti. Napište na [contact@s33d.fr](mailto:contact@s33d.fr); odpovíme do jednoho měsíce. V případě pochybností o vaší totožnosti může být požadován doklad totožnosti.

U monitorovacích dat se nejprve obraťte na zákazníka, který HYPHA používá: je správcem. S33D každou žádost, kterou obdrží, předá zákazníkovi.

Můžete podat stížnost u úřadu CNIL, francouzského úřadu pro ochranu osobních údajů (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), nebo u úřadu své země.

### Smazání účtu

Váš účet HYPHA je váš účet S33D. Smažete jej v prohlížeči nebo v aplikaci HYPHA (Nastavení, „Smazat můj účet“):

1. otevřete [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) a přihlaste se;
2. potvrďte smazání.

Do 25 hodin HYPHA smaže váš účet, vaše relace v prohlížeči a v aplikacích, vaše zařízení registrovaná pro oznámení, vaše klíče API a každý prostor, jehož jste byli jediným členem, včetně jeho dat. Zůstávají účetní doklady, 10 let, bez obchodní firmy, fakturačního e-mailu a DIČ, a řádky auditního protokolu, nejvýše 13 měsíců, bez vašeho jména, IP adresy a prohlížeče. Chcete-li smazat část svých údajů bez smazání účtu, napište na [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Změny

Tyto zásady se mohou měnit, zejména s novými funkcemi. Datum znění je v horní části stránky; důležité změny se vlastníkům prostorů oznamují e-mailem.
