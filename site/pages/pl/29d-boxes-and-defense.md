---
id: boxes-defense
path: /pl/docs/boxes-and-defense/
title: "Routery operatora i obrona hosta: Freebox, Livebox, otwarte porty, nieudane uwierzytelnienia, sondowanie WWW"
nav: Routery i obrona
section: Integracje
order: 29
updated: 2026-12-04
description: HYPHA odczytuje Freebox lub Livebox tylko do odczytu (łącze, przepustowość, urządzenia, wszystko, co router otwiera do Internetu) i pilnuje hosta - porty nasłuchujące, serie nieudanych uwierzytelnień, sondowanie WWW, alerty Suricaty.
lead: Wiedz, co twój router otwiera do Internetu i na czym nasłuchują twoje serwery, otrzymuj ostrzeżenie, gdy to się zmienia, zobacz serie nieudanych logowań i sondowanie WWW. Tylko wykrywanie, nic nie jest blokowane.
---
## W skrócie

| Część | Co czyta agent | Co trafia do HYPHA |
|---|---|---|
| Router | Lokalny interfejs routera, przez HTTPS | Łącze, przepustowość, temperatury, liczba urządzeń, lista tego, co router otwiera |
| Porty nasłuchujące | Gniazda hosta | Porty nasłuchujące na adresie sieciowym, z ich procesem |
| Uwierzytelnianie | Już zbierane dzienniki | Liczba niepowodzeń, adresy powyżej progu, konto logowania udanego tuż po serii |
| Sondowanie WWW | Dzienniki dostępu, czytane na miejscu | Liczba sond, adresy powyżej progu, trzy przykładowe żądania |

Obrona jest domyślnie włączona w każdym agencie od wersji 0.17.0. Router deklaruje się w konfiguracji.

## Routery operatora

HYPHA odczytuje **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution oraz Pro, jeśli jej lokalny interfejs jest otwarty) i **Livebox** (sprawdzone na Livebox 7). Routery Bouygues Telecom i SFR nie są jeszcze obsługiwane. Agent działa na maszynie w sieci routera: nie instaluje się go w routerze.

Odczyt odbywa się przez HTTPS. Certyfikat routera nie jest podpisany przez żaden publiczny urząd: przy pierwszym kontakcie agent zapamiętuje klucz urzędu, który go podpisuje (lub samego certyfikatu), i jego nazwę, a potem odrzuca każdy inny certyfikat. Informuje o tym zdarzenie „Zapamiętano certyfikat routera".

Co opuszcza twoją sieć: stan łącza, przepustowość, temperatury, **liczba** podłączonych i aktywnych urządzeń oraz lista tego, co router otwiera do Internetu, z portem, docelowym adresem lokalnym i opisem reguły dla każdego otwarcia. Nigdy publiczny adres routera ani lista podłączonych urządzeń: ich nazwy, adresy i adresy MAC zostają u ciebie. Aby rozpoznać urządzenie już widziane, agent przechowuje na hoście solony skrót każdego adresu MAC (plik `appareils-<box>.json` w katalogu stanu, zapominany po 180 dniach bez ponownego zobaczenia urządzenia): skrót adresu MAC nie jest anonimowy i nigdy nie opuszcza hosta. Wysyłana jest tylko liczba nigdy niewidzianych urządzeń (`box.devices.new`).

**Freebox.** Poproś o token do odczytu, a potem zatwierdź go na routerze (prawa strzałka wyświetlacza lub ekran Freebox):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

W Freebox OS (Ustawienia › Zarządzanie dostępem › Aplikacje) pozostaw wyłączone uprawnienie „Zmiana ustawień Freebox": odczyt wystarczy.

**Livebox.** Konto `admin` interfejsu, hasło w pliku z uprawnieniami 600. Po odrzuconym haśle agent czeka 15 minut przed kolejną próbą: Livebox blokuje interfejs po kilku niepowodzeniach.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

Co agent liczy jako otwarte do Internetu: każde aktywne przekierowanie portu, każde otwarcie UPnP, samo UPnP (każde urządzenie w sieci może wtedy otworzyć port), host wystawiony (DMZ), zdalny dostęp do interfejsu routera, usługi routera osiągalne z Internetu (Freebox: zdalny dostęp, FTP, VPN, BitTorrent), otwarcia IPv6 w Livebox oraz wyłączoną zaporę IPv6.

| Metryka lub kontrola | Znaczenie |
|---|---|
| `box.can_connect` | Router odczytany (krytyczne: router nieosiągalny, hasło lub token odrzucone, certyfikat zmieniony) |
| `box.wan`, `box.wan.up` | Łącze internetowe działa |
| `box.wan.rate_in`, `box.wan.rate_out` | Przepustowość w bajtach na sekundę (Freebox) |
| `box.temperature`, `box.fan.speed` | Czujniki routera (Freebox) |
| `box.devices.total`, `box.devices.active` | Liczba urządzeń, odczytywana co 5 minut |
| `box.devices.new` | Urządzenia, których agent nigdy nie widział, liczone przez godzinę od ich pierwszego pojawienia się; pierwszy odczyt zapisuje listę bez liczenia, a urządzenie, które router zapomina i uczy się ponownie, się nie liczy (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Co router otwiera i co jest poza zaakceptowanym punktem odniesienia |

## Obrona hosta

Tylko wykrywanie: agent niczego nie blokuje i nie zmienia żadnej zapory.

**Porty nasłuchujące.** Porty TCP w stanie nasłuchu i otwarte porty UDP na adresie sieciowym hosta, z ich procesem. Pętla zwrotna (127.0.0.1, ::1) się nie liczy. Port UDP z zakresu efemerycznego to klient (rozwiązywanie DNS, NTP): pomijany. Port TCP z zakresu efemerycznego zmienia się przy każdym starcie (RPC, NFS, usługi Windows): jest śledzony po nazwie procesu. „Nasłuchuje w sieci" nie znaczy „osiągalny z Internetu": zapora hosta albo router mogą go zamknąć. Porty klienckie DHCP (68) i DHCPv6 (546) również są pomijane. Zakres efemeryczny to zakres systemu: `ip_local_port_range` w Linuksie, ustawienia TCP i UDP w Windows, które mogą zaczynać go dużo poniżej 49152; na takim hoście nowy port procesu, który już nasłuchiwał, się nie liczy, liczy się tylko nowy nasłuchujący proces. W Windows dwa zarezerwowane porty UDP (512 do 1023), które klient NFS otwiera jako System, zmieniają się przy każdym uruchomieniu: są śledzone jako zmienny port procesu System. Punkt odniesienia ustalony przez agentów od 0.17.0 do 0.17.2 przechodzi na te reguły przy pierwszym odczycie agenta 0.17.3, bez żadnego zgłoszenia.

**Nieudane uwierzytelnienia.** Odczytywane z dzienników, które agent już zbiera: SSH, uwierzytelniony SMTP Postfiksa, IMAP i POP Dovecota, a w Windows logowania z kanału Security (4625 nieudane, 4624 udane). Agent domyślnie odczytuje te dwa zdarzenia na hoście: żaden z tych wierszy nie jest wysyłany. Aby widzieć je także w HYPHA, dodaj kanał do listy samodzielnie (przykład niżej). Niepowodzenia, które Exchange zapisuje bez adresu źródłowego (uwierzytelniony SMTP, IMAP i POP), liczą się do progu globalnego. Ostrzeżenie, gdy jeden adres przekroczy próg w oknie czasu albo gdy wszystkie razem przekroczą próg globalny (atak rozproszony). Krytyczne, gdy logowanie powiedzie się z adresu, który przed chwilą zawodził. W macOS agent nie liczy nieudanych uwierzytelnień: nie odczytuje ujednoliconego dziennika.

**Sondowanie WWW.** Agent czyta na miejscu dzienniki dostępu nginx i Apache (formaty common, combined i vhost_combined): żaden wiersz nie jest wysyłany. Żądanie liczy się jako sonda, jeśli celuje w plik wrażliwy (`.env`, `.git`, kopie konfiguracji) albo systemowy (`etc/passwd`), według publicznych list OWASP Core Rule Set, lub jeśli wychodzi w górę drzewa katalogów (`../`, zakodowane lub nie). Po starcie odczyt zaczyna się od końca każdego dziennika. `max_read_mb` ogranicza, ile czyta jeden przebieg.

**Suricata.** Jeśli Suricata działa na hoście, każdy alert wysokiej wagi staje się zdarzeniem HYPHA, pogrupowanym według sygnatury, hosta, który otworzył przepływ, i celu, najwyżej raz na godzinę. Zapamiętywany jest host, który otworzył przepływ, a nie nadawca pakietu z alertem: serwer odpowiadający na twoje żądania nigdy nie jest wskazany jako źródło.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## Punkt odniesienia ekspozycji

Przy pierwszym odczycie agent ustala punkt odniesienia: wszystko, co otwarte, zostaje zaakceptowane, a zdarzenie podaje pełną listę, by nic już otwartego nie przeszło niezauważone. Później każdy otwarty element spoza punktu odniesienia przestawia kontrolę (`box.exposure` lub `defense.listeners`) na ostrzeżenie. Alert znika, gdy tylko element się zamknie, albo gdy zaakceptujesz go na hoście agenta:

```bash
sudo hypha-agent exposition                     # co jest otwarte; „+" = poza punktem odniesienia
sudo hypha-agent exposition accepter listeners  # akceptuje porty hosta
sudo hypha-agent exposition accepter box-freebox
```

## Gotowe monitory i pulpity

Szablony monitorów: „Router nieosiągalny lub odczyt odrzucony", „Łącze internetowe routera przerwane", „Router otwiera coś nowego do Internetu", „Router zbyt gorący", „Nowe urządzenie w routerze", „Nowy port nasłuchujący w sieci", „Seria nieudanych uwierzytelnień", „Seria sondowań WWW". Gotowe pulpity: „Router operatora" i „Obrona hosta". Zobacz też [Bezpieczeństwo](/pl/docs/security/).

## Ograniczenia

Odczytane na prawdziwych routerach: Freebox Delta (Freebox OS 4.13) i Livebox 7. Jeszcze nie sprawdzone na prawdziwym routerze: otwarcie UPnP (UPnP jest wyłączone na naszych routerach), Freebox Pop, Ultra i Pro oraz polecenie `freebox-autoriser`, które wymaga naciśnięcia przycisku na routerze (sprawdzone na symulowanym routerze). Obrona sygnalizuje; nie gwarantuje, że żaden atak nie przejdzie.
