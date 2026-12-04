---
id: incidents
path: /ro/docs/incidents/
title: Incidente și analize post-mortem
nav: Incidente
section: Alertare și acțiune
order: 43
updated: 2026-11-19
description: Declară și urmărește un incident în HYPHA, păstrează-i cronologia, informează publicul, apoi lasă IA-ul S33D să redacteze schița analizei post-mortem.
lead: Declari, urmărești, închei, înveți. Cronologia se completează singură, iar IA-ul scrie prima schiță a analizei post-mortem.
---
## Declară un incident

- Din vizualizarea Probleme: **Deschide un incident** pe o alertă. Titlul, severitatea (preluată din prioritate) și legătura către monitor sunt completate, iar cronologia începe cu istoricul grupului.
- Din pagina **Incidente**: titlu, severitate de la 1 la 5, responsabil, impact asupra clienților.

Fiecare incident primește un număr în cadrul spațiului de lucru.

## Urmărire

- **Starea** și **severitatea** pot fi modificate; fiecare modificare intră în cronologie.
- **Cronologie**: notele echipei, actualizările publice și, cât timp incidentul este deschis, fiecare schimbare de stare a monitoarelor legate.
- **Legături** către monitoare, gazde, servicii.
- **Grafice** ale monitoarelor legate pe durata incidentului.
- **Notificări**: crearea și schimbările de stare merg către canalele de incidente ale spațiului de lucru.

## Informează publicul

Leagă incidentul de una sau mai multe [pagini de stare](/ro/docs/status-pages/): titlul, starea și actualizările lui publice apar acolo, fără nicio dată internă.

## Analiza post-mortem

Fila **Post-mortem**, butonul **Schiță cu IA**. HYPHA adună cronologia, alertele legate și jurnalele de erori ale gazdelor vizate pe durata incidentului, apoi modelul S33D scrie în Markdown:

- rezumat, impact, cronologie;
- cauza principală;
- ce a mers, ce nu;
- acțiuni, sub formă de tabel: acțiune, responsabil, termen.

Textul rămâne editabil. Redactarea este înregistrată în cronologie. Numărul de schițe IA depinde de formulă: vezi [prețuri](/ro/pricing/).
