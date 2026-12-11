---
id: faq
kind: page
path: /ro/faq/
title: Întrebări frecvente despre HYPHA
updated: 2026-11-19
description: "Răspunsuri la întrebările frecvente despre HYPHA: preț, formule, găzduirea datelor, agent, securitate, IA, găzduire proprie, reziliere."
lead: Răspunsuri scurte la întrebările pe care le primim cel mai des. Documentația are detaliile.
---
## Produsul

### Ce este HYPHA?

HYPHA este platforma de monitorizare a S33D: metrici de servere, jurnale, urme, rețea, cloud-uri, alerte și pagini de stare, într-un singur loc. Îți spune cauza probabilă a unei defecțiuni împreună cu dovezile ei, în limba ta, apoi propune repararea, pe care o aprobi dintr-un clic.

### Ce poate monitoriza?

Servere Linux și Windows, containere Docker, clustere Kubernetes, baze de date (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), servere web și de poștă, switch-uri, NAS-uri, imprimante și UPS-uri prin SNMP, conturi AWS, Azure, Google Cloud, OVHcloud și Scaleway, hipervizoare vSphere, Proxmox, Hyper-V și KVM, site-uri și API-uri prin teste sintetice și aplicațiile tale prin OpenTelemetry.

### Înlocuiește HYPHA uneltele noastre actuale?

HYPHA acoperă monitorizarea infrastructurii, jurnalele, urmele, testele sintetice, alertele, incidentele și paginile de stare. Numele metricilor sale urmează convențiile Datadog, iar HYPHA primește OpenTelemetry și StatsD: panourile tale de control și aplicațiile instrumentate își găsesc repede drumul.

### În ce limbi?

Interfața, documentația și explicațiile defecțiunilor există în 22 de limbi.

## Prețuri și formule

### Este HYPHA gratuită?

Da, în două feluri: formula **Libre** (software-ul pe serverul tău, fără limite) și formula **Découverte** (găzduită de S33D, 5 gazde, fără card bancar). Formula **Pro** costă 2 € fără TVA pe gazdă și pe lună, sau 1,50 € cu formula anuală. Vezi [prețurile](/ro/pricing/).

### Cum sunt numărate gazdele?

Pe consum real, pe oră, de-a lungul lunii, nu la vârf. Un server care rulează zece zile din treizeci contează cât o treime de gazdă-lună. Un dispozitiv SNMP sau o resursă cloud citită de un conector costă 0,50 € fără TVA pe lună la Pro.

### Ce se întâmplă când ating o limită Découverte?

Ce depășește este refuzat, iar interfața îți spune: o a șasea gazdă nu este stocată, jurnalele peste 500 MB sunt refuzate până la miezul nopții UTC, explicațiile revin pe 1 a lunii. Nimic nu este vreodată facturat fără trecerea la o formulă plătită.

### Există angajament?

Nu la formula lunară: te oprești când vrei, abonamentul rulează până la sfârșitul lunii curente. Formula anuală angajează un număr de gazde pentru un an, plătite în avans, în schimbul unei reduceri de 25%.

### Prețurile sunt cu TVA sau fără?

Fără. Se adaugă TVA francez de 20%; o firmă dintr-o altă țară a Uniunii Europene cu un număr de TVA valid este supusă taxării inverse.

### Există reduceri?

Da: −50% la Pro pentru organizații nonprofit, educație și cercetare, cu justificativ. Colectivitățile locale plătesc prețul Pro și pot plăti prin mandat administrativ francez (mandat administratif).

### Cum plătesc?

Cu cardul, pe pagina securizată Stripe. S33D nu vede niciodată datele tale bancare. Formula Entreprise acceptă comenzi de achiziție și mandate administrative franceze (mandat administratif).

## Date și securitate

### Unde sunt găzduite datele mele?

Pe infrastructura proprie a S33D, în Franța. Explicațiile IA sunt scrise pe serverele S33D: nimic nu merge la un furnizor de IA. În găzduire proprie, nimic nu părăsește serverul tău.

### Cât timp sunt păstrate datele mele?

Depinde de formulă: la Découverte, jurnale și urme 3 zile, metrici 30 de zile; la Pro, jurnale și urme 15 zile (30 sau 90 de zile ca opțiune), metrici până la 15 luni la rezoluție de o oră. Vezi [politica de confidențialitate](/ro/privacy/).

### Este agentul sigur?

Nu deschide niciun port: își trimite datele prin HTTPS și interoghează singur serverul. Actualizările lui sunt semnate și verificate. Conectorii folosesc conturi doar în citire. Reparațiile sunt dezactivate implicit și, când sunt activate, lasă să treacă doar acțiunile numite pe care le permiți. Vezi [Securitate](/ro/docs/security/).

### Putem evita trimiterea datelor sensibile?

Da. Regula de mascare `secrets` elimină implicit tokenurile, parolele și cheile din jurnale, înainte de scriere. Alte reguli (carduri, IBAN-uri, e-mailuri, numere de telefon, adrese IP, numere de securitate socială) se activează dintr-un clic. Filtrele de excludere aruncă linii întregi, iar agentului i se poate spune să nu trimită niciodată anumite linii.

### Trebuie să dăm acces de administrator la cloud-urile noastre?

Nu. Fiecare conector cere cea mai mică permisiune de citire: rolul Reader la Azure, `compute.viewer` la Google, câteva acțiuni `Describe` la AWS, cereri `GET` la OVHcloud.

## IA și reparare

### Cum funcționează explicarea unei defecțiuni?

Pe o alertă, o gazdă, o linie de jurnal sau o urmă, HYPHA adună jurnale, metrici, verificări, evenimente și procese, apoi modelul S33D descrie ce se întâmplă, cauza probabilă cu dovezile ei, remedierea și cum să o previi. Contează pe 10 până la 90 de secunde.

### Acționează IA singură pe serverele mele?

Nu. Propune o acțiune numită (de exemplu, repornirea unui serviciu). Un om o aprobă dintr-un clic, iar agentul o execută doar dacă configurația gazdei o permite.

## Instalare

### Cum instalez agentul?

O singură comandă pe Linux sau Windows, dată la **Setări › Instalează agentul**. Există și pachete `.deb` și `.rpm` și o imagine Docker. Vezi [Primii pași](/ro/docs/getting-started/).

### Încetinește agentul serverele mele?

Țintește sub un procent dintr-un nucleu și sub 60 MB de memorie, rulează cu prioritate scăzută, iar systemd îl plafonează în caz de scăpare de sub control.

### Putem găzdui singuri HYPHA?

Da, cu Docker Compose: aceasta este formula Libre, gratuită și fără limite. Vezi [Găzduire proprie](/ro/docs/self-hosting/).

## Cont

### Cum mă opresc?

Revino la Découverte de la **Setări › Formulă și facturare**: abonamentul se încheie la sfârșitul perioadei. Ca să-ți ștergi contul și datele, scrie la [contact@s33d.fr](mailto:contact@s33d.fr).

### Pe cine contactez?

S33D, la [contact@s33d.fr](mailto:contact@s33d.fr).
