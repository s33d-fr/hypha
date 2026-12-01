---
id: logs
path: /pl/docs/logs/
title: Logi
nav: Logi
section: Obserwacja
order: 31
updated: 2026-11-19
description: "Zbieraj, przeszukuj i kontroluj logi w HYPHA: składnia wyszukiwania, fasety, wzorce, tail na żywo, filtry wykluczeń, parsowanie przy wpływie, maskowanie, metryki oparte na logach."
lead: Wszystkie logi floty w jednym miejscu, przeszukiwane jednym wierszem, parsowane i maskowane przy wpływie, z kontrolą nad ich wolumenem.
---
## Skąd pochodzą logi

- **Linux**: dziennik systemd i pliki zadeklarowane w `logs.files`.
- **Windows**: dzienniki zdarzeń (domyślnie System i Application; inne kanały i filtry: zobacz [Windows](/pl/docs/windows/)).
- **Aplikacje**: OpenTelemetry (`/v1/logs`), bezpośrednio lub przez przekaźnik agenta.
- Wiersz JSON jest dekodowany przez agenta: `message` lub `msg`, `level` lub `severity`, reszta jako atrybuty.

Zobacz [konfigurację logów](/pl/docs/configuration/#logi).

{{video:2-journaux}}

## Wyszukiwanie

| Składnia | Efekt |
|---|---|
| `timeout connection` | wiersze zawierające oba słowa (domyślne AND, bez rozróżniania wielkości liter) |
| `"exact phrase"` | fraza bez zmian |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | równość pola; `service:shop*` dla prefiksu |
| `@http.status_code:502` | wartość atrybutu |
| `-service:sshd` | wykluczenie |
| `status:error OR status:critical` | jedno z dwojga |

Statusy: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Strona pokazuje histogram według statusu i fasety: status, usługa, host, źródło oraz, gdy występują, kod i metoda HTTP. Kliknięcie wartości dodaje ją do zapytania.

- **Na żywo**: nowe wiersze przychodzą co 2 sekundy.
- **Kontekst**: wiersze tego samego hosta i usługi wokół danego wiersza.
- **Wzorce**: podobne komunikaty zgrupowane w szablony (liczby, identyfikatory, adresy, ścieżki zastąpione), policzone, z ich udziałem i statusami. Kliknięcie filtruje po wzorcu.
- **Widoki**: wyszukiwanie można zapisać i odnaleźć w menu Widoków.
- **Wyjaśnij**: ze szczegółów wiersza sztuczna inteligencja S33D opisuje, co się dzieje (zobacz [Wyjaśnij i napraw](/pl/docs/explain-and-repair/)).

## Parsowanie przy wpływie

HYPHA parsuje popularne formaty do atrybutów, bez nadpisywania istniejącego atrybutu:

- logi dostępowe uvicorn, nginx i Apache (format combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Wiersz info z kodem HTTP 500 lub wyższym staje się błędem, 400 lub wyższym ostrzeżeniem. Ostrzejszy status, już ustawiony, nigdy nie jest obniżany.

## Filtry wykluczeń i próbkowanie

Logi dostępowe i sondy kondycji często stanowią większość wolumenu. **Ustawienia › Logi** pokazuje wolumen według usługi i hosta oraz ustawia filtry stosowane przy wpływie, przed zapisem:

- **Wyklucz**: wiersze pasujące do zapytania są odrzucane.
- **Próbkuj**: zachowywana jest część wierszy (na przykład 10%), losowana w sposób stabilny.
- O wyniku decyduje pierwszy pasujący filtr; zmień kolejność przeciąganiem.
- Przed zapisem podgląd podaje liczbę wierszy na godzinę, których dotyczy filtr, ich udział w całości i pięć przykładów.
- Błędy i wiersze o większej wadze nigdy nie są odrzucane przez próbkowanie, a jedynie przez jawne wykluczenie według statusu.

Na stronie Logi przycisk **Wyklucz te wiersze** wstępnie wypełnia filtr bieżącym zapytaniem. Odrzucone wiersze nie liczą się do Twojego zużycia.

## Maskowanie danych wrażliwych

Stosowane przy wpływie, przed zapisem, do komunikatu i atrybutów tekstowych. Zamaskowane dane stają się `[masqué:<rule>]`.

| Reguła | Co maskuje | Stan w nowej przestrzeni roboczej |
|---|---|---|
| `secrets` | tokeny Bearer, `password=…`, klucze AWS, GitHub i Slack, klucze HYPHA, JWT, prywatne klucze PEM | włączona |
| `credit_card` | numery kart (sprawdzenie Luhna) | oferowana |
| `iban` | numery IBAN | oferowana |
| `email` | adresy e-mail | oferowana |
| `phone_fr` | francuskie numery telefonów | oferowana |
| `ipv4_public` | publiczne adresy IPv4 | oferowana |
| `fr_nir` | francuskie numery ubezpieczenia społecznego | oferowana |

Administrator włącza reguły i testuje przykładowy tekst w **Ustawienia › Logi**.

## Metryki oparte na logach

Zapytanie o logi może zasilać metrykę: liczbę wierszy lub rozkład atrybutu (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), według grupy. Te metryki są rysowane i objęte alertami jak każda inna i pozostają po upływie retencji logów.

## Błędy aplikacji

Wiersz błędu niosący ślad stosu (Python, Java, Go, Node) lub atrybuty `error.kind` i `error.stack` zasila stronę **Błędy**, wraz z błędami ze śladów i przeglądarek. Zobacz [Ślady](/pl/docs/traces/#ledzenie-b-d-w).

## Retencja

Retencja zależy od formuły: zobacz [cennik](/pl/pricing/). Przy własnym hostingu ustawiasz ją sam.
