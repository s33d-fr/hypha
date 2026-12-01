---
id: incidents
path: /pl/docs/incidents/
title: Incydenty i postmortemy
nav: Incydenty
section: Alerty i działania
order: 43
updated: 2026-11-19
description: Zgłaszaj i śledź incydent w HYPHA, prowadź jego oś czasu, informuj publiczność, a potem zleć sztucznej inteligencji S33D przygotowanie szkicu postmortemu.
lead: Zgłoś, śledź, rozwiąż, wyciągnij wnioski. Oś czasu wypełnia się sama, a AI pisze pierwszy szkic postmortemu.
---
## Zgłoszenie incydentu

- Z widoku Problemów: **Otwórz incydent** na alercie. Tytuł, waga (wzięta z priorytetu) i link do monitora są wypełnione, a oś czasu zaczyna się od historii grupy.
- Ze strony **Incydenty**: tytuł, waga od 1 do 5, dowodzący, wpływ na klientów.

Każdy incydent otrzymuje numer w obrębie przestrzeni roboczej.

## Śledzenie

- **Status** i **waga** można zmieniać; każda zmiana trafia na oś czasu.
- **Oś czasu**: notatki zespołu, aktualizacje publiczne oraz, dopóki incydent jest otwarty, każda zmiana stanu powiązanych monitorów.
- **Linki** do monitorów, hostów, usług.
- **Wykresy** powiązanych monitorów w czasie trwania incydentu.
- **Powiadomienia**: utworzenie i zmiany statusu trafiają do kanałów incydentów przestrzeni roboczej.

## Informowanie publiczności

Powiąż incydent z jedną lub kilkoma [stronami statusu](/pl/docs/status-pages/): jego tytuł, status i aktualizacje publiczne pojawiają się tam, bez żadnych danych wewnętrznych.

## Postmortem

Karta **Postmortem**, przycisk **Szkic z AI**. HYPHA zbiera oś czasu, powiązane alerty i logi błędów dotkniętych hostów z czasu incydentu, a następnie model S33D pisze w Markdown:

- podsumowanie, wpływ, oś czasu;
- przyczyna źródłowa;
- co zadziałało, a co nie;
- działania, w tabeli: działanie, właściciel, termin.

Tekst pozostaje edytowalny. Przygotowanie szkicu jest zapisywane na osi czasu. Liczba szkiców AI zależy od formuły: zobacz [cennik](/pl/pricing/).
