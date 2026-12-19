---
id: privacy
kind: page
path: /pl/privacy/
title: Polityka prywatności HYPHA
updated: 2026-12-19
description: "Jak S33D przetwarza dane osobowe w usłudze HYPHA: dane konta i rozliczeń, dane monitorowania klientów, okresy retencji, podmioty przetwarzające, hosting we Francji, prawa osób, których dane dotyczą."
lead: "HYPHA jest hostowana przez S33D na własnej infrastrukturze, we Francji. Ta strona mówi, jakie dane przetwarzamy, po co, jak długo, z kim i jak skorzystać ze swoich praw. Wersja z 17 grudnia 2026. To tłumaczenie na język polski udostępniono dla wygody; wiążąca jest wersja francuska."
---
> Tłumaczenie udostępnione dla wygody. Wiążąca jest wyłącznie wersja francuska.

## 1. Kto przetwarza Twoje dane

**S33D**, francuska spółka SARL z kapitałem zakładowym 1000 €, rejestr handlowy w Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Francja. Kontakt w każdej sprawie dotyczącej Twoich danych: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D działa w dwóch rolach:

| Dane | Rola S33D |
|---|---|
| Konta, członkowie, rozliczenia, wsparcie, bezpieczeństwo oraz pomiary witryny i interfejsu | **administrator danych** |
| Dane monitorowania wysyłane przez klientów (metryki, logi, ślady, inwentarz, zdarzenia) | **podmiot przetwarzający** na rzecz klienta, który jest administratorem danych |

Przy własnym hostingu (formuła Libre) S33D nie otrzymuje żadnych danych: wszystko zostaje na serwerze klienta.

## 2. Dane, których administratorem jest S33D

| Dane | Cel | Podstawa prawna | Retencja |
|---|---|---|---|
| Konto: identyfikator, adres e-mail, nazwa, data ostatniego logowania | utworzenie i zabezpieczenie dostępu, powiązanie z przestrzeniami roboczymi | wykonanie umowy | dopóki istnieje konto; usunięcie na żądanie, albo w ciągu 25 godzin od usunięcia Twojego konta S33D |
| Przestrzenie robocze: członkostwo, rola, zaproszenia | zarządzanie uprawnieniami w przestrzeni roboczej | wykonanie umowy | dopóki istnieje przestrzeń robocza; Twoje członkostwo kończy się wraz z kontem |
| Sesja: ciasteczko `hypha_session`, adres IP i przeglądarka sesji | utrzymanie zalogowania | wykonanie umowy | 7 dni |
| Sesja aplikacji na iOS i Androida: token logowania przechowywany w pęku kluczy (iOS) lub w zaszyfrowanej pamięci (Android) urządzenia, adres IP i wersja aplikacji | utrzymanie zalogowania w aplikacji | wykonanie umowy | 90 dni, odnawiane, dopóki aplikacja jest używana; usuwana po wylogowaniu |
| Powiadomienia na urządzeniu: token urządzenia (aplikacja) lub adres subskrypcji (przeglądarka), klucze szyfrowania powiadomień, język | wysyłanie wybranych przez Ciebie alertów | wykonanie umowy | dopóki powiadomienia są włączone; usuwane, gdy tylko Apple, Google lub wydawca przeglądarki zgłosi, że urządzenie zniknęło |
| Dziennik audytu: autor, działanie, obiekt, data, adres IP, przeglądarka | bezpieczeństwo, dowód zmian | prawnie uzasadniony interes | 13 miesięcy; po usunięciu konta Twoje wpisy tracą Twoje imię i nazwisko, adres IP i przeglądarkę |
| Rozliczenia: nazwa firmy, e-mail rozliczeniowy, kraj, numer VAT, subskrypcja, zużycie, faktury | rozliczanie formuł płatnych | wykonanie umowy, obowiązek prawny | 10 lat dla dokumentów księgowych |
| Korespondencja ze wsparciem | odpowiadanie na zgłoszenia | wykonanie umowy, prawnie uzasadniony interes | 3 lata od ostatniej wymiany |
| Techniczne logi serwera: adres IP, data, żądana strona, przeglądarka | bezpieczeństwo i prawidłowe działanie usługi | prawnie uzasadniony interes, obowiązek prawny | najwyżej 1 rok |
| Pomiary interfejsu: odsłony stron, czasy ładowania, błędy JavaScript, bez parametrów adresu | naprawianie wolnych miejsc i błędów w interfejsie | prawnie uzasadniony interes | 30 dni |
| Pomiar aplikacji iOS i Android, po wyrażeniu przez ciebie zgody: otwierane ekrany, gesty, błędy i awarie, wywołania hypha.s33d.fr (adres bez parametrów, status, czas trwania), numer twojego konta, model urządzenia i wersja systemu | naprawianie problemów aplikacji | zgoda, którą możesz wycofać w dowolnej chwili w Ustawieniach aplikacji | 30 dni |

Konto S33D służy do logowania do kilku usług S33D. Jeśli wybierzesz logowanie przez Google, Microsoft, Apple, Facebook lub GitHub, S33D otrzymuje od tego dostawcy wyłącznie Twój identyfikator, zweryfikowany adres e-mail i nazwę; nigdy nie ma dostępu do Twojego hasła.

S33D niczego nie sprzedaje i nie wykorzystuje danych do celów reklamowych.

## 3. Dane monitorowania

Dane, które klient wysyła do Usługi, mogą zawierać dane osobowe: nazwy użytkowników lub adresy IP w logach, adresy e-mail, nazwy maszyn, atrybuty śladów, adresy stron oglądanych przez odwiedzających witrynę śledzoną przez RUM. W odniesieniu do tych danych:

- **klient jest administratorem danych**: wybiera, co wysyła, informuje zainteresowane osoby i odpowiada na ich żądania;
- **S33D jest podmiotem przetwarzającym**: przetwarza te dane wyłącznie w celu świadczenia Usługi, zgodnie z konfiguracją klienta, na podstawie punktu 13 [warunków sprzedaży](/pl/terms/); formuła Entreprise obejmuje podpisaną umowę powierzenia przetwarzania danych;
- wyjaśnienia i postmortemy pisze model AI S33D, na jego własnych serwerach we Francji. Dane wysyłane do modelu nie trafiają do żadnego dostawcy AI i nie służą do trenowania modelu;
- klient dysponuje narzędziami do ograniczania tego, co wysyła: maskowanie przy wpływie (reguła `secrets` domyślnie włączona; karty, IBAN-y, e-maile, numery telefonów, publiczne adresy IP, numery ubezpieczenia społecznego według wyboru), filtry wykluczeń, wiersze odrzucane przez agenta przed jakąkolwiek wysyłką.

### Okresy retencji

Okres wyświetlania zależy od formuły; dane są następnie usuwane przy regularnym czyszczeniu bazy danych, pokazanym w ostatniej kolumnie.

| Dane | Découverte | Pro i Entreprise | Usuwane najpóźniej |
|---|---|---|---|
| Logi i ślady | 3 dni | 15 dni; 30 lub 90 dni z opcją wydłużonej retencji | 16 dni po odebraniu; z opcją 31 lub 91 dni |
| Metryki w pełnej rozdzielczości | 1 dzień | 15 dni | 16 dni |
| Metryki 5-minutowe | 30 dni | 92 dni | 93 dni |
| Metryki godzinne | niepokazywane | 15 miesięcy | 16 miesięcy |
| Zapytania do baz danych (DBM) | 15 dni | 15 dni | 16 dni |
| Zdarzenia RUM monitorowanych witryn | 30 dni | 30 dni | 31 dni |
| Sesje użytkowników monitorowanych witryn i aplikacji | 30 dni od ostatniej wizyty | 30 dni od ostatniej wizyty | 31 dni od ostatniej wizyty |
| Procesy, połączenia sieciowe, kontenery | 3 dni | 3 dni | 4 dni |
| Wyniki kontroli | 30 dni | 30 dni | 31 dni |
| Wyniki testów syntetycznych | 92 dni | 92 dni | 93 dni |
| Zdarzenia i zmiany stanu alertów | 13 miesięcy | 13 miesięcy | 14 miesięcy |
| Inwentarz sprzętu i oprogramowania | ostatni raport każdego hosta | ostatni raport każdego hosta | po usunięciu hosta lub przestrzeni roboczej |

Ustawienia przestrzeni roboczej (monitory, pulpity, kanały, incydenty) są przechowywane, dopóki istnieje przestrzeń robocza. Na żądanie właściciela przestrzeń robocza i jej dane są usuwane bez czekania na te terminy, z zastrzeżeniem dokumentów rozliczeniowych.

Gdy usuniesz swoje konto S33D, HYPHA w normalnych warunkach w ciągu 25 godzin usuwa Twoje konto i każdą przestrzeń roboczą bez innych członków, wraz z jej danymi. Przestrzeń wspólna zostaje dla pozostałych członków: jeśli nie ma innego właściciela, staje się nim najdłużej obecny administrator; utworzone przez Ciebie klucze API są usuwane, a Twój adres zostaje zastąpiony neutralną wzmianką w incydentach i w dzienniku audytu. Kanały powiadomień pozostają takie, jak skonfigurowano je w przestrzeni. Dokumenty rozliczeniowe są przechowywane 10 lat, bez nazwy firmy, adresu e-mail do faktur ani numeru VAT.

## 4. Odbiorcy i podmioty przetwarzające

Dane są dostępne wyłącznie dla pracowników S33D, którzy potrzebują ich do Usługi, oraz dla członków przestrzeni roboczej zgodnie z ich rolą. S33D korzysta z następujących podmiotów przetwarzających:

| Podmiot przetwarzający | Rola | Dane | Lokalizacja |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | płatność i rozliczanie formuł płatnych | tożsamość rozliczeniowa, e-mail, kraj, numer VAT, metoda płatności (wprowadzana u Stripe), kwoty | Irlandia; możliwe przekazania do Stanów Zjednoczonych, objęte standardowymi klauzulami umownymi Komisji Europejskiej |
| OVH SAS | hosting dwóch serwerów przekaźnikowych poczty S33D | e-maile z powiadomieniami i raportami (adres odbiorcy, treść alertu) | Francja |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) i wydawca przeglądarki (Google, Mozilla, Apple, Microsoft) | dostarczanie powiadomień na iPhone'a, iPada, telefon z Androidem lub do przeglądarki | token urządzenia i powiadomienie zaszyfrowane end-to-end, którego nie mogą odczytać; na iPhonie i iPadzie wyświetla się ogólny tekst („Nowe powiadomienie. Otwórz HYPHA, aby je przeczytać.”), jeśli urządzenie nie może go odszyfrować | Stany Zjednoczone; przekazywanie objęte standardowymi klauzulami umownymi Komisji Europejskiej |

Żaden inny podmiot przetwarzający nie otrzymuje danych z Usługi: żadnego narzędzia pomiaru oglądalności, żadnej sieci reklamowej, żadnego dostawcy AI. Powiadomienia SMS, zapowiedziane jako wkrótce, spowodują aktualizację tej listy przed ich otwarciem.

Kanały powiadomień konfigurowane przez klienta (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhooki) i jego narzędzia do obsługi zgłoszeń (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) otrzymują alerty, a jeśli klient tak zdecyduje, także jego zgłoszone incydenty i okna serwisowe, na polecenie klienta; są to jego własni dostawcy. HYPHA odczytuje też w tych narzędziach do obsługi zgłoszeń stan i osobę przypisaną zgłoszeń, które otworzył. Podobnie konektory chmurowe czytają konta wskazane przez klienta, z jego własnych agentów.

S33D może ujawnić dane organom, które się o nie zwracają w ramach prawnych.

## 5. Hosting i przekazywanie

Usługa i jej dane są hostowane na własnej infrastrukturze S33D, we Francji. Jedyne możliwe przekazania poza Unię Europejską to przekazania Stripe, opisane powyżej, oraz te, które klient wywołuje, wybierając kanał powiadomień zlokalizowany poza Unią.

## 6. Bezpieczeństwo

S33D szyfruje wymianę danych (HTTPS), przechowuje wyłącznie odcisk kluczy API, zapisuje każdą zmianę w dzienniku audytu, rozdziela dane według przestrzeni roboczej i stosuje środki opisane na stronie [Bezpieczeństwo](/pl/docs/security/). Żaden środek nie usuwa całego ryzyka: S33D informuje klienta o każdym naruszeniu ochrony danych osobowych, które go dotyczy, bez zbędnej zwłoki.

## 7. Ciasteczka i pamięć przeglądarki

| Nazwa | Typ | Cel | Czas |
|---|---|---|---|
| `__Host-hypha_session` | ciasteczko, niezbędne | logowanie do interfejsu | 7 dni |
| `__Host-hypha_oidc` | ciasteczko, niezbędne | ochrona logowania kontem S33D | 10 minut |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | pamięć lokalna | wybrany język, motyw, menu i odświeżanie | dopóki ich nie wyczyścisz |
| `hypha_rum_sid` | pamięć sesji | pomiar wydajności interfejsu | 30 minut bezczynności i zamknięcie karty |
| `hypha_sid` | ciasteczko, pomiar oglądalności (po wyrażeniu przez ciebie zgody) | powiązanie oglądanych przez ciebie stron interfejsu z żądaniami odebranymi przez serwer | 30 minut bezczynności |

Żadnych ciasteczek reklamowych ani z sieci społecznościowych. Strona płatności Stripe ustawia własne ciasteczka, podlegające polityce Stripe.

Skrypt RUM, który klient umieszcza na własnych witrynach, ustawia ciasteczko `hypha_sid`: losowo wygenerowany identyfikator sesji, usuwany po 30 minutach bezczynności, który odnajdują logi dostępu serwera klienta (opcja `data-cookie="false"` je wyłącza). Rejestruje oglądane strony, kliknięcia (nazwa elementu, nigdy wpisana wartość) i wywołania sieciowe (adres bez parametrów, status, czas trwania) oraz domyślnie usuwa parametry adresu. SDK dla Androida i iOS rejestrują te same dane w aplikacjach klienta. Sesje odtworzone z logów dostępu nigdy nie przechowują wartości ciasteczka: tylko odcisk obliczony z użyciem sekretu właściwego dla przestrzeni roboczej. Klient informuje swoich odwiedzających o tym pomiarze i uzyskuje ich zgodę, gdy wymaga tego prawo. Gdy klient wysyła dzienniki dostępu swoich serwerów, strona z oglądalnością liczy też odwiedziny jego witryn i ich źródło: odcisk adresu i przeglądarki, obliczony z tym samym sekretem, służy do tego najwyżej cztery dni, potem zostają tylko liczby dzienne. S33D liczy w ten sposób odwiedziny hypha.s33d.fr.

## 8. Twoje prawa

Przysługuje Ci prawo dostępu, sprostowania, usunięcia, ograniczenia przetwarzania, przenoszenia i sprzeciwu oraz prawo do wydania wytycznych co do losu Twoich danych po Twojej śmierci. Napisz na adres [contact@s33d.fr](mailto:contact@s33d.fr); odpowiadamy w ciągu jednego miesiąca. Można poprosić o potwierdzenie tożsamości, jeśli istnieje wątpliwość co do Twojej tożsamości.

W sprawie danych monitorowania zwróć się najpierw do klienta korzystającego z HYPHA: to on jest administratorem danych. S33D przekazuje klientowi każde otrzymane żądanie.

Możesz złożyć skargę do CNIL, francuskiego organu ochrony danych (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), lub do organu w swoim kraju.

### Usunięcie konta

Twoje konto HYPHA to Twoje konto S33D. Aby je usunąć, w przeglądarce lub w aplikacji HYPHA (Ustawienia, „Usuń moje konto”):

1. otwórz [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) i zaloguj się;
2. potwierdź usunięcie.

W ciągu 25 godzin HYPHA usuwa Twoje konto, Twoje sesje w przeglądarce i aplikacjach, Twoje urządzenia zarejestrowane do powiadomień, Twoje klucze API oraz każdą przestrzeń roboczą, której byłeś jedynym członkiem, wraz z jej danymi. Pozostają dokumenty rozliczeniowe, 10 lat, bez nazwy firmy, adresu e-mail do faktur ani numeru VAT, oraz wpisy dziennika audytu, najwyżej 13 miesięcy, bez Twojego imienia i nazwiska, adresu IP ani przeglądarki. Aby usunąć część danych bez usuwania konta, napisz na [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Zmiany

Ta polityka może się zmieniać, w szczególności wraz z nowymi funkcjami. Data wersji znajduje się u góry strony; ważne zmiany są ogłaszane e-mailem do właścicieli przestrzeni roboczych.
