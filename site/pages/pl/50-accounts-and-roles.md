---
id: accounts
path: /pl/docs/accounts-and-roles/
title: Konta, role, klucze i dziennik audytu
nav: Konta i role
section: Administracja
order: 50
updated: 2026-11-19
description: Zarządzaj członkami przestrzeni roboczej HYPHA, ich rolami, kluczami przyjmowania danych i aplikacji oraz dziennikiem audytu.
lead: Cztery role, dwa rodzaje kluczy i zapis każdej zmiany.
---
## Przestrzenie robocze i logowanie

- Na hypha.s33d.fr logujesz się kontem S33D (jednokrotne logowanie). Jedno konto może należeć do kilku przestrzeni roboczych; selektor u góry ekranu przełącza między nimi.
- Przy własnym hostingu konta są lokalne (login i hasło), a można dodać logowanie OpenID Connect.
- Sesja trwa 7 dni.

## Role

| Rola | Może |
|---|---|
| Tylko odczyt (`viewer`) | widzieć wszystko, prosić o wyjaśnienie |
| Członek (`member`) | także: monitory, pulpity, okna serwisowe, incydenty, widoki, testy syntetyczne, SLO, raporty, proponowanie działania |
| Administrator (`admin`) | także: kanały, klucze, członkowie, maskowanie logów, flota, zatwierdzanie działań, strony statusu, publiczne udostępnianie pulpitów |
| Właściciel (`owner`) | wszystko; tylko właściciel może wyznaczyć innego właściciela |

## Zaproszenie

**Ustawienia › Członkowie**: adres e-mail i rola. Zaproszenie staje się aktywne, gdy osoba zaloguje się pod tym adresem. Administrator może w dowolnej chwili zmienić rolę lub usunąć członka.

## Klucze

**Ustawienia › Klucze API**:

| Klucz | Służy do | Nagłówek |
|---|---|---|
| Przyjmowania danych | wysyłania danych: agenci, OpenTelemetry | `X-Hypha-Api-Key` (lub `Authorization: Bearer` dla OTLP) |
| Aplikacji | wywoływania API interfejsu ze skryptu | `X-Hypha-App-Key` |

- Klucz zaczyna się od `hph_`, po którym następuje 40 znaków. Jest pokazywany tylko raz, przy tworzeniu: HYPHA przechowuje wyłącznie jego odcisk.
- Klucz aplikacji działa z rolą osoby, która go utworzyła.
- Klucz przyjmowania danych nie otwiera API interfejsu.
- Klucz unieważnia się jednym kliknięciem; agenci, którzy go używają, są od razu odrzucani. Aby go wymienić, utwórz nowy, zainstaluj go (`HYPHA_FORCE_CONF=1` przy ponownej instalacji), a następnie unieważnij stary.

## Dziennik audytu

**Ustawienia › Audyt** (administrator): trafia tam każdy zapis wykonany przez interfejs lub API: utworzenie, zmiana, usunięcie, potwierdzenie, okno serwisowe, zatwierdzenie lub odrzucenie działania, wysłanie testu, rotacja klucza, logowanie, wylogowanie. Dla każdego: data, autor, obiekt, podsumowanie, stan przed i po, adres IP. Filtry według okresu, autora, typu obiektu, działania i tekstu.

Wpisy są przechowywane przez 13 miesięcy.

## Zużycie

**Ustawienia › Zużycie** pokazuje, dzień po dniu, wiersze logów i ich wolumen, punkty metryk, spany, zdarzenia RUM i odebrane kontrole, a także liczbę hostów, urządzeń i serii oraz najgadatliwsze usługi. Zobacz także [Formuły i rozliczenia](/pl/docs/plans-and-billing/).

## Profil

**Ustawienia › Profil**: Twoje konto, Twoja przestrzeń robocza, jej hosting oraz Twoje preferencje języka (francuski lub angielski) i motywu (ciemny lub jasny), zapisywane w przeglądarce.
