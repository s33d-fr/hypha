---
id: downtimes
path: /pl/docs/downtimes/
title: Zaplanowane okna serwisowe
nav: Okna serwisowe
section: Alerty i działania
order: 42
updated: 2026-11-19
description: Wprowadzaj monitory, hosty lub tagi w okno serwisowe w HYPHA, jednorazowo lub według harmonogramu, bez utraty historii.
lead: W oknie serwisowym HYPHA nadal ocenia i zapisuje, ale nikogo nie powiadamia.
---
## Co robi okno serwisowe

- Objęte monitory są oceniane, a ich stany zapisywane; żadne powiadomienie nie wychodzi.
- Dotknięte grupy noszą w widoku Problemów oznaczenie „okno serwisowe”.
- Po zakończeniu grupa nadal w stanie innym niż OK powiadamia normalnie, jednokrotnie.
- Zdarzenie wyznacza początek i koniec.
- Na stronie statusu komponent w oknie serwisowym to pokazuje.

## Zakres

- **Monitory**: lista albo wszystkie.
- **Tagi**: grupa lub host musi nosić wszystkie podane tagi (`env:preprod`, `role:db`).
- **Grupy**: konkretne grupy (`host:web-02`).

## Czas trwania i cykliczność

- Jednorazowo: teraz na określony czas (1 h, 4 h, 1 dzień lub dowolny), albo między dwiema datami.
- Codziennie, co tydzień (wybrane dni) lub co miesiąc (dzień miesiąca), o danej godzinie, przez określony czas, w wybranej strefie czasowej, do opcjonalnej daty końcowej.

## Gdzie to ustawić

- Strona **Okna serwisowe**: lista (aktywne na początku), tworzenie z podglądem dotkniętych monitorów.
- Strona hosta: **Wprowadź okno serwisowe** (1 h, 4 h, 1 dzień, dowolne).
- Strona monitora i wiersz widoku Problemów.
- Przez API: `POST /api/v1/downtimes` z `{"duration_s": 3600, …}` startuje od razu (zobacz [API](/pl/docs/api/)).
