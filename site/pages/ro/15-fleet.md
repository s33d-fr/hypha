---
id: fleet
path: /ro/docs/fleet/
title: Flota de agenți și actualizări semnate
nav: Flotă și actualizări
section: Instalarea agentului
order: 15
updated: 2026-11-19
description: Urmărește versiunea și starea fiecărui agent, actualizează o flotă întreagă din interfață, cu binare semnate și verificate.
lead: Alege o versiune țintă în interfață, iar fiecare agent se actualizează singur după ce verifică semnătura binarului.
---
## Pagina Agenți

**Setări › Agenți** listează fiecare agent: gazdă, versiune (colorată când e depășită), sistem, ultimul contact, starea fiecărui colector și a fiecărei integrări, capacități (acțiuni, teste sintetice private, actualizare automată, dispozitive SNMP) și ultima eroare.

## Canalul de control

Agentul interogă serverul la fiecare 30 de secunde (`control.interval`). Își citește versiunea țintă, acțiunile aprobate și testele sintetice care îi sunt atribuite. Serverul nu se conectează niciodată la agent: nu se deschide niciun port pe mașinile tale.

## Actualizarea unei flote

1. Setează `auto_update: true` în configurația agenților vizați.
2. În **Setări › Agenți**, selectează un agent, mai mulți sau întreaga flotă a unui sistem, apoi alege versiunea țintă.
3. Urmărește starea în direct: descărcare, verificare, instalare, apoi versiunea nouă la următorul contact.

La fiecare actualizare, agentul:

1. descarcă `SHA256SUMS` și semnătura lui `SHA256SUMS.sig` de la `<url>/install/`;
2. verifică semnătura **ed25519** cu cheia publică integrată în agent;
3. descarcă binarul pentru platforma sa și îi verifică suma SHA-256;
4. rulează noul binar ca să-i verifice versiunea și configurația curentă;
5. îl instalează, apoi repornește: pe Linux prin systemd, pe Windows printr-un proces detașat.

O semnătură lipsă sau greșită oprește totul: agentul își păstrează binarul și raportează eșecul. `SHA256SUMS` semnat trebuie să listeze `version.txt`: o versiune fără această linie este refuzată. Un eșec este reîncercat o oră mai târziu, de cel mult trei ori.

Actualizările automate nu revin niciodată la o versiune mai veche: o țintă mai mică decât versiunea în execuție este refuzată („downgrade refused” în coloana Actualizare). Ca să revii, propune și aprobă acțiunea **Actualizează agentul** către acea versiune.

Setarea unei versiuni țintă cere o sesiune deschisă în interfață: o cheie de aplicație este refuzată (403).

Pe Linux, `/usr` rămâne doar în citire pentru agent: pregătește binarul verificat sub `/var/lib/hypha`, iar la următoarea pornire a unității se verifică din nou semnătura și binarul se instalează.

Într-un container, agentul nu se actualizează niciodată singur: schimbă versiunea imaginii.

## Antivirus și actualizări automate

Înainte de a instala o versiune nouă, agentul rulează o dată binarul descărcat (`version`, apoi `check-config`). Unele produse antivirus rețin această primă lansare a unui executabil necunoscut (aproximativ un minut la Norton 360), o refuză („Acces refuzat”) sau pun fișierul în carantină.

Agentul așteaptă cel mult 3 minute. Peste această limită, sau dacă lansarea este refuzată, își păstrează binarul și raportează starea **blocat de antivirus** (codul `blocked_by_security_software`), cu mesajul complet. Pagina Agenți o afișează sus, cu lista agenților afectați.

Remediu, una dintre variante:

1. permite dosarul `C:\ProgramData\Hypha\update\` în antivirus (pe Linux, `/var/lib/hypha/update/`: montare `noexec`, SELinux sau fapolicyd);
2. sau rulează o dată noul binar ca administrator, ca antivirusul să-l învețe.

Apoi repornește serviciul **HyphaAgent**: o nouă încercare începe la următorul contact, fără să aștepte ora. Altfel, agentul încearcă din nou peste o oră, de cel mult trei ori.

## Identitatea proprie a fiecărui agent

La primul contact, fiecare agent primește de la server un secret care îi aparține numai lui. Îl păstrează în dosarul său de stare (`/var/lib/hypha/agent_secret`, lizibil doar de root; pe Windows `C:\ProgramData\Hypha\agent_secret`, doar SYSTEM și Administratori) și îl prezintă la fiecare cerere. Serverul păstrează doar amprenta lui. După ce agentul l-a prezentat, serverul refuză orice cerere care poartă identificatorul lui fără acest secret: o altă mașină care deține cheia de ingestie nu se mai poate da drept el și nu-i mai poate lua acțiunile. Un agent nu mai schimbă organizația fără să-și prezinte secretul.

Un agent reinstalat care și-a pierdut dosarul de stare este refuzat („agent identity refused” în ultima lui eroare). Selectează-l pe pagina Agenți, apoi **Resetează identitatea** (administrator, sesiune deschisă): primește un secret nou la următorul contact.

Agenții 0.15 și mai vechi nu au un secret propriu și funcționează ca înainte.

## Autogăzduire

Kitul de autogăzduire servește binarele semnate și semnătura lor sub `/install/` pe serverul tău: agenții tăi se actualizează din sediul tău, fără să ajungă la S33D.
