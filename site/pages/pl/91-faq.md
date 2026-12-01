---
id: faq
kind: page
path: /pl/faq/
title: Najczęściej zadawane pytania o HYPHA
updated: 2026-11-19
description: "Odpowiedzi na częste pytania o HYPHA: cena, formuły, hosting danych, agent, bezpieczeństwo, AI, własny hosting, rezygnacja."
lead: Krótkie odpowiedzi na pytania, które słyszymy najczęściej. Szczegóły znajdziesz w dokumentacji.
---
## Produkt

### Czym jest HYPHA?

HYPHA to platforma monitorowania od S33D: metryki serwerów, logi, ślady, sieć, chmury, alerty i strony statusu w jednym miejscu. Mówi Ci o prawdopodobnej przyczynie awarii wraz z dowodami, w Twoim języku, a następnie proponuje naprawę, którą zatwierdzasz jednym kliknięciem.

### Co może monitorować?

Serwery Linux i Windows, kontenery Docker, klastry Kubernetes, bazy danych (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), serwery WWW i pocztowe, przełączniki, NAS-y, drukarki i UPS-y przez SNMP, konta AWS, Azure, Google Cloud, OVHcloud i Scaleway, hiperwizory vSphere, Proxmox, Hyper-V i KVM, witryny i API przez testy syntetyczne oraz Twoje aplikacje przez OpenTelemetry.

### Czy HYPHA zastępuje nasze obecne narzędzia?

HYPHA obejmuje monitorowanie infrastruktury, logi, ślady, testy syntetyczne, alerty, incydenty i strony statusu. Nazwy jej metryk podążają za konwencjami Datadog, a odbiera ona OpenTelemetry i StatsD: Twoje pulpity i zinstrumentowane aplikacje szybko znajdują do niej drogę.

### W jakich językach?

Interfejs, dokumentacja i wyjaśnienia awarii istnieją po francusku i angielsku.

## Ceny i formuły

### Czy HYPHA jest bezpłatna?

Tak, na dwa sposoby: formuła **Libre** (oprogramowanie na Twoim serwerze, bez limitów) i formuła **Découverte** (hostowana przez S33D, 5 hostów, bez karty kredytowej). Formuła **Pro** kosztuje 2 € netto za host miesięcznie, a w planie rocznym 1,50 €. Zobacz [cennik](/pl/pricing/).

### Jak liczone są hosty?

Według rzeczywistego zużycia, godzinowo, w ciągu miesiąca, a nie według szczytu. Serwer działający dziesięć dni z trzydziestu liczy się jako jedna trzecia hosto-miesiąca. Urządzenie SNMP lub zasób chmurowy czytany przez konektor kosztuje w Pro 0,50 € netto miesięcznie.

### Co się dzieje, gdy osiągnę limit Découverte?

To, co go przekracza, jest odrzucane, a interfejs Cię o tym informuje: szósty host nie jest zapisywany, logi ponad 500 MB są odrzucane do północy UTC, wyjaśnienia wracają pierwszego dnia miesiąca. Nic nie jest nigdy rozliczane bez przejścia na formułę płatną.

### Czy jest zobowiązanie?

Nie w planie miesięcznym: kończysz, kiedy chcesz, a subskrypcja trwa do końca bieżącego miesiąca. Plan roczny zobowiązuje na rok określoną liczbę hostów, płatną z góry, w zamian za 25% zniżki.

### Czy ceny są z VAT, czy bez?

Bez. Dolicza się francuski VAT w wysokości 20%; firma w innym kraju Unii Europejskiej z ważnym numerem VAT podlega odwrotnemu obciążeniu.

### Czy są zniżki?

Tak: −50% na Pro dla organizacji non-profit, edukacji i badań naukowych, wraz z dowodem. Samorządy płacą cenę Pro i mogą płacić francuskim mandatem administracji publicznej.

### Jak płacę?

Kartą, na bezpiecznej stronie Stripe. S33D nigdy nie widzi Twoich danych bankowych. Formuła Entreprise akceptuje zamówienia zakupu i francuskie mandaty administracji publicznej.

## Dane i bezpieczeństwo

### Gdzie hostowane są moje dane?

Na własnej infrastrukturze S33D, we Francji. Wyjaśnienia AI są pisane na serwerach S33D: nic nie trafia do dostawcy AI. Przy własnym hostingu nic nie opuszcza Twojego serwera.

### Jak długo przechowywane są moje dane?

Zależy to od formuły: w Découverte logi i ślady 3 dni, metryki 30 dni; w Pro logi i ślady 15 dni (30 lub 90 dni jako opcja), metryki do 15 miesięcy w rozdzielczości godzinnej. Zobacz [politykę prywatności](/pl/privacy/).

### Czy agent jest bezpieczny?

Nie otwiera żadnego portu: wysyła dane przez HTTPS i sam odpytuje serwer. Jego aktualizacje są podpisane i weryfikowane. Konektory używają kont tylko do odczytu. Naprawy są domyślnie wyłączone, a po włączeniu przepuszczają wyłącznie nazwane działania, na które pozwolisz. Zobacz [Bezpieczeństwo](/pl/docs/security/).

### Czy możemy uniknąć wysyłania danych wrażliwych?

Tak. Reguła maskowania `secrets` domyślnie usuwa z logów tokeny, hasła i klucze, zanim zostaną zapisane. Pozostałe reguły (karty, IBAN-y, e-maile, numery telefonów, adresy IP, numery ubezpieczenia społecznego) włącza się jednym kliknięciem. Filtry wykluczeń odrzucają całe wiersze, a agentowi można polecić, by nigdy nie wysyłał niektórych wierszy.

### Czy musimy nadawać dostęp administratora do naszych chmur?

Nie. Każdy konektor prosi o najmniejsze uprawnienie odczytu: rola Reader w Azure, `compute.viewer` w Google, kilka akcji `Describe` w AWS, żądania `GET` w OVHcloud.

## AI i naprawa

### Jak działa wyjaśnienie awarii?

Przy alercie, hoście, wierszu logu lub śladzie HYPHA zbiera logi, metryki, kontrole, zdarzenia i procesy, a następnie model S33D opisuje, co się dzieje, prawdopodobną przyczynę wraz z dowodami, naprawę i sposób zapobiegania. Zarezerwuj od 5 do 30 sekund.

### Czy AI samo działa na moich serwerach?

Nie. Proponuje nazwane działanie (na przykład restart usługi). Człowiek zatwierdza je jednym kliknięciem, a agent wykonuje je tylko wtedy, gdy pozwala na to konfiguracja hosta.

## Instalacja

### Jak zainstalować agenta?

Jednym poleceniem w Linuksie lub Windows, podanym w **Ustawienia › Instalacja agenta**. Dostępne są także pakiety `.deb` i `.rpm` oraz obraz Docker. Zobacz [Pierwsze kroki](/pl/docs/getting-started/).

### Czy agent spowalnia moje serwery?

Dąży do mniej niż jednego procenta rdzenia i mniej niż 60 MB pamięci, działa z niskim priorytetem, a systemd ogranicza go na wypadek niekontrolowanego działania.

### Czy możemy hostować HYPHA sami?

Tak, z Docker Compose: to formuła Libre, bezpłatna i bez limitów. Zobacz [Własny hosting](/pl/docs/self-hosting/).

## Konto

### Jak zrezygnować?

Wróć do Découverte w **Ustawienia › Formuła i rozliczenia**: subskrypcja kończy się z końcem okresu. Aby usunąć konto i dane, napisz na [contact@s33d.fr](mailto:contact@s33d.fr).

### Z kim się skontaktować?

Z S33D, pod adresem [contact@s33d.fr](mailto:contact@s33d.fr).
