---
id: alerts
path: /pl/docs/alerts-and-channels/
title: Alerty, widok Problemów i kanały powiadomień
nav: Alerty i kanały
section: Alerty i działania
order: 41
updated: 2026-12-19
description: "Widok Problemów HYPHA, potwierdzanie, priorytety, eskalacje, kanały powiadomień (e-mail, powiadomienia push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) i narzędzia do obsługi zgłoszeń: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
lead: Jedna lista tego, co jest nie tak, posortowana według priorytetu, oraz powiadomienia, które docierają tam, gdzie pracuje zespół.
---
## Widok Problemów

Na górze paska bocznego **Problemy** wylicza każdą grupę monitorów przestrzeni roboczej, która nie jest OK, posortowaną według priorytetu, a potem wieku. Liczba niepotwierdzonych problemów pozostaje widoczna na pasku bocznym.

Dla każdego wiersza: priorytet, stan, monitor, grupa, host, wartość, czas trwania, potwierdzenie, ostatnie powiadomienie. Działania:

- **Potwierdź**, z komentarzem: ponowne powiadomienia i eskalacje ustają; powrót do OK zdejmuje potwierdzenie. Zaznaczenie wielokrotne potwierdza zbiorczo.
- **Wyjaśnij**: sztuczna inteligencja S33D opisuje prawdopodobną przyczynę (zobacz [Wyjaśnij i napraw](/pl/docs/explain-and-repair/)).
- **Wprowadź okno serwisowe** (zobacz [Okna serwisowe](/pl/docs/downtimes/)).
- **Otwórz incydent**, wstępnie wypełniony monitorem, grupą i ich historią (zobacz [Incydenty](/pl/docs/incidents/)).

Filtry: priorytet, stan, potwierdzone lub nie, wstrzymane przez okno serwisowe lub zależność, tekst swobodny.

## Priorytety

| Priorytet | Kolor | Sugerowane użycie |
|---|---|---|
| P1 | czerwony | usługa niedostępna dla klientów |
| P2 | pomarańczowy | awaria narastająca lub dotykająca funkcji |
| P3 | żółty | degradacja do obsłużenia w ciągu dnia |
| P4 | niebieski | do zaplanowania |
| P5 | szary | informacja |

## Kanały powiadomień

**Ustawienia › Kanały powiadomień** (rola administratora). Każdy kanał ma przycisk **Wyślij test**.

| Kanał | Ustawienia |
|---|---|
| E-mail | jeden lub kilka adresów; zwykła wiadomość HTML ze stanem, wartością, progiem, linkiem do monitora i do wyjaśnienia oraz ostatnimi wierszami logów hosta |
| Powiadomienia push | wszyscy członkowie przestrzeni roboczej lub wybrani członkowie; powiadomienie na telefonach i komputerach, które włączyli, z linkiem do problemu i jego wyjaśnienia oraz przyciskiem **Potwierdź** (zobacz [Aplikacja mobilna](/pl/docs/mobile-app/)) |
| Webhook | adres i nagłówki; treść JSON `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | adres webhooka przychodzącego |
| Telegram | token bota i identyfikator czatu |
| ntfy | serwer, temat, opcjonalny token |
| PagerDuty | klucz routingu (Events API v2): wyzwolenie, a potem rozwiązanie |
| Opsgenie | klucz API i region (EU lub US): utworzenie, a potem zamknięcie |
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | narzędzia do obsługi zgłoszeń, podłączane w Ustawienia › Zarządzanie zgłoszeniami (zobacz niżej) |

Każda wysyłka ma 10 sekund na powodzenie i dwie ponowne próby. Sekrety kanału (tokeny, klucze, nagłówki) nigdy nie są pokazywane ponownie.

Powiadomienia SMS, planowane dla formuł Pro i Entreprise (0,10 € netto za sztukę), nie są jeszcze otwarte.

### Narzędzia do obsługi zgłoszeń

Ustawienia › **Zarządzanie zgłoszeniami** łączy GLPI, ServiceNow, Jira (Cloud lub Data Center, w tym Jira Service Management), iTop, Znuny (lub społecznościowy OTRS) i Redmine. HYPHA otwiera w nich trzy rodzaje zgłoszeń:

- **Problemy**: narzędzie dodaje się jako kanał do monitorów, które mają otwierać zgłoszenia. Jedno zgłoszenie na monitor i grupę, dopóki nie zostanie rozwiązane. Domyślnie otwiera je tylko alert; ustawienie „Ostrzeżenie i alarm” dodaje ostrzeżenia i brak danych.
- **Zgłoszone incydenty**: pole **Incydenty** przy narzędziu otwiera w nim zgłoszenie dla każdego zgłoszonego incydentu (zobacz [Incydenty](/pl/docs/incidents/)), bez względu na jego wagę. Każda zmiana statusu dopisuje notatkę; rozwiązanie incydentu rozwiązuje zgłoszenie. Zgłoszenia incydentu są pokazywane na jego stronie.
- **Okna serwisowe**: z polem okien serwisowych każde zaplanowane okno serwisowe staje się **zmianą** (zobacz [Okna serwisowe](/pl/docs/downtimes/)), z jego przedziałem czasu. Edycja dopisuje notatkę; koniec okna lub usunięcie okna serwisowego zamyka zmianę (ServiceNow i iTop: tylko notatka, zamknięcie zmiany należy do ich procesu zarządzania zmianami). Okno serwisowe, które już minęło w chwili utworzenia, niczego nie otwiera; okno cykliczne otwiera jedną zmianę.

Tytuł zawiera stabilne odniesienie (`[HYPHA-1a2b3c4d5e]`), zapisywane też w polu korelacji ServiceNow i jako etykieta Jira. Kolejne powiadomienia (przypomnienie, eskalacja, niestabilność, ponowienie) dopisują notatkę w otwartym zgłoszeniu. Przy powrocie do normy HYPHA rozwiązuje zgłoszenie, a następnie odczytuje je ponownie: rozwiązanie, którego narzędzie nie przyjęło, jest pokazywane jako błąd.

**Śledzenie**: co dwie minuty HYPHA ponownie odczytuje każde otwarte zgłoszenie. Numer, stan i osoba przypisana są pokazywane przy problemie, przy incydencie oraz w Ustawienia › Zarządzanie zgłoszeniami. Zgłoszenie zamknięte ręcznie w narzędziu nigdy nie zamyka alertu; powrót do normy, którego nie udało się przekazać, jest nadrabiany przy tym odczycie.

Nic nie ginie, gdy narzędzie jest nieosiągalne: żądanie czeka w kolejce HYPHA i jest ponawiane po 1, 2, 5, 15, 30, a potem 60 minutach (lub po czasie wskazanym przez narzędzie) przez 24 godziny. Przed każdym utworzeniem HYPHA szuka odniesienia w narzędziu: wysyłka przerwana po utworzeniu przejmuje istniejące zgłoszenie zamiast otwierać drugie. **Wyślij test** otwiera zgłoszenie, zapisuje w nim notatkę i od razu je rozwiązuje.

| Narzędzie | Dostęp | Co robi HYPHA |
|---|---|---|
| GLPI | adres REST API (`apirest.php`), token aplikacji, token API użytkownika (Preferences › Remote access keys), najlepiej konto usługowe z profilem Technician | zgłoszenie (incydent lub wniosek), komentarze, rozwiązanie (stan „Rozwiązane”); okno serwisowe jako zmiana, rozwiązana na końcu. Pilność według priorytetu monitora. Opcjonalnie: jednostka, kategoria ITIL, źródło zgłoszenia |
| ServiceNow | adres instancji, konto i hasło lub klient OAuth; rola itil | incydent, notatki robocze, konfigurowalny stan i kod rozwiązania (pusty kod: aktywny kod instancji); okno serwisowe jako wniosek o zmianę (`change_request`, konfigurowalny typ), notatka na końcu |
| Jira | adres witryny, token API (Cloud) lub osobisty token dostępu (Data Center), klucz projektu | zgłoszenie wybranego typu (opcjonalne typy dla incydentów i okien serwisowych), komentarze, przejście do stanu zakończonego |
| iTop | adres, konto z profilem „REST Services User”, organizacja, zespół i agent | wniosek użytkownika (lub incydent, konfigurowalna klasa), dziennik prywatny; przy powrocie do normy przypisanie do zespołu i agenta (iTop nie rozwiązuje nowego wniosku), a potem rozwiązanie; okno serwisowe jako zmiana normalna, notatka na końcu, zamknięcie pozostawione procesowi zarządzania zmianami |
| Znuny | adres kończący się na `/otrs`, agent i hasło, istniejący użytkownik klienta, usługa sieciowa zaimportowana z szablonu GenericTicketConnectorREST | zgłoszenie w wybranej kolejce z artykułem wewnętrznym, potem artykuły wewnętrzne, konfigurowalny stan zamknięcia („closed successful”); okno serwisowe jako zgłoszenie wybranego typu. Ponowne odczyty przechodzą przez sesję Znuny: hasło nigdy nie pojawia się w adresie |
| Redmine | adres, klucz API (włączona usługa sieciowa REST), projekt | zagadnienie wybranego trackera, notatki, stan zamknięty; okno serwisowe jako zagadnienie z datami okna |

GLPI, iTop, Znuny i Redmine przyjmują adres http dla narzędzia w twojej sieci; ServiceNow i Jira wymagają https. Narzędzie w sieci prywatnej jest osiągane tylko wtedy, gdy przestrzeń robocza dopuszcza cele prywatne (własny hosting).

Sprawdzone w grudniu 2026 z Jira Cloud, instancją deweloperską ServiceNow (konto wyłącznie z rolą itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 i Redmine 6.1.7: w każdym test kanału, zgłoszony incydent otwarty, a potem rozwiązany, okno serwisowe otwarte jako zmiana, a potem zamknięte, przypisanie wykonane w narzędziu i odczytane ponownie. Jira: prawdziwy alert otworzył zgłoszenie w 30 sekund, a zgłoszenie zamknięte ręcznie zostało odczytane ponownie bez zamykania alertu. ServiceNow: „Solution provided” już nie istnieje w tej instancji; gdy pole zostaje puste, kod rozwiązania jest brany spośród kodów, które instancja przyjmuje.

## Eskalacje

W opcjach monitora: jeśli grupa pozostaje w stanie innym niż OK i niepotwierdzona po upływie czasu (na przykład 15 minut), HYPHA powiadamia inne kanały, z ich własnym komunikatem. Kilka kroków może następować po sobie.

## Raporty cykliczne

**Ustawienia › Raporty** wysyła e-mailem, według wybranego harmonogramu:

- **podsumowanie**: dostępność hostów, alerty według priorytetu, najgłośniejsze monitory, czas trwania problemów, SLO, incydenty, hosty, które się pojawiły lub zniknęły, oczekujące aktualizacje bezpieczeństwa, certyfikaty do odnowienia w ciągu 30 dni;
- **stan SLO**;
- **pulpit** wyrenderowany jako wartości i małe wykresy.

Każdy raport ma podgląd i przycisk wyślij teraz.
