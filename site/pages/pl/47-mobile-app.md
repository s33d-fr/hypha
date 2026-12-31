---
id: mobile
path: /pl/docs/mobile-app/
title: "HYPHA w telefonie: aplikacja instalowana i powiadomienia push"
nav: Aplikacja mobilna
section: Alerty i działania
order: 47
updated: 2026-12-30
description: Zainstaluj HYPHA jako aplikację na Androidzie, na iPhonie (iOS 16.4 lub nowszy) albo na komputerze, włącz powiadomienia push, odbierz alert, przeczytaj przyczynę i potwierdź z poziomu powiadomienia.
lead: Aplikacja dyżurna, ze sklepów albo prosto z przeglądarki. HYPHA instaluje się z przeglądarki, dzwoni na telefonie, otwiera problem z wyjaśnieniem jego przyczyny i jest potwierdzana jednym dotknięciem.
---
## Z App Store lub Google Play

Aplikacja HYPHA jest w [App Store](https://apps.apple.com/app/id6844237104) (iPhone) i w [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Pokazuje problemy, ich przyczynę i hosty, potwierdza alert i odbiera powiadomienia szyfrowane tylko dla Twojego telefonu. Od wersji 1.1 karta **Eksploruj** otwiera pozostałe strony Twojej HYPHA: metryki, logi, monitory, incydenty, pulpity i ustawienia.

Przy pierwszym uruchomieniu zostaw hypha.s33d.fr albo dotknij **Inny serwer**, aby wpisać adres własnego serwera, a potem się zaloguj. Dalsza część tej strony opisuje instalację z przeglądarki.

## Zainstaluj HYPHA

Interfejs HYPHA instaluje się jako aplikacja: ikona na ekranie głównym, własne okno, otwieranie wprost na **Problemach**, skróty do Problemów i Incydentów (długie przytrzymanie ikony, na Androidzie i na komputerach).

### Android

1. Otwórz https://hypha.s33d.fr w Chrome (lub Edge, Samsung Internet) i zaloguj się.
2. Menu **⋮** › **Zainstaluj aplikację** (zależnie od wersji: **Dodaj do ekranu głównego**). Przycisk **Zainstaluj HYPHA** w **Ustawienia › Profil** robi to samo, gdy przeglądarka to oferuje.
3. Otwórz HYPHA z jej ikony.

### iPhone i iPad (iOS 16.4 lub nowszy)

Na iPhonie i iPadzie powiadomienia działają tylko w aplikacji dodanej do ekranu głównego, a nie w karcie Safari.

1. Otwórz https://hypha.s33d.fr w **Safari**.
2. Przycisk **Udostępnij** › **Do ekranu początkowego** › **Dodaj**.
3. Otwórz HYPHA z nowej ikony, zaloguj się, a następnie włącz powiadomienia (poniżej).

### Komputer

W Chrome lub Edge ikona instalacji pojawia się na końcu paska adresu (lub menu › **Zainstaluj HYPHA**). Firefox i Safari na komputerze stacjonarnym również odbierają powiadomienia push w karcie, bez instalacji.

## Włącz powiadomienia na urządzeniu

W **Ustawienia › Profil**, blok **Powiadomienia push na tym urządzeniu**:

1. **Włącz powiadomienia na tym urządzeniu**: przeglądarka prosi o zgodę; zaakceptuj.
2. **Wyślij test**: w ciągu kilku sekund przychodzi „HYPHA · powiadomienie testowe”.

**Moje urządzenia** wylicza urządzenia zapisane na Twoje konto (ostatnia udana wysyłka, ostatni błąd); **Usuń** wypisuje jedno z nich. Najwyżej dziesięć urządzeń na osobę. Urządzenie należy do osoby, a nie do przestrzeni roboczej: odbiera kanały każdej przestrzeni roboczej, która wymienia tę osobę. **Wylogowanie** z HYPHA wypisuje urządzenie, aby współdzielone urządzenie nie odbierało już Twoich alertów.

Jeśli powiadomienia zostały kiedyś odrzucone, przeglądarka nie zapyta ponownie: zezwól na nie w ustawieniach witryny (kłódka na pasku adresu lub Ustawienia › Powiadomienia telefonu), a następnie wróć do swojego profilu.

## Kanał „Powiadomienia push”

Administrator tworzy kanał w **Ustawienia › Kanały powiadomień** › **Nowy kanał**, typ **Powiadomienia push**:

- **Wszyscy członkowie przestrzeni roboczej** lub **Wybrani członkowie**;
- każdy odbiorca otrzymuje powiadomienia na urządzeniach, które włączył; członek usunięty z przestrzeni roboczej nie otrzymuje już niczego;
- podłącz kanał do monitorów (lub eskalacji) jak każdy inny kanał; **Wyślij test** informuje, na ile urządzeń poszedł test.

## Powiadomienie

- **Tytuł**: stan, priorytet i monitor, na przykład „Alert · P1 · Dysk prawie pełny”; przypomnienie, eskalacja lub migoczący monitor mówią o tym na początku.
- **Tekst**: host i komunikat monitora (najwyżej 400 znaków).
- **Dotknięcie powiadomienia** otwiera HYPHA na **Problemach**, w przestrzeni roboczej problemu, z **wyjaśnieniem przyczyny** przez sztuczną inteligencję S33D (gdy jest włączona dla przestrzeni roboczej).
- **Potwierdź** (Android i komputery) potwierdza problem bez otwierania aplikacji, sesją Twojej przeglądarki: do powiadomienia nie trafia żaden token. Potrzebujesz co najmniej roli **członek** w przestrzeni roboczej. Jeśli Twoja sesja wygasła, powiadomienie o tym informuje: otwórz HYPHA, zaloguj się ponownie, a następnie potwierdź. iPhone i iPad nie pokazują przycisków w tych powiadomieniach: dotknij go, a następnie potwierdź w **Problemach**.
- Powrót do OK zastępuje powiadomienie o alercie; przypomnienie ponownie dzwoni na urządzeniu.

## Prywatność i ograniczenia

- Wiadomość jest szyfrowana dla urządzenia (RFC 8291), zanim wyjdzie: usługa push przeglądarki (Google dla Chrome i Androida, Apple, Mozilla, Microsoft) przenosi ją, nie mogąc jej odczytać.
- Usługa push przechowuje wiadomość przez 24 godziny, gdy urządzenie jest offline. Jeśli w tym czasie wystąpi alert i powrót do normy, dostarczany jest tylko ostatni stan.
- Na Androidzie niezawodny dyżur wymaga, aby oszczędzanie baterii nie wstrzymywało przeglądarki (Ustawienia › Aplikacje › Chrome › Bateria › Bez ograniczeń).
- Bez sieci aplikacja pokazuje stronę „HYPHA jest offline”; nie przechowuje na urządzeniu żadnych danych, tylko pliki interfejsu, odnawiane przy każdej aktualizacji HYPHA.

## Własny hosting

Powiadomienia push wymagają klucza VAPID właściwego dla Twojego serwera:

```bash
docker compose exec api python -m hypha vapid-key
```

Dodaj wypisany wiersz (`HYPHA_VAPID_PRIVATE_KEY=…`) do pliku `.env`, a następnie `docker compose up -d`. Zmiana tego klucza zmusza każdego użytkownika do ponownego włączenia powiadomień na jego urządzeniach. `HYPHA_VAPID_SUBJECT` (opcjonalne) podaje usługom push kontakt do operatora (`mailto:` lub `https:`); domyślnie publiczny adres HYPHA.

Interfejs musi być serwowany przez HTTPS z certyfikatem, któremu urządzenia ufają (certyfikat samopodpisany uniemożliwia service worker), a serwer musi docierać przez HTTPS do usług push przeglądarek (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
