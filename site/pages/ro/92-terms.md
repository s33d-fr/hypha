---
id: terms
kind: page
path: /ro/terms/
title: Condițiile de vânzare HYPHA
updated: 2026-11-19
description: "Condițiile generale de vânzare ale serviciului HYPHA găzduit de S33D: formulele Découverte, Pro și Entreprise, prețuri, facturare în funcție de consum, plată, reziliere, date, răspundere."
lead: "Aceste condiții reglementează utilizarea serviciului HYPHA găzduit de S33D la hypha.s33d.fr. Versiunea din 19 noiembrie 2026. Această traducere în română are caracter informativ; versiunea franceză prevalează."
---
> Această traducere are caracter informativ. Doar versiunea franceză face fe.

## 1. Obiect

Aceste condiții generale de vânzare („Condițiile”) reglementează furnizarea serviciului de monitorizare **HYPHA** găzduit de S33D și disponibil la hypha.s33d.fr („Serviciul”), în formulele sale **Découverte**, **Pro** și **Entreprise**. Crearea unui spațiu de lucru sau abonarea la o formulă înseamnă acceptarea Condițiilor în vigoare.

Formula **Libre** (software-ul instalat de client pe propriile servere) nu este un serviciu furnizat de S33D: ea este reglementată de licențele software, AGPL v3 pentru server și interfață, Apache 2.0 pentru agent, și nu de aceste Condiții.

## 2. Furnizor

Serviciul este furnizat de **S33D**, un SARL francez (societate cu răspundere limitată) cu un capital social de 1000 €, înmatriculat în Registrul Comerțului și al Societăților din Douai (RCS Douai) sub numărul 131 908 329, număr de TVA intracomunitar FR16131908329, cu sediul social la 6 Résidence Beauséjour, 59310 Faumont, Franța. Contact: [contact@s33d.fr](mailto:contact@s33d.fr). Vezi [mențiunile legale](/ro/legal-notice/).

## 3. Clienți

Serviciul se adresează întreprinderilor, organizațiilor nonprofit, instituțiilor de învățământ și de cercetare, colectivităților locale și persoanelor fizice. Dispozițiile specifice consumatorilor (secțiunile 10 și 16) se aplică doar unui client care acționează în afara oricărei activități profesionale.

## 4. Cont și spațiu de lucru

Accesul se face printr-un cont S33D. Prima autentificare creează un **spațiu de lucru** cu formula Découverte, al cărui utilizator este **proprietarul**. Doar proprietarul alege formula și gestionează facturarea; proprietarul răspunde pentru membrii pe care îi invită. Clientul își păstrează confidențiale datele de autentificare și cheile și revocă orice cheie compromisă.

## 5. Descrierea Serviciului

Serviciul colectează, stochează și afișează datele de monitorizare pe care clientul le trimite prin agenții, conectorii și aplicațiile sale: metrici, jurnale, urme, verificări, evenimente, inventar. Evaluează monitoarele, trimite notificări, scrie explicații și post-mortem-uri cu modelul de inteligență artificială al S33D și execută, după aprobarea clientului, acțiuni la distanță permise de configurația agenților săi. Conținutul fiecărei formule este descris pe pagina [Prețuri](/ro/pricing/) în vigoare la data abonării.

Funcțiile anunțate drept „în pregătire” sau „în curând” pe pagina Prețuri (SAML SSO, notificări SMS) sunt datorate doar din momentul în care sunt puse la dispoziție.

## 6. Prețuri

Prețurile sunt exprimate în euro **fără TVA**. Se adaugă TVA francez la cota aplicabilă (20%). Unui client profesionist stabilit într-un alt stat membru al Uniunii Europene, al cărui număr de TVA este validat, i se facturează fără TVA, prin mecanismul taxării inverse.

- **Découverte**: gratuită, fără metodă de plată. Este limitată (numărul de gazde și dispozitive, volumul zilnic de jurnale și urme, teste sintetice, explicații IA, pagini de stare, perioade de retenție) conform paginii Prețuri. Ce depășește o limită este refuzat și semnalat, niciodată facturat.
- **Pro**: 2 € fără TVA pe gazdă și pe lună, fără angajament sau minim; 1,50 € fără TVA pe gazdă și pe lună cu formula anuală (18 € fără TVA pe gazdă angajată și pe an). Dispozitivele de rețea și resursele cloud, volumul de jurnale și urme peste cel inclus, retenția extinsă, rulările sintetice peste testele incluse și SMS-urile sunt facturate conform paginii Prețuri.
- **Entreprise**: prețul Pro, plus un abonament de 250 € fără TVA pe lună.
- **Reduceri**: organizații nonprofit, instituții de învățământ și de cercetare: −50% la gazdele Pro, cu justificativ, aplicate de S33D. Colectivități locale: prețul Pro.

## 7. Calculul consumului

- O gazdă, un dispozitiv sau o resursă cloud este numărată pentru fiecare oră în care trimite date, pe perioada de facturare, nu la vârf.
- Volumul de jurnale și urme este volumul primit și stocat de Serviciu, în gigaocteți zecimali. Volumele incluse (10 GB de jurnale și 5 GB de urme pe gazdă și pe lună) sunt puse în comun pe spațiul de lucru.
- Consumul perioadei este vizibil oricând la **Setări › Formulă și facturare**, cu o estimare a facturii. Evidențele Serviciului fac dovada.

## 8. Comandă și plată

Abonarea se face la **Setări › Formulă și facturare**. Plata este procesată de **Stripe**, cu cardul sau prin mijloacele pe care Stripe le oferă pe pagina de plată; S33D nu are niciodată acces la datele bancare ale clientului. Formula Entreprise poate fi plătită prin comandă de achiziție sau mandat administrativ francez (mandat administratif).

- **Lunar**: perioada merge de la 1 până la ultima zi a lunii (UTC). Consumul perioadei este facturat la sfârșitul ei și debitat din metoda de plată înregistrată.
- **Anual**: numărul angajat de gazde este plătit în avans pentru douăsprezece luni. Gazdele peste angajament sunt facturate în fiecare lună la prețul lunar.
- Facturile sunt emise de S33D și disponibile în portalul de plată (**Plată și facturi**).

Dacă o plată eșuează, Stripe o prezintă din nou. Dacă toate încercările eșuează, spațiul de lucru revine la limitele Découverte până la plată; sumele datorate rămân exigibile. Orice întârziere de plată a unui client profesionist atrage penalități de trei ori rata dobânzii legale franceze și indemnizația forfetară de recuperare de 40 € (articolul L.441-10 din Codul comercial francez).

## 9. Durată, schimbarea formulei și reziliere

- Formula lunară este **fără angajament** și se reînnoiește în fiecare lună.
- Formula anuală angajează numărul ales de gazde pentru douăsprezece luni.
- Trecerea de la Pro la Entreprise produce efecte imediat, abonamentul fiind facturat proporțional pentru luna curentă; revenirea de la Entreprise la Pro dă un credit proporțional.
- Clientul poate rezilia oricând cu **Revenirea la Découverte**. Abonamentul se încheie la sfârșitul perioadei curente sau la sfârșitul angajamentului anual. Consumul perioadei rămâne datorat; o perioadă plătită în avans nu se rambursează, cu excepția secțiunii 10.
- După reziliere, spațiul de lucru continuă cu formula Découverte, cu limitele și perioadele ei de retenție.

## 10. Dreptul de retragere al consumatorului

Un client consumator dispune de paisprezece zile de la abonarea la o formulă plătită pentru a se retrage, fără a da motive, scriind la [contact@s33d.fr](mailto:contact@s33d.fr) (articolele L.221-18 și următoarele din Codul consumului francez). Întrucât Serviciul începe la abonare, la cererea clientului, acesta plătește, în caz de retragere, suma corespunzătoare Serviciului furnizat până la comunicarea deciziei sale (articolul L.221-25). Sumele plătite în avans peste această sumă sunt rambursate în paisprezece zile.

## 11. Obligațiile S33D

S33D depune eforturi rezonabile pentru a asigura disponibilitatea, securitatea și confidențialitatea Serviciului, pe care îl găzduiește pe propria infrastructură din Franța. Serviciul poate fi întrerupt pentru mentenanță, pe cât posibil în afara orelor de program. Dacă nu s-a convenit altfel în formula Entreprise (suport în limba franceză cu timpi de răspuns garantați, în condițiile convenite cu clientul), S33D are o obligație de mijloace.

Explicațiile, post-mortem-urile și acțiunile propuse de inteligența artificială sunt instrumente de ajutor la decizie: pot fi incomplete sau inexacte și trebuie verificate. Nicio acțiune nu este executată fără aprobarea unui utilizator și permisiunea configurației agentului vizat.

## 12. Obligațiile clientului

Clientul:

- instalează agenți și conectează conectori doar pe sisteme și conturi pe care are dreptul să le monitorizeze;
- alege datele pe care le trimite și deține drepturile necesare pentru a le prelucra; folosește instrumentele de filtrare și de mascare ca să excludă ce nu dorește să încredințeze Serviciului;
- nu folosește Serviciul pentru a sonda sau ataca sistemele unor terți, nici pentru o utilizare ilicită;
- folosește în mod rezonabil funcțiile anunțate ca nelimitate; o utilizare vădit anormală (de exemplu automatizată în scopuri fără legătură cu monitorizarea) poate fi limitată după informarea clientului;
- își păstrează exacte informațiile de facturare.

S33D poate suspenda un spațiu de lucru a cărui utilizare pune în pericol Serviciul sau terți, după informarea proprietarului, cu excepția urgenței.

## 13. Datele clientului

Clientul rămâne proprietarul datelor sale. S33D le folosește doar pentru a furniza Serviciul și nici nu le vinde, nici nu le folosește în alte scopuri. Pentru datele cu caracter personal conținute în datele de monitorizare, S33D acționează ca **persoană împuternicită de operator** a clientului, în sensul articolului 28 din GDPR:

- prelucrează aceste date doar la instrucțiunile clientului, exprimate prin configurația sa și prin utilizarea Serviciului;
- persoanele care au acces la ele sunt ținute de confidențialitate;
- aplică măsurile de securitate descrise în [documentație](/ro/docs/security/);
- apelează la o altă persoană împuternicită doar în condițiile din [politica de confidențialitate](/ro/privacy/), care le enumeră;
- ajută clientul să răspundă cererilor persoanelor vizate și să-și îndeplinească obligațiile de securitate;
- îl informează pe client despre orice încălcare a securității datelor cu caracter personal care îl privește, fără întârziere nejustificată după ce a luat cunoștință de ea;
- la sfârșitul Serviciului, datele sunt șterse la expirarea perioadelor de retenție; clientul poate cere o ștergere mai devreme;
- pune la dispoziție informațiile necesare pentru a demonstra respectarea acestor obligații.

Formula Entreprise include un acord de prelucrare a datelor (DPA) semnat, care detaliază aceste angajamente. Prelucrarea datelor cu caracter personal de către S33D în calitate de operator este descrisă în [politica de confidențialitate](/ro/privacy/).

## 14. Răspundere

S33D nu răspunde pentru daune indirecte (pierdere de venituri, de clienți sau de date nesalvate în altă parte), nici pentru consecințele unei alerte neemise sau ale unei acțiuni aprobate de client. Față de un client profesionist, răspunderea totală a S33D în temeiul Serviciului este limitată la sumele plătite de client pentru Serviciu în cele douăsprezece luni anterioare evenimentului declanșator. Aceste limite nu se aplică în caz de culpă gravă sau intenționată, pentru vătămări corporale și, față de un consumator, peste ceea ce permite legea.

## 15. Proprietate intelectuală

Software-ul HYPHA este distribuit sub licențele AGPL v3 (server și interfață) și Apache 2.0 (agent). Mărcile HYPHA și S33D, textele și elementele vizuale ale site-ului rămân proprietatea S33D.

## 16. Reclamații și mediere

Orice reclamație se trimite mai întâi la [contact@s33d.fr](mailto:contact@s33d.fr). Potrivit articolului L.612-1 din Codul consumului francez, un client consumator poate apoi sesiza gratuit mediatorul consumatorilor desemnat de S33D, ale cărui date figurează în condițiile de vânzare de pe [www.s33d.fr](https://www.s33d.fr/cgv), în termen de un an de la reclamația sa scrisă.

## 17. Modificarea Condițiilor și a prețurilor

S33D poate modifica Condițiile și prețurile. Orice modificare nefavorabilă este anunțată prin e-mail proprietarului spațiului de lucru cu cel puțin treizeci de zile înainte de intrarea ei în vigoare; clientul poate rezilia înainte de această dată fără alt cost decât consumul deja efectuat. Angajamentele anuale în curs își păstrează prețul până la încheiere.

## 18. Forța majoră

Niciuna dintre părți nu răspunde pentru o neexecutare cauzată de un caz de forță majoră în sensul articolului 1218 din Codul civil francez.

## 19. Legea aplicabilă și competența jurisdicțională

Condițiile sunt guvernate de legea franceză. În lipsa unui acord amiabil și, după caz, după sesizarea mediatorului, orice litigiu cu un client profesionist este de competența exclusivă a **Tribunalului Comercial din Douai** (Tribunal de commerce de Douai). Un client consumator poate sesiza instanța de la locul său de reședință sau instanța prevăzută de lege.
