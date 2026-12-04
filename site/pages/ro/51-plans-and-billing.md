---
id: billing
path: /ro/docs/plans-and-billing/
title: Formule, limite și facturare
nav: Formule și facturare
section: Administrare
order: 51
updated: 2026-11-19
description: Alege și schimbă o formulă HYPHA, înțelege limitele formulei Découverte, facturarea Pro în funcție de consum, angajamentul anual, TVA-ul, facturile și revenirea la Découverte.
lead: Pagina Setări › Formulă și facturare îți arată formula, limitele, consumul și estimarea pentru perioadă. Prețurile sunt pe pagina Prețuri.
---
{{video:7-formule-et-consommation}}

## Formulele pe scurt

| Formulă | Pentru | Preț fără TVA |
|---|---|---|
| Libre | găzduire proprie, fără limită | 0 € |
| Découverte | serviciu găzduit, pentru încercare sau o flotă mică | 0 €, fără card bancar |
| Pro | serviciu găzduit, în funcție de consum | 2 € pe gazdă și pe lună, 1,50 € cu formula anuală |
| Entreprise | Pro, cu suport garantat și contract GDPR | Pro + 250 € pe lună |

Fiecare formulă este detaliată pe pagina [Prețuri](/ro/pricing/), iar regulile contractuale în [condițiile de vânzare](/ro/terms/).

## Pagina Formulă și facturare

**Setări › Formulă și facturare** arată:

- formula ta, starea abonamentului, perioada curentă, TVA-ul aplicat, retenția aleasă;
- **Limite și consum**: gazdele și dispozitivele active în ultima oră, jurnalele și urmele primite azi, testele rulate de la S33D, paginile de stare, explicațiile din luna aceasta;
- **gazdele refuzate** de o limită în ultimele 24 de ore;
- **estimarea pentru perioada curentă**, calculată ca factura și, la Découverte, cât ar costa Pro luna aceasta cu consumul tău.

Doar **proprietarul** spațiului de lucru alege formula și gestionează facturarea.

## Când este atinsă o limită Découverte

HYPHA nu facturează niciodată pe tăcute: o limită atinsă refuză ce depășește, o semnalează și nu facturează nimic.

| Limită | Ce se întâmplă |
|---|---|
| 5 gazde active | gazdele deja prezente își păstrează locul; încă o gazdă este refuzată, iar datele ei nu sunt stocate. O gazdă tăcută timp de o oră își eliberează locul. |
| 10 dispozitive sau resurse cloud | aceeași regulă |
| 500 MB de jurnale și urme pe zi | trimiterile sunt refuzate până la miezul nopții UTC; liniile refuzate sunt numărate |
| 10 teste rulate de la S33D, la fiecare 5 minute cel mult | crearea unui test în plus este refuzată; un test rulat de agenții tăi nu este limitat |
| 30 de explicații IA pe lună | disponibile din nou pe 1 a lunii |
| 1 pagină de stare | crearea unei pagini în plus este refuzată |

Un banner din interfață și mesajul returnat agentului spun ce limită este atinsă. Agentul renunță atunci la trimiterea refuzată fără s-o stocheze, ca să nu-și umple memoria tampon.

Retenția la Découverte: jurnale și urme vizibile 3 zile, metrici 1 zi la rezoluție completă și 30 de zile la rezoluție de 5 minute.

## Plafoane de protecție a serviciului

Pe lângă limitele formulei, un spațiu de lucru cu formula Découverte are plafoane zilnice (zi UTC) care protejează serviciul partajat: sunt fixate de cel puțin zece ori peste cel mai mare spațiu de lucru măsurat, iar o utilizare normală nu se apropie de ele. Formulele Pro și Entreprise, plătite pe gazdă, nu au, la fel ca formula internă a S33D și găzduirea proprie.

| Semnal | Plafon pe zi |
|---|---|
| Puncte de metrică | 450 de milioane |
| Rezultate de verificare | 30 de milioane |
| Evenimente | 1 milion |
| Rânduri de procese | 30 de milioane |
| Rânduri de conexiuni de rețea | 50 de milioane |
| Rânduri de containere | 20 de milioane |
| Pachete de inventar | 5 milioane |
| Interogări de baze de date (DBM) | 2 milioane |
| Evenimente RUM | 20 de milioane pe spațiu de lucru, 5 milioane pe aplicație |
| Serii de metrici active (văzute în 24 h) | 200.000 |

Un plafon atins refuză trimiterile acelui semnal până la miezul nopții UTC (răspuns 402, pe care agentul îl abandonează), le numără, scrie un eveniment în spațiul de lucru și afișează un banner la **Setări › Formulă și facturare**. La plafonul de serii, doar seriile noi sunt refuzate: seriile cunoscute continuă. Indiferent de formulă, fiecare cheie de ingestie este limitată și la 6000 de solicitări pe minut și pe proces de serviciu (răspuns 429, pe care agentul îl retrimite mai târziu). Scrie la [contact@s33d.fr](mailto:contact@s33d.fr) dacă un plafon încurcă o utilizare normală.

## Trecerea la Pro

1. **Setări › Formulă și facturare › Alege Pro**.
2. Alege facturarea lunară (fără angajament) sau anuală (un număr de gazde angajate, plătite în avans).
3. Introdu e-mailul de facturare, țara și, pentru o firmă, denumirea ei și numărul de TVA european.
4. Plata se face pe pagina securizată Stripe. Formula se activează imediat ce Stripe confirmă plata.

## Cum se facturează Pro

- **Gazdele la consum real**, numărate pe oră, nu la vârf: o gazdă prezentă jumătate din lună contează cât o jumătate de gazdă-lună.
- **Dispozitive de rețea și resurse cloud**: 0,50 € fără TVA fiecare pe lună, numărate tot pe oră.
- **Jurnale și urme**: 10 GB de jurnale și 5 GB de urme incluse pe gazdă și pe lună, puse în comun pe spațiul de lucru; peste, 0,10 € fără TVA pe GB primit.
- **Retenție extinsă** (opțiune): 30 de zile (+0,05 € fără TVA pe GB primit) sau 90 de zile (+0,15 € fără TVA pe GB primit), pentru jurnalele și urmele primite din ziua alegerii.
- **Teste rulate de la S33D**: 50 de teste incluse; peste, 1 € fără TVA la 10.000 de rulări.
- Perioada lunară merge de la 1 până la ultima zi a lunii. Consumul este trimis la Stripe în fiecare oră; factura lunii preia totalul.
- **Anual**: gazdele angajate sunt plătite în avans (18 € fără TVA pe gazdă și pe an); orele peste angajament urmează prețul lunar.

## TVA și facturi

- Prețurile sunt fără TVA. TVA francez de 20%.
- O firmă dintr-o altă țară a Uniunii Europene cu un număr de TVA valid (verificat de Stripe cu VIES): taxare inversă, menționată în josul facturii.
- Facturi și metodă de plată: butonul **Plată și facturi**, care deschide portalul Stripe.
- HYPHA nu vede niciodată datele tale bancare.

## Reduceri

- Organizații nonprofit, educație, cercetare: −50% la gazdele Pro, la cerere către S33D, cu justificativ; S33D aplică reducerea spațiului tău de lucru.
- Colectivități locale: prețul Pro, cu plata prin mandat administrativ francez (mandat administratif) posibilă.

## Schimbă sau oprește

- **Trecerea la Entreprise**: se adaugă abonamentul lunar de 250 € fără TVA, calculat proporțional pentru luna curentă. **Revenirea la Pro** îl elimină cu un credit proporțional.
- **Revenirea la Découverte**: abonamentul se încheie la sfârșitul perioadei curente (sau al angajamentului anual). Consumul perioadei este în continuare facturat, apoi se aplică limitele Découverte.
