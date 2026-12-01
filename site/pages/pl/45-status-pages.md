---
id: status-pages
path: /pl/docs/status-pages/
title: Publiczne strony statusu
nav: Strony statusu
section: Alerty i działania
order: 45
updated: 2026-11-19
description: Opublikuj stronę statusu z HYPHA: komponenty zbudowane z monitorów, testów syntetycznych i SLO, dostępność z 90 dni, incydenty i okna serwisowe.
lead: Publiczna strona, która sama się aktualizuje i nigdy nie pokazuje nazwy maszyny ani wartości wewnętrznej.
---
{{video:6-tableaux-et-statut}}

## Utwórz stronę

**Ustawienia › Strony statusu** (rola administratora):

1. tytuł, opis i krótki adres (`slug`);
2. komponenty, wybrane spośród monitorów, testów syntetycznych, SLO i hostów, ułożone w grupy;
3. publikacja.

Strona znajduje się pod adresem `https://hypha.s33d.fr/status/?p=<slug>`. Podąża za jasnym lub ciemnym motywem odwiedzającego.

## Co pokazuje

- Ogólny baner: sprawna, w stanie degradacji, awaria częściowa, poważna awaria, konserwacja.
- Każdy komponent i jego pasek z ostatnich 90 dni; po najechaniu na dzień widać jego dostępność.
- Trwające incydenty, a potem historia z 90 dni, wraz z ich aktualizacjami publicznymi.
- Aktywne okna serwisowe i te z najbliższych 7 dni.

## Jak obliczany jest stan

| Źródło | Reguła |
|---|---|
| Monitor | OK: sprawny · ostrzeżenie: w stanie degradacji · alert: awaria częściowa, a przy priorytecie P1 poważna awaria |
| Aktywne okno serwisowe | konserwacja |
| Test syntetyczny | jego ostatni wynik |
| SLO | cel niespełniony: awaria częściowa |

Dostępność dzienna jest obliczana jak dla SLO monitora. Strona jest buforowana przez 30 sekund. Nie ujawnia nazwy hosta, wartości ani zapytania: wyłącznie nazwy wybranych przez Ciebie komponentów.

Liczba stron zależy od formuły: zobacz [cennik](/pl/pricing/).
