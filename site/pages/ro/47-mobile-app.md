---
id: mobile
path: /ro/docs/mobile-app/
title: "HYPHA pe telefon: aplicație instalabilă și notificări push"
nav: Aplicația mobilă
section: Alertare și acțiune
order: 47
updated: 2026-12-30
description: Instalează HYPHA ca aplicație pe Android, pe iPhone (iOS 16.4 sau mai nou) sau pe un calculator, activează notificările push, primește o alertă, citește cauza și confirmă din notificare.
lead: O aplicație de gardă, din magazine sau direct din browser. HYPHA se instalează din browser, sună pe telefonul tău, deschide problema cu explicația cauzei ei și se confirmă dintr-o atingere.
---
## Din App Store sau Google Play

Aplicația HYPHA este în [App Store](https://apps.apple.com/app/id6844237104) (iPhone) și în [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Arată problemele, cauza lor și gazdele, confirmă o alertă și primește notificări criptate doar pentru telefonul tău. De la versiunea 1.1, fila **Explorare** deschide celelalte pagini ale HYPHA: metrici, jurnale, monitoare, incidente, panouri de control și setări.

La prima pornire, păstrează hypha.s33d.fr sau atinge **Alt server** ca să introduci adresa propriului server, apoi autentifică-te. Restul acestei pagini descrie instalarea din browser.

## Instalează HYPHA

Interfața HYPHA se instalează ca aplicație: o pictogramă pe ecranul de pornire, propria fereastră, deschisă direct pe **Probleme**, scurtături către Probleme și Incidente (apăsare lungă pe pictogramă, pe Android și pe calculatoare).

### Android

1. Deschide https://hypha.s33d.fr în Chrome (sau Edge, Samsung Internet) și autentifică-te.
2. Meniu **⋮** › **Instalează aplicația** (în funcție de versiune: **Adaugă pe ecranul de pornire**). Butonul **Instalează HYPHA** de la **Setări › Profil** face același lucru când browserul îl oferă.
3. Deschide HYPHA din pictograma ei.

### iPhone și iPad (iOS 16.4 sau mai nou)

Pe iPhone și iPad, notificările funcționează doar în aplicația adăugată pe ecranul de pornire, nu într-o filă Safari.

1. Deschide https://hypha.s33d.fr în **Safari**.
2. Butonul **Partajează** › **Adaugă pe ecranul principal** › **Adaugă**.
3. Deschide HYPHA din pictograma nouă, autentifică-te, apoi activează notificările (mai jos).

### Calculator

În Chrome sau Edge, pictograma de instalare apare la capătul barei de adrese (sau meniu › **Instalează HYPHA**). Firefox și Safari pe desktop primesc notificări push și într-o filă, fără instalare.

## Activează notificările pe un dispozitiv

La **Setări › Profil**, în blocul **Notificări push pe acest dispozitiv**:

1. **Activează notificările pe acest dispozitiv**: browserul cere permisiunea; acceptă.
2. **Trimite un test**: în câteva secunde ajunge un mesaj „HYPHA · notificare de test”.

**Dispozitivele mele** listează dispozitivele abonate la contul tău (ultima trimitere reușită, ultima eroare); **Elimină** dezabonează unul. Cel mult zece dispozitive pe persoană. Un dispozitiv aparține unei persoane, nu unui spațiu de lucru: primește canalele fiecărui spațiu de lucru care menționează acea persoană. **Deconectarea** din HYPHA dezabonează dispozitivul, ca un dispozitiv partajat să nu-ți mai primească alertele.

Dacă notificările au fost refuzate o dată, browserul nu mai întreabă: permite-le în setările site-ului (lacătul din bara de adrese sau Setări › Notificări de pe telefon), apoi revino la profilul tău.

## Canalul „Notificări push”

Un administrator creează canalul la **Setări › Canale de notificare** › **Canal nou**, de tip **Notificări push**:

- **Toți membrii spațiului de lucru** sau **Membri aleși**;
- fiecare destinatar primește pe dispozitivele pe care le-a activat; un membru eliminat din spațiul de lucru nu mai primește nimic;
- atașează canalul la monitoare (sau la escaladări) ca pe oricare altul; **Trimite un test** îți spune la câte dispozitive a ajuns testul.

## Notificarea

- **Titlu**: starea, prioritatea și monitorul, de exemplu „Alertă · P1 · Disc aproape plin”; un memento, o escaladare sau un monitor instabil o spun mai întâi.
- **Text**: gazda și mesajul monitorului (cel mult 400 de caractere).
- **Atingerea notificării** deschide HYPHA pe **Probleme**, în spațiul de lucru al problemei, cu **explicația cauzei** dată de IA S33D (când este activată pentru spațiul de lucru).
- **Confirmă** (Android și calculatoare) confirmă problema fără să deschidă aplicația, cu sesiunea browserului tău: niciun token nu este pus în notificare. Ai nevoie cel puțin de rolul **membru** în spațiul de lucru. Dacă sesiunea ta a expirat, notificarea o spune: deschide HYPHA, autentifică-te din nou, apoi confirmă. iPhone și iPad nu afișează butoane pe aceste notificări: atinge-o, apoi confirmă în **Probleme**.
- Revenirea la OK înlocuiește notificarea de alertă; un memento sună din nou pe dispozitiv.

## Confidențialitate și limite

- Mesajul este criptat pentru dispozitiv (RFC 8291) înainte de a pleca: serviciul push al browserului (Google pentru Chrome și Android, Apple, Mozilla, Microsoft) îl transportă fără să-l poată citi.
- Serviciul push păstrează un mesaj 24 de ore cât timp dispozitivul este offline. Dacă o alertă și revenirea ei au loc în acest interval, se livrează doar ultima stare.
- Pe Android, o gardă fiabilă cere ca economisirea bateriei să nu țină browserul în loc (Setări › Aplicații › Chrome › Baterie › Fără restricții).
- Fără rețea, aplicația afișează o pagină „HYPHA este offline”; nu păstrează nicio dată pe dispozitiv, doar fișierele interfeței, reînnoite la fiecare actualizare HYPHA.

## Găzduire proprie

Notificările push cer o cheie VAPID specifică serverului tău:

```bash
docker compose exec api python -m hypha vapid-key
```

Adaugă linia afișată (`HYPHA_VAPID_PRIVATE_KEY=…`) în fișierul `.env`, apoi `docker compose up -d`. Schimbarea acestei chei obligă fiecare utilizator să reactiveze notificările pe dispozitivele lui. `HYPHA_VAPID_SUBJECT` (opțional) dă serviciilor push contactul operatorului (`mailto:` sau `https:`); implicit, adresa publică a HYPHA.

Interfața trebuie servită prin HTTPS cu un certificat în care dispozitivele au încredere (un certificat autosemnat împiedică service worker-ul), iar serverul trebuie să ajungă la serviciile push ale browserelor prin HTTPS (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
