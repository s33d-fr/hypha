---
id: terms
kind: page
path: /pl/terms/
title: Warunki sprzedaży HYPHA
updated: 2026-11-19
description: "Ogólne warunki sprzedaży usługi HYPHA hostowanej przez S33D: formuły Découverte, Pro i Entreprise, ceny, rozliczanie według zużycia, płatność, rezygnacja, dane, odpowiedzialność."
lead: "Niniejsze warunki regulują korzystanie z usługi HYPHA hostowanej przez S33D pod adresem hypha.s33d.fr. Wersja z 19 listopada 2026. To tłumaczenie na język polski udostępniono dla wygody; wiążąca jest wersja francuska."
---
> Tłumaczenie udostępnione dla wygody. Wiążąca jest wyłącznie wersja francuska.

## 1. Przedmiot

Niniejsze ogólne warunki sprzedaży („Warunki”) regulują świadczenie usługi monitorowania **HYPHA** hostowanej przez S33D i dostępnej pod adresem hypha.s33d.fr („Usługa”), w formułach **Découverte**, **Pro** i **Entreprise**. Utworzenie przestrzeni roboczej lub subskrypcja formuły oznacza akceptację obowiązujących Warunków.

Formuła **Libre** (oprogramowanie instalowane przez klienta na własnych serwerach) nie jest usługą świadczoną przez S33D: podlega licencjom oprogramowania, AGPL v3 dla serwera i interfejsu, Apache 2.0 dla agenta, a nie niniejszym Warunkom.

## 2. Usługodawca

Usługę świadczy **S33D**, francuska spółka SARL z kapitałem zakładowym 1000 €, wpisana do rejestru handlowego w Douai pod numerem 131 908 329, numer VAT UE FR16131908329, z siedzibą pod adresem 6 Résidence Beauséjour, 59310 Faumont, Francja. Kontakt: [contact@s33d.fr](mailto:contact@s33d.fr). Zobacz [notę prawną](/pl/legal-notice/).

## 3. Klienci

Usługa jest skierowana do firm, organizacji non-profit, instytucji edukacyjnych i badawczych, samorządów oraz osób fizycznych. Postanowienia szczególne dla konsumentów (punkty 10 i 16) mają zastosowanie wyłącznie do klienta działającego poza jakąkolwiek działalnością zawodową.

## 4. Konto i przestrzeń robocza

Dostęp odbywa się przez konto S33D. Pierwsze logowanie tworzy **przestrzeń roboczą** w formule Découverte, której użytkownik jest jej **właścicielem**. Tylko właściciel wybiera formułę i zarządza rozliczeniami; właściciel odpowiada za członków, których zaprasza. Klient zachowuje poufność swoich danych uwierzytelniających i kluczy oraz unieważnia każdy klucz, który został naruszony.

## 5. Opis Usługi

Usługa zbiera, przechowuje i wyświetla dane monitorowania, które klient wysyła przez swoich agentów, konektory i aplikacje: metryki, logi, ślady, kontrole, zdarzenia, inwentarz. Ocenia monitory, wysyła powiadomienia, pisze wyjaśnienia i postmortemy za pomocą modelu sztucznej inteligencji S33D oraz wykonuje, po zatwierdzeniu przez klienta, zdalne działania dozwolone przez konfigurację jego agentów. Zawartość każdej formuły jest opisana na stronie [Cennik](/pl/pricing/) obowiązującej w dniu subskrypcji.

Funkcje zapowiedziane jako „w przygotowaniu” lub „wkrótce” na stronie Cennik (SAML SSO, powiadomienia SMS) są należne dopiero z chwilą ich udostępnienia.

## 6. Ceny

Ceny są podawane w euro **bez VAT**. Doliczany jest francuski VAT według obowiązującej stawki (20%). Klient będący firmą, mający siedzibę w innym państwie członkowskim Unii Europejskiej, którego numer VAT został zweryfikowany, jest fakturowany bez VAT w ramach mechanizmu odwrotnego obciążenia.

- **Découverte**: bezpłatna, bez metody płatności. Jest ograniczona (liczba hostów i urządzeń, dzienny wolumen logów i śladów, testy syntetyczne, wyjaśnienia AI, strony statusu, okresy retencji) zgodnie ze stroną Cennik. To, co przekracza limit, jest odrzucane i zgłaszane, nigdy nie jest rozliczane.
- **Pro**: 2 € netto za host miesięcznie, bez zobowiązania ani minimum; 1,50 € netto za host miesięcznie w planie rocznym (18 € netto za host objęty zobowiązaniem rocznie). Urządzenia sieciowe i zasoby chmurowe, wolumen logów i śladów ponad część wliczoną, wydłużona retencja, uruchomienia syntetyczne ponad testy wliczone oraz SMS-y są rozliczane zgodnie ze stroną Cennik.
- **Entreprise**: cena Pro, powiększona o opłatę 250 € netto miesięcznie.
- **Zniżki**: organizacje non-profit, instytucje edukacyjne i badawcze: −50% na hosty Pro, na podstawie dowodu, stosowane przez S33D. Samorządy: cena Pro.

## 7. Obliczanie zużycia

- Host, urządzenie lub zasób chmurowy jest liczony za każdą godzinę, w której wysyła dane, w okresie rozliczeniowym, a nie według szczytu.
- Wolumen logów i śladów to wolumen odebrany i zapisany przez Usługę, w gigabajtach dziesiętnych. Wolumeny wliczone (10 GB logów i 5 GB śladów na host miesięcznie) są łączone w obrębie przestrzeni roboczej.
- Zużycie okresu jest widoczne w każdej chwili w **Ustawienia › Formuła i rozliczenia**, wraz z szacunkiem faktury. Rozstrzygające są zapisy Usługi.

## 8. Zamówienie i płatność

Subskrypcja odbywa się w **Ustawienia › Formuła i rozliczenia**. Płatność jest przetwarzana przez **Stripe**, kartą lub środkami oferowanymi przez Stripe na stronie płatności; S33D nigdy nie ma dostępu do danych bankowych klienta. Formułę Entreprise można opłacić zamówieniem zakupu lub francuskim mandatem administracji publicznej.

- **Miesięcznie**: okres biegnie od 1. do ostatniego dnia miesiąca (UTC). Zużycie okresu jest rozliczane na jego koniec i obciąża zarejestrowaną metodę płatności.
- **Rocznie**: ustalona liczba hostów jest płatna z góry za dwanaście miesięcy. Hosty ponad zobowiązanie są rozliczane co miesiąc według ceny miesięcznej.
- Faktury wystawia S33D i są one dostępne w portalu płatności (**Płatność i faktury**).

Jeśli płatność się nie powiedzie, Stripe przedstawia ją ponownie. Jeśli wszystkie próby zawiodą, przestrzeń robocza wraca do limitów Découverte do czasu zapłaty; należne kwoty pozostają wymagalne. Każde opóźnienie w płatności przez klienta będącego firmą skutkuje karami w wysokości trzykrotności francuskiej stopy odsetek ustawowych oraz ryczałtem 40 € na koszty odzyskiwania należności (artykuł L.441-10 francuskiego Kodeksu handlowego).

## 9. Czas trwania, zmiany formuły i rezygnacja

- Plan miesięczny jest **bez zobowiązania** i odnawia się co miesiąc.
- Plan roczny zobowiązuje wybraną liczbę hostów na dwanaście miesięcy.
- Przejście z Pro na Entreprise wchodzi w życie natychmiast, a opłata jest rozliczana proporcjonalnie za bieżący miesiąc; powrót z Entreprise do Pro daje proporcjonalne uznanie.
- Klient rezygnuje w dowolnym momencie przez **Powrót do Découverte**. Subskrypcja kończy się z końcem bieżącego okresu lub z końcem rocznego zobowiązania. Zużycie okresu pozostaje należne; okres opłacony z góry nie podlega zwrotowi, z wyjątkiem przypadku z punktu 10.
- Po rezygnacji przestrzeń robocza kontynuuje w formule Découverte, z jej limitami i okresami retencji.

## 10. Prawo odstąpienia konsumenta

Klient będący konsumentem ma czternaście dni od subskrypcji formuły płatnej na odstąpienie, bez podawania przyczyn, pisząc na adres [contact@s33d.fr](mailto:contact@s33d.fr) (artykuły L.221-18 i następne francuskiego Kodeksu konsumenckiego). Ponieważ Usługa rozpoczyna się z chwilą subskrypcji na żądanie klienta, klient płaci przy odstąpieniu kwotę odpowiadającą Usłudze świadczonej do chwili zakomunikowania jego decyzji (artykuł L.221-25). Kwoty opłacone z góry ponad tę kwotę są zwracane w ciągu czternastu dni.

## 11. Zobowiązania S33D

S33D stosuje rozsądne środki, aby zapewnić dostępność, bezpieczeństwo i poufność Usługi, którą hostuje na własnej infrastrukturze we Francji. Usługa może zostać przerwana na czas konserwacji, w miarę możliwości poza godzinami pracy. O ile w formule Entreprise nie uzgodniono inaczej (wsparcie po francusku z gwarantowanymi czasami reakcji, na warunkach uzgodnionych z klientem), S33D ma zobowiązanie starannego działania.

Wyjaśnienia, postmortemy i działania proponowane przez sztuczną inteligencję są pomocą w podejmowaniu decyzji: mogą być niekompletne lub niedokładne i muszą być sprawdzane. Żadne działanie nie jest wykonywane bez zatwierdzenia przez użytkownika i zezwolenia wynikającego z konfiguracji danego agenta.

## 12. Zobowiązania klienta

Klient:

- instaluje agentów i podłącza konektory wyłącznie na systemach i kontach, do których monitorowania jest uprawniony;
- wybiera dane, które wysyła, i posiada prawa niezbędne do ich przetwarzania; korzysta z narzędzi filtrowania i maskowania, aby wykluczyć to, czego nie chce powierzać Usłudze;
- nie wykorzystuje Usługi do sondowania ani atakowania systemów osób trzecich ani do żadnego bezprawnego użytku;
- korzysta w rozsądny sposób z funkcji zapowiedzianych jako nieograniczone; użycie wyraźnie nietypowe (na przykład zautomatyzowane w celach niezwiązanych z monitorowaniem) może zostać ograniczone po poinformowaniu klienta;
- utrzymuje dokładność swoich danych rozliczeniowych.

S33D może zawiesić przestrzeń roboczą, której użycie zagraża Usłudze lub osobom trzecim, po poinformowaniu właściciela, z wyjątkiem sytuacji nagłej.

## 13. Dane klienta

Klient pozostaje właścicielem swoich danych. S33D używa ich wyłącznie do świadczenia Usługi i ani ich nie sprzedaje, ani nie wykorzystuje do innych celów. W odniesieniu do danych osobowych zawartych w danych monitorowania S33D działa jako **podmiot przetwarzający** na rzecz klienta w rozumieniu artykułu 28 RODO:

- przetwarza te dane wyłącznie na udokumentowane polecenie klienta, wyrażone jego konfiguracją i korzystaniem z Usługi;
- osoby, które mają do nich dostęp, są związane zobowiązaniem do zachowania poufności;
- stosuje środki bezpieczeństwa opisane w [dokumentacji](/pl/docs/security/);
- korzysta z usług innego podmiotu przetwarzającego wyłącznie na warunkach określonych w [polityce prywatności](/pl/privacy/), która ich wymienia;
- pomaga klientowi w odpowiadaniu na żądania osób, których dane dotyczą, i w wypełnianiu jego obowiązków w zakresie bezpieczeństwa;
- zawiadamia klienta o każdym naruszeniu ochrony danych osobowych, które go dotyczy, bez zbędnej zwłoki po stwierdzeniu naruszenia;
- po zakończeniu Usługi dane są usuwane z upływem okresów retencji; klient może zażądać wcześniejszego usunięcia;
- udostępnia informacje niezbędne do wykazania zgodności z tymi obowiązkami.

Formuła Entreprise obejmuje podpisaną umowę powierzenia przetwarzania danych (DPA), która szczegółowo opisuje te zobowiązania. Przetwarzanie danych osobowych przez S33D jako administratora opisano w [polityce prywatności](/pl/privacy/).

## 14. Odpowiedzialność

S33D nie odpowiada za szkody pośrednie (utrata przychodów, klientów lub danych niezabezpieczonych w innym miejscu), ani za skutki niewysłania alertu lub działania zatwierdzonego przez klienta. Wobec klienta będącego firmą łączna odpowiedzialność S33D z tytułu Usługi jest ograniczona do kwot zapłaconych przez klienta za Usługę w ciągu dwunastu miesięcy poprzedzających zdarzenie wywołujące szkodę. Te ograniczenia nie mają zastosowania w przypadku rażącego niedbalstwa lub winy umyślnej, w przypadku uszkodzenia ciała ani wobec konsumenta ponad to, na co pozwala prawo.

## 15. Własność intelektualna

Oprogramowanie HYPHA jest dystrybuowane na licencjach AGPL v3 (serwer i interfejs) oraz Apache 2.0 (agent). Znaki towarowe HYPHA i S33D, teksty i materiały wizualne witryny pozostają własnością S33D.

## 16. Reklamacje i mediacja

Każdą reklamację należy najpierw skierować na adres [contact@s33d.fr](mailto:contact@s33d.fr). Zgodnie z artykułem L.612-1 francuskiego Kodeksu konsumenckiego klient będący konsumentem może następnie bezpłatnie skierować sprawę do mediatora konsumenckiego wyznaczonego przez S33D, którego dane znajdują się w warunkach sprzedaży serwisu [www.s33d.fr](https://www.s33d.fr/cgv), w terminie jednego roku od swojej pisemnej reklamacji.

## 17. Zmiany Warunków i cen

S33D może zmieniać Warunki i ceny. Każda zmiana niekorzystna jest ogłaszana e-mailem do właściciela przestrzeni roboczej co najmniej trzydzieści dni przed jej wejściem w życie; klient może zrezygnować przed tą datą bez kosztów innych niż zużycie już poniesione. Trwające zobowiązania roczne zachowują swoją cenę do końca.

## 18. Siła wyższa

Żadna ze stron nie odpowiada za niewykonanie zobowiązania spowodowane zdarzeniem siły wyższej w rozumieniu artykułu 1218 francuskiego Kodeksu cywilnego.

## 19. Prawo właściwe i jurysdykcja

Warunki podlegają prawu francuskiemu. W braku polubownego porozumienia, a w stosownych przypadkach po skierowaniu sprawy do mediatora, każdy spór z klientem będącym firmą podlega wyłącznej jurysdykcji **Sądu Handlowego w Douai** (Tribunal de commerce de Douai). Klient będący konsumentem może skierować sprawę do sądu swojego miejsca zamieszkania lub do sądu przewidzianego przez prawo.
