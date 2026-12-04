---
id: terms
kind: page
path: /cs/terms/
title: Všeobecné obchodní podmínky HYPHA
updated: 2026-11-19
description: "Všeobecné obchodní podmínky hostované služby HYPHA společnosti S33D: tarify Découverte, Pro a Entreprise, ceny, fakturace podle spotřeby, platba, zrušení, data, odpovědnost."
lead: "Tyto podmínky upravují používání služby HYPHA hostované společností S33D na hypha.s33d.fr. Znění ze dne 19. listopadu 2026. Tento překlad je poskytován pro pohodlí; rozhodující je francouzská verze."
---

> Tento překlad má informativní povahu. Právně závazná je pouze francouzská verze.

## 1. Předmět

Tyto všeobecné obchodní podmínky („Podmínky“) upravují poskytování monitorovací služby **HYPHA** hostované společností S33D a dostupné na hypha.s33d.fr („Služba“) v tarifech **Découverte**, **Pro** a **Entreprise**. Vytvoření prostoru nebo předplatné tarifu znamená přijetí platných Podmínek.

Tarif **Libre** (software instalovaný zákazníkem na vlastních serverech) není službou poskytovanou společností S33D: řídí se licencemi softwaru, AGPL v3 pro server a rozhraní, Apache 2.0 pro agenta, a nikoli těmito Podmínkami.

## 2. Poskytovatel

Službu poskytuje společnost **S33D**, francouzská společnost s ručením omezeným (SARL) se základním kapitálem 1 000 €, zapsaná v obchodním rejstříku v Douai pod číslem 131 908 329, identifikační číslo DPH v EU FR16131908329, se sídlem 6 Résidence Beauséjour, 59310 Faumont, Francie. Kontakt: [contact@s33d.fr](mailto:contact@s33d.fr). Viz [právní upozornění](/cs/legal-notice/).

## 3. Zákazníci

Služba je určena firmám, neziskovým organizacím, vzdělávacím a výzkumným institucím, místním samosprávám a fyzickým osobám. Ustanovení specifická pro spotřebitele (články 10 a 16) se použijí jen na zákazníka jednajícího mimo jakoukoli profesní činnost.

## 4. Účet a prostor

Přístup je přes účet S33D. První přihlášení vytvoří **prostor** v tarifu Découverte, jehož uživatel je jeho **vlastníkem**. Tarif volí a fakturaci spravuje jen vlastník; vlastník odpovídá za členy, které pozve. Zákazník uchovává své přihlašovací údaje a klíče v tajnosti a zruší každý ohrožený klíč.

## 5. Popis služby

Služba shromažďuje, ukládá a zobrazuje monitorovací data, která zákazník odesílá prostřednictvím svých agentů, konektorů a aplikací: metriky, záznamy, trasy, kontroly, události, inventář. Vyhodnocuje monitory, odesílá oznámení, píše vysvětlení a postmortemy pomocí modelu umělé inteligence S33D a po schválení zákazníkem provádí vzdálené akce povolené konfigurací jeho agentů. Obsah každého tarifu je popsán na stránce [Ceník](/cs/pricing/) platné ke dni předplatného.

Funkce oznámené na stránce Ceník jako „připravuje se“ (SAML SSO, oznámení SMS) zákazník na ně má nárok až po jejich zpřístupnění.

## 6. Ceny

Ceny jsou uvedeny v eurech **bez DPH**. Připočítává se francouzská DPH v příslušné sazbě (20 %). Zákazníkovi, který je firmou usazenou v jiném členském státě Evropské unie a jehož číslo DPH je ověřeno, se fakturuje bez DPH v režimu přenesení daňové povinnosti.

- **Découverte**: zdarma, bez platební metody. Je omezen (počet hostitelů a zařízení, denní objem záznamů a tras, syntetické testy, vysvětlení AI, stavové stránky, doby uchovávání) tak, jak je uvedeno na stránce Ceník. To, co limit přesahuje, se odmítne a oznámí, nikdy se neúčtuje.
- **Pro**: 2 € bez DPH za hostitele a měsíc, bez závazku a minima; 1,50 € bez DPH za hostitele a měsíc při ročním tarifu (18 € bez DPH za hostitele se závazkem a rok). Síťová zařízení a cloudové zdroje, objem záznamů a tras nad rámec zahrnutého, prodloužené uchovávání, syntetická spuštění nad rámec zahrnutých testů a SMS se účtují tak, jak je uvedeno na stránce Ceník.
- **Entreprise**: cena Pro plus poplatek 250 € bez DPH měsíčně.
- **Slevy**: neziskové organizace, vzdělávací a výzkumné instituce: −50 % na hostitele Pro, s doklady, uplatňuje S33D. Místní samosprávy: cena Pro.

## 7. Výpočet spotřeby

- Hostitel, zařízení nebo cloudový zdroj se počítá za každou hodinu, během níž odesílá data, za fakturační období, nikoli podle špičky.
- Objem záznamů a tras je objem přijatý a uložený Službou, v desetinných gigabajtech. Zahrnuté objemy (10 GB záznamů a 5 GB tras na hostitele a měsíc) jsou sdruženy napříč prostorem.
- Spotřeba období je kdykoli viditelná v **Nastavení › Tarif a fakturace**, s odhadem faktury. Rozhodující jsou záznamy Služby.

## 8. Objednávka a platba

Předplatné se uzavírá v **Nastavení › Tarif a fakturace**. Platbu zpracovává **Stripe**, kartou nebo prostředky, které Stripe na platební stránce nabízí; S33D nikdy nemá přístup k bankovním údajům zákazníka. Tarif Entreprise lze platit objednávkou nebo francouzským správním příkazem k úhradě (mandat administratif).

- **Měsíčně**: období trvá od 1. do posledního dne měsíce (UTC). Spotřeba období se fakturuje na jeho konci a strhává se z registrované platební metody.
- **Ročně**: závazný počet hostitelů se platí předem na dvanáct měsíců. Hostitelé nad závazek se každý měsíc fakturují měsíční cenou.
- Faktury vystavuje S33D a jsou dostupné na platebním portálu (**Platba a faktury**).

Pokud platba selže, Stripe ji předloží znovu. Pokud selžou všechny pokusy, prostor se až do zaplacení vrátí k limitům tarifu Découverte; dlužné částky zůstávají splatné. Každé zpoždění platby zákazníka, který je firmou, vyvolává sankce ve výši trojnásobku francouzské zákonné úrokové sazby a paušální náhradu nákladů na vymáhání ve výši 40 € (článek L.441-10 francouzského obchodního zákoníku).

## 9. Doba trvání, změny tarifu a zrušení

- Měsíční tarif je **bez závazku** a každý měsíc se obnovuje.
- Roční tarif zavazuje zvolený počet hostitelů na dvanáct měsíců.
- Přechod z Pro na Entreprise nabývá účinnosti okamžitě, poplatek se fakturuje poměrně za aktuální měsíc; návrat z Entreprise na Pro přináší poměrný dobropis.
- Zákazník může kdykoli zrušit pomocí **Zpět na Découverte**. Předplatné skončí na konci aktuálního období nebo na konci ročního závazku. Spotřeba období zůstává splatná; předem zaplacené období se nevrací, s výjimkou podle článku 10.
- Po zrušení prostor pokračuje v tarifu Découverte, s jeho limity a dobami uchovávání.

## 10. Právo spotřebitele na odstoupení od smlouvy

Zákazník, který je spotřebitelem, má čtrnáct dní od předplatného placeného tarifu na to, aby bez udání důvodu odstoupil od smlouvy písemně na [contact@s33d.fr](mailto:contact@s33d.fr) (články L.221-18 a násl. francouzského spotřebitelského zákoníku). Protože Služba začíná poskytováním při předplatném na žádost zákazníka, zákazník při odstoupení zaplatí částku odpovídající Službě poskytnuté do okamžiku, kdy své rozhodnutí sdělil (článek L.221-25). Částky zaplacené předem nad tuto částku se vracejí do čtrnácti dnů.

## 11. Závazky S33D

S33D vynakládá přiměřené prostředky k zajištění dostupnosti, bezpečnosti a důvěrnosti Služby, kterou hostuje na vlastní infrastruktuře ve Francii. Služba může být přerušena kvůli údržbě, pokud možno mimo pracovní dobu. Pokud se v tarifu Entreprise nedohodne jinak (podpora ve francouzštině s garantovanými dobami odezvy za podmínek dohodnutých se zákazníkem), má S33D závazek péče, nikoli výsledku.

Vysvětlení, postmortemy a akce navržené umělou inteligencí jsou pomůckami k rozhodování: mohou být neúplné nebo nepřesné a je třeba je ověřit. Žádná akce se neprovede bez schválení uživatelem a bez oprávnění daného konfigurací příslušného agenta.

## 12. Závazky zákazníka

Zákazník:

- instaluje agenty a připojuje konektory jen na systémech a účtech, které je oprávněn sledovat;
- volí data, která odesílá, a má práva potřebná k jejich zpracování; k tomu, aby vyloučil to, co Službě svěřit nechce, používá nástroje filtrování a maskování;
- nepoužívá Službu k sondování nebo napadání systémů třetích stran ani k žádnému protiprávnímu užití;
- užívá funkce oznámené jako neomezené přiměřeně; zjevně nenormální užití (například automatizované k účelům nesouvisejícím se sledováním) může být po informování zákazníka omezeno;
- udržuje své fakturační údaje přesné.

S33D může pozastavit prostor, jehož užívání ohrožuje Službu nebo třetí strany, po informování vlastníka, s výjimkou naléhavého případu.

## 13. Data zákazníka

Zákazník zůstává vlastníkem svých dat. S33D je používá jen k poskytování Služby a ani je neprodává, ani je nepoužívá k jiným účelům. Pokud jde o osobní údaje obsažené v monitorovacích datech, jedná S33D pro zákazníka jako **zpracovatel** ve smyslu článku 28 GDPR:

- tyto údaje zpracovává jen na pokyn zákazníka, vyjádřený jeho konfigurací a používáním Služby;
- osoby, které k nim mají přístup, jsou vázány mlčenlivostí;
- provádí bezpečnostní opatření popsaná v [dokumentaci](/cs/docs/security/);
- dalšího zpracovatele využívá jen za podmínek [zásad ochrany osobních údajů](/cs/privacy/), které je uvádějí;
- pomáhá zákazníkovi vyřizovat žádosti subjektů údajů a plnit jeho bezpečnostní povinnosti;
- oznámí zákazníkovi každé porušení zabezpečení osobních údajů, které se ho týká, bez zbytečného odkladu poté, co se o něm dozví;
- po skončení Služby se data vymažou uplynutím dob uchovávání; zákazník může požádat o dřívější vymazání;
- zpřístupňuje informace nezbytné k prokázání souladu s těmito povinnostmi.

Tarif Entreprise zahrnuje podepsanou smlouvu o zpracování osobních údajů (DPA), která tyto závazky podrobně upravuje. Zpracování osobních údajů společností S33D jako správcem je popsáno v [zásadách ochrany osobních údajů](/cs/privacy/).

## 14. Odpovědnost

S33D neodpovídá za nepřímé škody (ušlý příjem, ztrátu zákazníků nebo data nezálohovaná jinde) ani za následky nevydané výstrahy nebo akce schválené zákazníkem. Vůči zákazníkovi, který je firmou, je celková odpovědnost S33D v rámci Služby omezena na částky, které zákazník za Službu zaplatil během dvanácti měsíců předcházejících události, jež odpovědnost vyvolala. Tato omezení se nepoužijí v případě hrubého nebo úmyslného zavinění, při újmě na zdraví, ani vůči spotřebiteli nad rámec toho, co zákon dovoluje.

## 15. Duševní vlastnictví

Software HYPHA se šíří pod licencemi AGPL v3 (server a rozhraní) a Apache 2.0 (agent). Ochranné známky HYPHA a S33D, texty a vizuální prvky webu zůstávají majetkem S33D.

## 16. Stížnosti a mediace

Každou stížnost je třeba nejprve zaslat na [contact@s33d.fr](mailto:contact@s33d.fr). V souladu s článkem L.612-1 francouzského spotřebitelského zákoníku může zákazník, který je spotřebitelem, poté bezplatně věc předložit spotřebitelskému mediátorovi určenému společností S33D, jehož údaje jsou uvedeny ve všeobecných obchodních podmínkách na [www.s33d.fr](https://www.s33d.fr/cgv), a to do jednoho roku od své písemné stížnosti.

## 17. Změny podmínek a cen

S33D může měnit Podmínky a ceny. Každá nepříznivá změna se oznamuje e-mailem vlastníkovi prostoru nejméně třicet dní před nabytím účinnosti; zákazník může před tímto dnem zrušit bez nákladů kromě již vzniklé spotřeby. Probíhající roční závazky si ponechávají svou cenu do svého skončení.

## 18. Vyšší moc

Žádná ze stran neodpovídá za nesplnění způsobené událostí vyšší moci ve smyslu článku 1218 francouzského občanského zákoníku.

## 19. Rozhodné právo a příslušnost soudu

Podmínky se řídí francouzským právem. Nedojde-li k dohodě v dobrém, a případně po předložení věci mediátorovi, spadá každý spor se zákazníkem, který je firmou, do výlučné příslušnosti **obchodního soudu v Douai** (Tribunal de commerce de Douai). Zákazník, který je spotřebitelem, může věc předložit soudu svého bydliště nebo soudu stanovenému zákonem.
