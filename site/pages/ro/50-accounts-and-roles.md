---
id: accounts
path: /ro/docs/accounts-and-roles/
title: Conturi, roluri, chei și jurnal de audit
nav: Conturi și roluri
section: Administrare
order: 50
updated: 2026-11-19
description: Gestionează membrii unui spațiu de lucru HYPHA, rolurile lor, cheile de ingestie și de aplicație, precum și jurnalul de audit.
lead: Patru roluri, două feluri de chei și o urmă a fiecărei schimbări.
---
## Spații de lucru și autentificare

- Pe hypha.s33d.fr te autentifici cu un cont S33D (autentificare unică). Un cont poate aparține mai multor spații de lucru; selectorul din partea de sus a ecranului comută între ele.
- În găzduire proprie, conturile sunt locale (utilizator și parolă), și se poate adăuga o autentificare OpenID Connect.
- O sesiune durează 7 zile.

## Roluri

| Rol | Poate |
|---|---|
| Cititor (`viewer`) | să vadă totul, să ceară o explicație |
| Membru (`member`) | în plus: monitoare, panouri de control, perioade de nefuncționare, incidente, vizualizări, teste sintetice, SLO-uri, rapoarte, să propună o acțiune |
| Administrator (`admin`) | în plus: canale, chei, membri, mascarea jurnalelor, flotă, aprobarea acțiunilor, pagini de stare, partajarea publică a panourilor de control |
| Proprietar (`owner`) | totul; doar un proprietar poate numi un alt proprietar |

## Invită

**Setări › Membri**: o adresă de e-mail și un rol. Invitația devine activă când persoana se autentifică cu acea adresă. Un administrator poate schimba un rol sau elimina un membru oricând.

## Chei

**Setări › Chei API**:

| Cheie | Folosită pentru | Antet |
|---|---|---|
| Ingestie | trimiterea datelor: agenți, OpenTelemetry | `X-Hypha-Api-Key` (sau `Authorization: Bearer` pentru OTLP) |
| Aplicație | apelarea API-ului interfeței dintr-un script | `X-Hypha-App-Key` |

- O cheie începe cu `hph_`, urmat de 40 de caractere. Este afișată o singură dată, la creare: HYPHA păstrează doar amprenta ei.
- O cheie de aplicație acționează cu rolul persoanei care a creat-o.
- O cheie de ingestie nu deschide API-ul interfeței.
- O cheie se revocă dintr-un clic; agenții care o folosesc sunt refuzați imediat. Ca s-o înlocuiești, creează-o pe cea nouă, instalează-o (`HYPHA_FORCE_CONF=1` la reinstalare), apoi revocă-o pe cea veche.

## Jurnal de audit

**Setări › Audit** (administrator): orice scriere făcută prin interfață sau prin API intră aici: creare, modificare, ștergere, confirmare, perioadă de nefuncționare, aprobarea sau respingerea unei acțiuni, trimitere de test, rotirea unei chei, autentificare, deconectare. Pentru fiecare: data, autorul, obiectul, un rezumat, starea dinainte și de după, adresa IP. Filtre după perioadă, autor, tip de obiect, acțiune și text.

Intrările sunt păstrate 13 luni.

## Utilizare

**Setări › Utilizare** arată, zi cu zi, liniile de jurnal și volumul lor, punctele de metrică, span-urile, evenimentele RUM și verificările primite, precum și numărul de gazde, dispozitive și serii, și serviciile cele mai vorbărețe. Vezi și [Formule și facturare](/ro/docs/plans-and-billing/).

## Profil

**Setări › Profil**: contul tău, spațiul tău de lucru, găzduirea lui și preferințele tale de limbă (22 la alegere) și de temă (închisă sau deschisă), memorate în browser.
