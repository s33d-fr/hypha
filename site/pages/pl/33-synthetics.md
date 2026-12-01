---
id: synthetics
path: /pl/docs/synthetics/
title: Testy syntetyczne
nav: Testy syntetyczne
section: Obserwacja
order: 33
updated: 2026-11-19
description: "Testy syntetyczne HYPHA: HTTP, TCP, TLS, DNS, ICMP, scenariusze wieloetapowe, SMTP, IMAP, pełny obieg poczty i DNS poczty, z S33D lub z Twoich agentów."
lead: HYPHA w regularnych odstępach testuje Twoje witryny, API i pocztę, z S33D lub z wnętrza Twojej sieci.
---
## Typy testów

| Typ | Co sprawdza |
|---|---|
| `http` | oczekiwany status, oczekiwany tekst, czas trwania, przekierowania, wygaśnięcie certyfikatu |
| `multistep` | scenariusz złożony z kilku żądań, z asercjami i zmiennymi wyciąganymi z jednego kroku do następnego |
| `tcp` | port jest otwarty |
| `ssl` | prezentowany certyfikat (łańcuch, nazwa, wygaśnięcie), także za STARTTLS (SMTP, IMAP, POP3) |
| `dns` | odpowiedź dla rekordu (typ, odpytywany serwer, oczekiwana wartość) |
| `icmp` | odpowiedź na ping |
| `smtp`, `imap` | baner, możliwości, STARTTLS lub TLS zależnie od portu, certyfikat |
| `mail_roundtrip` | uwierzytelnione wysłanie, a następnie pobranie wiadomości przez IMAP; albo przez zewnętrzne echo, którego raport SPF i DKIM jest odczytywany |
| `mail_dns` | MX, SPF (jeden, kwalifikator końcowy, najwyżej 10 wyszukiwań), DMARC, DKIM dla podanych selektorów, listy blokad |

Odstęp: od 30 sekund do 24 godzin; co najmniej 5 minut dla `mail_roundtrip` i `mail_dns`.

## Asercje

Testy `http`, `ssl` i każdy krok `multistep` akceptują asercje:

| Asercja | Przykład |
|---|---|
| `status` | równa się 200 |
| `header` | `content-type` zawiera `json` |
| `body_contains` | treść zawiera `Order confirmed` |
| `json_path` | `$.stock` większe niż 0 |
| `latency_ms` | mniejsze niż 800 |

Operatory: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Scenariusze wieloetapowe

Każdy krok może wyciągnąć wartość (`json_path`, nagłówek lub wyrażenie regularne) i użyć jej później jako `{{name}}` w adresie, nagłówkach lub treści. Przykład: pobierz token, a następnie wywołaj z nim API. Wynik szczegółowo opisuje czas trwania, status i asercje każdego kroku.

## Lokalizacje

- **S33D**: test działa z serwerów S33D, wyłącznie w stronę adresów publicznych.
- **Twoi agenci** (lokalizacja prywatna): test działa z sieci hosta, z adresami wewnętrznymi włącznie. Włącz `synthetics.enabled: true` w agencie; otrzymuje on swoje testy przez kanał sterowania i zwraca wyniki. `max_concurrent` ogranicza testy jednoczesne (domyślnie 4).

Test może działać z kilku lokalizacji; strona testu pokazuje wyniki według lokalizacji, a monitor może alarmować dopiero od zadanej liczby lokalizacji w błędzie. Testy `mail_roundtrip` i `mail_dns` działają wyłącznie z S33D.

## Poczta

Aby monitorować pocztę od końca do końca:

1. `smtp` na każdym MX (port 25) i na submission (587);
2. `imap` na 993;
3. `ssl` ze STARTTLS dla wygaśnięcia certyfikatu;
4. `mail_roundtrip`: dedykowana skrzynka wysyła do siebie wiadomość i ją pobiera; każde uruchomienie usuwa tylko własną wiadomość;
5. `mail_dns` dla każdej Twojej domeny: SPF, DMARC, DKIM i listy blokad.

Hasło skrzynki testowej jest zwracane przez API zamaskowane i nigdy nie jest pokazywane.

## Alertowanie

Szablon **Test syntetyczny w błędzie** alarmuje po N kolejnych niepowodzeniach (domyślnie 2). Certyfikaty zebrane przez testy pojawiają się także na stronie **Certyfikaty**.

## Co liczą formuły

Testy uruchamiane z S33D są liczone według formuły; testy uruchamiane z Twoich agentów nigdy nie są ograniczane. Zobacz [cennik](/pl/pricing/).
