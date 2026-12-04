---
id: terms
kind: page
path: /sk/terms/
title: Všeobecné obchodné podmienky HYPHA
updated: 2026-11-19
description: "Všeobecné obchodné podmienky hostovanej služby HYPHA spoločnosti S33D: plány Découverte, Pro a Entreprise, ceny, fakturácia podľa spotreby, platba, zrušenie, údaje, zodpovednosť."
lead: "Tieto podmienky upravujú používanie služby HYPHA hostovanej spoločnosťou S33D na hypha.s33d.fr. Znenie z 19. novembra 2026. Tento preklad sa poskytuje pre pohodlie; rozhodujúca je francúzska verzia."
---

> Tento preklad má informatívny charakter. Právne záväzná je iba francúzska verzia.

## 1. Predmet

Tieto všeobecné obchodné podmienky („Podmienky“) upravujú poskytovanie monitorovacej služby **HYPHA** hostovanej spoločnosťou S33D a dostupnej na hypha.s33d.fr („Služba“) v plánoch **Découverte**, **Pro** a **Entreprise**. Vytvorenie priestoru alebo predplatné plánu znamená prijatie platných Podmienok.

Plán **Libre** (softvér inštalovaný zákazníkom na vlastných serveroch) nie je službou poskytovanou spoločnosťou S33D: riadi sa licenciami softvéru, AGPL v3 pre server a rozhranie, Apache 2.0 pre agenta, a nie týmito Podmienkami.

## 2. Poskytovateľ

Službu poskytuje spoločnosť **S33D**, francúzska spoločnosť s ručením obmedzeným (SARL) so základným imaním 1 000 €, zapísaná v obchodnom registri v Douai pod číslom 131 908 329, identifikačné číslo pre DPH v EÚ FR16131908329, so sídlom 6 Résidence Beauséjour, 59310 Faumont, Francúzsko. Kontakt: [contact@s33d.fr](mailto:contact@s33d.fr). Pozrite [právne upozornenie](/sk/legal-notice/).

## 3. Zákazníci

Služba je určená firmám, neziskovým organizáciám, vzdelávacím a výskumným inštitúciám, miestnym samosprávam a fyzickým osobám. Ustanovenia špecifické pre spotrebiteľov (články 10 a 16) sa použijú len na zákazníka konajúceho mimo akejkoľvek profesijnej činnosti.

## 4. Účet a priestor

Prístup je cez účet S33D. Prvé prihlásenie vytvorí **priestor** v pláne Découverte, ktorého používateľ je jeho **vlastníkom**. Plán volí a fakturáciu spravuje len vlastník; vlastník zodpovedá za členov, ktorých pozve. Zákazník uchováva svoje prihlasovacie údaje a kľúče v tajnosti a zruší každý ohrozený kľúč.

## 5. Opis služby

Služba zhromažďuje, ukladá a zobrazuje monitorovacie údaje, ktoré zákazník odosiela prostredníctvom svojich agentov, konektorov a aplikácií: metriky, záznamy, trasy, kontroly, udalosti, inventár. Vyhodnocuje monitory, odosiela oznámenia, píše vysvetlenia a postmortemy pomocou modelu umelej inteligencie S33D a po schválení zákazníkom vykonáva vzdialené akcie povolené konfiguráciou jeho agentov. Obsah každého plánu je opísaný na stránke [Cenník](/sk/pricing/) platnej ku dňu predplatného.

Funkcie oznámené na stránke Cenník ako „pripravuje sa“ (SAML SSO, oznámenia SMS) zákazník na ne má nárok až po ich sprístupnení.

## 6. Ceny

Ceny sú uvedené v eurách **bez DPH**. Pripočítava sa francúzska DPH v príslušnej sadzbe (20 %). Zákazníkovi, ktorý je firmou usadenou v inom členskom štáte Európskej únie a ktorého identifikačné číslo pre DPH je overené, sa fakturuje bez DPH v režime prenesenia daňovej povinnosti.

- **Découverte**: zadarmo, bez platobnej metódy. Je obmedzený (počet hostiteľov a zariadení, denný objem záznamov a trás, syntetické testy, vysvetlenia AI, stavové stránky, doby uchovávania) tak, ako je uvedené na stránke Cenník. To, čo limit presahuje, sa odmietne a oznámi, nikdy sa neúčtuje.
- **Pro**: 2 € bez DPH za hostiteľa a mesiac, bez záväzku a minima; 1,50 € bez DPH za hostiteľa a mesiac pri ročnom pláne (18 € bez DPH za hostiteľa so záväzkom a rok). Sieťové zariadenia a cloudové zdroje, objem záznamov a trás nad rámec zahrnutého, predĺžené uchovávanie, syntetické spustenia nad rámec zahrnutých testov a SMS sa účtujú tak, ako je uvedené na stránke Cenník.
- **Entreprise**: cena Pro plus poplatok 250 € bez DPH mesačne.
- **Zľavy**: neziskové organizácie, vzdelávacie a výskumné inštitúcie: −50 % na hostiteľov Pro, s dokladmi, uplatňuje S33D. Miestne samosprávy: cena Pro.

## 7. Výpočet spotreby

- Hostiteľ, zariadenie alebo cloudový zdroj sa počíta za každú hodinu, počas ktorej odosiela údaje, za fakturačné obdobie, nie podľa špičky.
- Objem záznamov a trás je objem prijatý a uložený Službou, v desiatkových gigabajtoch. Zahrnuté objemy (10 GB záznamov a 5 GB trás na hostiteľa a mesiac) sú zdieľané naprieč priestorom.
- Spotreba obdobia je kedykoľvek viditeľná v **Nastavenia › Plán a fakturácia**, s odhadom faktúry. Rozhodujúce sú záznamy Služby.

## 8. Objednávka a platba

Predplatné sa uzatvára v **Nastavenia › Plán a fakturácia**. Platbu spracúva **Stripe**, kartou alebo prostriedkami, ktoré Stripe na platobnej stránke ponúka; S33D nikdy nemá prístup k bankovým údajom zákazníka. Plán Entreprise možno platiť objednávkou alebo francúzskym správnym príkazom na úhradu (mandat administratif).

- **Mesačne**: obdobie trvá od 1. do posledného dňa mesiaca (UTC). Spotreba obdobia sa fakturuje na jeho konci a strháva sa z registrovanej platobnej metódy.
- **Ročne**: záväzný počet hostiteľov sa platí vopred na dvanásť mesiacov. Hostitelia nad záväzok sa každý mesiac fakturujú mesačnou cenou.
- Faktúry vystavuje S33D a sú dostupné na platobnom portáli (**Platba a faktúry**).

Ak platba zlyhá, Stripe ju predloží znova. Ak zlyhajú všetky pokusy, priestor sa až do zaplatenia vráti k limitom plánu Découverte; dlžné sumy zostávajú splatné. Každé omeškanie platby zákazníka, ktorý je firmou, vyvoláva sankcie vo výške trojnásobku francúzskej zákonnej úrokovej sadzby a paušálnu náhradu nákladov na vymáhanie vo výške 40 € (článok L.441-10 francúzskeho obchodného zákonníka).

## 9. Trvanie, zmeny plánu a zrušenie

- Mesačný plán je **bez záväzku** a každý mesiac sa obnovuje.
- Ročný plán zaväzuje zvolený počet hostiteľov na dvanásť mesiacov.
- Prechod z Pro na Entreprise nadobúda účinnosť okamžite, poplatok sa fakturuje pomerne za aktuálny mesiac; návrat z Entreprise na Pro prináša pomerný dobropis.
- Zákazník môže kedykoľvek zrušiť pomocou **Späť na Découverte**. Predplatné skončí na konci aktuálneho obdobia alebo na konci ročného záväzku. Spotreba obdobia zostáva splatná; vopred zaplatené obdobie sa nevracia, s výnimkou podľa článku 10.
- Po zrušení priestor pokračuje v pláne Découverte, s jeho limitmi a dobami uchovávania.

## 10. Právo spotrebiteľa na odstúpenie od zmluvy

Zákazník, ktorý je spotrebiteľom, má štrnásť dní od predplatného plateného plánu na to, aby bez udania dôvodu odstúpil od zmluvy písomne na [contact@s33d.fr](mailto:contact@s33d.fr) (články L.221-18 a nasl. francúzskeho spotrebiteľského zákonníka). Keďže Služba začína poskytovaním pri predplatnom na žiadosť zákazníka, zákazník pri odstúpení zaplatí sumu zodpovedajúcu Službe poskytnutej do okamihu, keď svoje rozhodnutie oznámil (článok L.221-25). Sumy zaplatené vopred nad túto sumu sa vracajú do štrnástich dní.

## 11. Záväzky S33D

S33D vynakladá primerané prostriedky na zabezpečenie dostupnosti, bezpečnosti a dôvernosti Služby, ktorú hostuje na vlastnej infraštruktúre vo Francúzsku. Služba môže byť prerušená kvôli údržbe, pokiaľ možno mimo pracovného času. Ak sa v pláne Entreprise nedohodne inak (podpora vo francúzštine s garantovanými časmi odozvy za podmienok dohodnutých so zákazníkom), má S33D záväzok starostlivosti, nie výsledku.

Vysvetlenia, postmortemy a akcie navrhnuté umelou inteligenciou sú pomôckami na rozhodovanie: môžu byť neúplné alebo nepresné a treba ich overiť. Žiadna akcia sa nevykoná bez schválenia používateľom a bez oprávnenia daného konfiguráciou príslušného agenta.

## 12. Záväzky zákazníka

Zákazník:

- inštaluje agentov a pripája konektory len na systémoch a účtoch, ktoré je oprávnený sledovať;
- volí údaje, ktoré odosiela, a má práva potrebné na ich spracúvanie; na to, aby vylúčil to, čo Službe zveriť nechce, používa nástroje filtrovania a maskovania;
- nepoužíva Službu na sondovanie alebo napádanie systémov tretích strán ani na žiadne protiprávne použitie;
- používa funkcie oznámené ako neobmedzené primerane; zjavne nenormálne používanie (napríklad automatizované na účely nesúvisiace so sledovaním) môže byť po informovaní zákazníka obmedzené;
- udržuje svoje fakturačné údaje presné.

S33D môže pozastaviť priestor, ktorého používanie ohrozuje Službu alebo tretie strany, po informovaní vlastníka, s výnimkou naliehavého prípadu.

## 13. Údaje zákazníka

Zákazník zostáva vlastníkom svojich údajov. S33D ich používa len na poskytovanie Služby a ani ich nepredáva, ani ich nepoužíva na iné účely. Pokiaľ ide o osobné údaje obsiahnuté v monitorovacích údajoch, koná S33D pre zákazníka ako **sprostredkovateľ** v zmysle článku 28 GDPR:

- tieto údaje spracúva len na pokyn zákazníka, vyjadrený jeho konfiguráciou a používaním Služby;
- osoby, ktoré k nim majú prístup, sú viazané mlčanlivosťou;
- vykonáva bezpečnostné opatrenia opísané v [dokumentácii](/sk/docs/security/);
- ďalšieho sprostredkovateľa využíva len za podmienok [zásad ochrany osobných údajov](/sk/privacy/), ktoré ich uvádzajú;
- pomáha zákazníkovi vybavovať žiadosti dotknutých osôb a plniť jeho bezpečnostné povinnosti;
- oznámi zákazníkovi každé porušenie ochrany osobných údajov, ktoré sa ho týka, bez zbytočného odkladu po tom, čo sa o ňom dozvie;
- po skončení Služby sa údaje vymažú uplynutím dôb uchovávania; zákazník môže požiadať o skoršie vymazanie;
- sprístupňuje informácie potrebné na preukázanie súladu s týmito povinnosťami.

Plán Entreprise zahŕňa podpísanú zmluvu o spracúvaní osobných údajov (DPA), ktorá tieto záväzky podrobne upravuje. Spracúvanie osobných údajov spoločnosťou S33D ako prevádzkovateľom je opísané v [zásadách ochrany osobných údajov](/sk/privacy/).

## 14. Zodpovednosť

S33D nezodpovedá za nepriame škody (ušlý príjem, stratu zákazníkov alebo údaje nezálohované inde) ani za následky nevydanej výstrahy alebo akcie schválenej zákazníkom. Voči zákazníkovi, ktorý je firmou, je celková zodpovednosť S33D v rámci Služby obmedzená na sumy, ktoré zákazník za Službu zaplatil počas dvanástich mesiacov predchádzajúcich udalosti, ktorá zodpovednosť vyvolala. Tieto obmedzenia sa nepoužijú v prípade hrubého alebo úmyselného zavinenia, pri ujme na zdraví, ani voči spotrebiteľovi nad rámec toho, čo zákon dovoľuje.

## 15. Duševné vlastníctvo

Softvér HYPHA sa šíri pod licenciami AGPL v3 (server a rozhranie) a Apache 2.0 (agent). Ochranné známky HYPHA a S33D, texty a vizuálne prvky webu zostávajú majetkom S33D.

## 16. Sťažnosti a mediácia

Každú sťažnosť treba najprv zaslať na [contact@s33d.fr](mailto:contact@s33d.fr). V súlade s článkom L.612-1 francúzskeho spotrebiteľského zákonníka môže zákazník, ktorý je spotrebiteľom, potom bezplatne vec predložiť spotrebiteľskému mediátorovi určenému spoločnosťou S33D, ktorého údaje sú uvedené vo všeobecných obchodných podmienkach na [www.s33d.fr](https://www.s33d.fr/cgv), a to do jedného roka od svojej písomnej sťažnosti.

## 17. Zmeny podmienok a cien

S33D môže meniť Podmienky a ceny. Každá nepriaznivá zmena sa oznamuje e-mailom vlastníkovi priestoru najmenej tridsať dní pred nadobudnutím účinnosti; zákazník môže pred týmto dňom zrušiť bez nákladov okrem už vzniknutej spotreby. Prebiehajúce ročné záväzky si ponechávajú svoju cenu do svojho skončenia.

## 18. Vyššia moc

Žiadna zo strán nezodpovedá za nesplnenie spôsobené udalosťou vyššej moci v zmysle článku 1218 francúzskeho občianskeho zákonníka.

## 19. Rozhodné právo a príslušnosť súdu

Podmienky sa riadia francúzskym právom. Ak nedôjde k dohode v dobrom, a prípadne po predložení veci mediátorovi, patrí každý spor so zákazníkom, ktorý je firmou, do výlučnej príslušnosti **obchodného súdu v Douai** (Tribunal de commerce de Douai). Zákazník, ktorý je spotrebiteľom, môže vec predložiť súdu svojho bydliska alebo súdu určenému zákonom.
