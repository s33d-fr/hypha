---
id: alerts
path: /pl/docs/alerts-and-channels/
title: Alerty, widok Problemów i kanały powiadomień
nav: Alerty i kanały
section: Alerty i działania
order: 41
updated: 2026-11-21
description: "Widok Problemów HYPHA, potwierdzanie, priorytety, eskalacje i trzynaście kanałów powiadomień: e-mail, powiadomienia push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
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
| GLPI | adres REST API, token aplikacji i token API użytkownika: zgłoszenie otwierane przy alercie, rozwiązywane przy powrocie do normy (zobacz niżej) |

Każda wysyłka ma 10 sekund na powodzenie i dwie ponowne próby. Sekrety kanału (tokeny, klucze, nagłówki) nigdy nie są pokazywane ponownie.

Powiadomienia SMS, planowane dla formuł Pro i Entreprise (0,10 € netto za sztukę), nie są jeszcze otwarte.

### Kanał GLPI

Alert otwiera zgłoszenie w [GLPI](https://glpi-project.org) przez jego REST API (`apirest.php`); powrót do normy je rozwiązuje.

- **Alert** (ALERT, WARN, brak danych): otwierane jest zgłoszenie, zatytułowane monitorem i grupą, po których następuje stabilne odniesienie (`[HYPHA-1a2b3c4d5e]`); jego pilność zależy od priorytetu monitora (P1 bardzo wysoka do P5 bardzo niska). Dopóki to zgłoszenie nie jest rozwiązane, przypomnienia, eskalacje i pogorszenia dodają do niego **komentarz** (follow-up) zamiast otwierać kolejne zgłoszenie.
- **Powrót do normy**: komentarz „przywrócono”, a następnie **rozwiązanie**: zgłoszenie przechodzi w stan „Rozwiązane” (zamykanie pozostaje po stronie GLPI i jego reguły akceptacji).
- **Wyślij test**: zgłoszenie otwarte, a od razu potem rozwiązane.

Ustawienia: adres (`https://your-glpi/apirest.php` lub adres GLPI, uzupełniany automatycznie), **token aplikacji** (Setup › General › API: włącz REST API, a następnie klient API z jego tokenem) i **token API użytkownika** (Preferences › Remote access keys), najlepiej konta usługowego z profilem Technician (uprawnionego do tworzenia zgłoszeń oraz dodawania komentarzy i rozwiązań). Opcjonalnie: typ (incydent lub żądanie), jednostka (entity), kategoria ITIL, źródło żądania (identyfikatory liczbowe GLPI). API jest osiągane wyłącznie tokenami: bez loginu i hasła. Sesja jest otwierana, a potem zamykana przy każdej wysyłce. GLPI w sieci prywatnej jest osiągany tylko wtedy, gdy przestrzeń robocza dopuszcza cele prywatne (własny hosting).

Przetestowano z GLPI 12.0.2 (obraz oficjalny, MariaDB 11.4): zgłoszenie otwarte z pilnością „bardzo wysoka” dla monitora P1, komentarz dodany przez przypomnienie, komentarz i rozwiązanie przy powrocie do normy (stan „Rozwiązane”), test kanału, token odrzucony (błąd `ERROR_GLPI_LOGIN_USER_TOKEN` pokazany bez zmian).

## Eskalacje

W opcjach monitora: jeśli grupa pozostaje w stanie innym niż OK i niepotwierdzona po upływie czasu (na przykład 15 minut), HYPHA powiadamia inne kanały, z ich własnym komunikatem. Kilka kroków może następować po sobie.

## Raporty cykliczne

**Ustawienia › Raporty** wysyła e-mailem, według wybranego harmonogramu:

- **podsumowanie**: dostępność hostów, alerty według priorytetu, najgłośniejsze monitory, czas trwania problemów, SLO, incydenty, hosty, które się pojawiły lub zniknęły, oczekujące aktualizacje bezpieczeństwa, certyfikaty do odnowienia w ciągu 30 dni;
- **stan SLO**;
- **pulpit** wyrenderowany jako wartości i małe wykresy.

Każdy raport ma podgląd i przycisk wyślij teraz.
