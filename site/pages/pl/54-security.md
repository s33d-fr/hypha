---
id: security
path: /pl/docs/security/
title: Bezpieczeństwo
nav: Bezpieczeństwo
section: Administracja
order: 54
updated: 2026-12-02
description: "Środki bezpieczeństwa HYPHA: agent bez otwartego portu, podpisane aktualizacje, konektory tylko do odczytu, naprawy z listy dozwolonych, zahaszowane klucze, maskowanie, audyt, hosting we Francji."
lead: Co robi HYPHA, aby ograniczyć to, co może zrobić agent, klucz lub konto, i dokąd trafiają Twoje dane.
---
## Agent

- **Żadnego otwartego portu** domyślnie na hoście: agent wysyła dane przez HTTPS i sam odpytuje serwer o instrukcje. StatsD i przekaźnik OTLP nasłuchują wyłącznie na pętli zwrotnej (loopback); każdy inny adres wywołuje ostrzeżenie.
- **Odbiorniki sieciowe, domyślnie wyłączone**: po włączeniu dwa odbiorniki otwierają port na wszystkich adresach hosta. Pułapki SNMP (`snmp.traps`) nasłuchują na porcie UDP 162. Odbiór syslog (`syslog`) nasłuchuje na porcie 514 przez UDP i TCP. Aby je ograniczyć, ustaw konkretny adres nasłuchu (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), wskaż dozwolonych nadawców syslog w `syslog.allowed_sources` i filtruj te porty na zaporze.
- **Routery i obrona**: agent odczytuje router tylko do odczytu i niczego w nim nie zmienia; z listy podłączonych urządzeń sieć opuszcza tylko ich liczba, a każde otwarcie routera jest wysyłane z portem i docelowym adresem lokalnym. Dzienniki dostępu WWW są czytane na miejscu i nigdy nie są wysyłane. Logowania Windows (4624, 4625), które agent domyślnie czyta na potrzeby obrony, zostają na hoście, chyba że wymienisz kanał Security. Aby rozpoznać urządzenia już widziane, agent przechowuje na hoście solony skrót ich adresów MAC; taki skrót nie jest anonimowy i nigdy nie opuszcza hosta. Obrona wykrywa i niczego nie blokuje. Zobacz [Routery i obrona](/pl/docs/boxes-and-defense/).
- **Certyfikat serwera jest sprawdzany**; wyłączenie sprawdzania (`tls_skip_verify`) wywołuje ostrzeżenie.
- **Uprawnienia**: w Linuksie agent działa jako root, aby czytać wszystkie logi i `/proc`. Jednostka systemd go utwardza: `/usr`, `/boot` i `/etc` tylko do odczytu, `/home` tylko do odczytu, prywatny `/tmp`, brak podnoszenia uprawnień, zapis wyłącznie w `/var/lib/hypha`, limity CPU i pamięci. W Windows działa jako usługa LocalSystem.
- **Konfiguracja**: `hypha.yaml` w trybie 600. Sekrety (SNMP, bazy danych, chmury) zostają w konfiguracji agenta i nigdy nie trafiają na serwer; `check-config` pokazuje je zamaskowane.

## Podpisane aktualizacje

Każdy opublikowany plik binarny jest wymieniony w `SHA256SUMS`, podpisanym **ed25519**. Agent sprawdza podpis za pomocą wbudowanego w niego klucza publicznego, następnie sumę pliku binarnego, a potem uruchamia go, aby sprawdzić jego wersję i konfigurację, zanim go zainstaluje. Brakujący lub błędny podpis zatrzymuje aktualizację. Zobacz [Flota i aktualizacje](/pl/docs/fleet/).

Instalacja skryptem sprawdza sumę SHA-256 pobranego pliku binarnego.

## Konektory tylko do odczytu

Każdy konektor prosi o najmniejsze uprawnienie odczytu, jakie oferuje dostawca:

| Konektor | Żądane uprawnienie |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | rola Reader w subskrypcji |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | klucz „consumer” ograniczony do `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | rola ReadOnly |
| Proxmox VE | token z rolą PVEAuditor |
| Kubernetes | `get`, `list`, `watch` na węzłach, podach, zdarzeniach, workloadach; bez sekretów, logów ani `exec` |
| Bazy danych | `pg_monitor`, `PROCESS` i `REPLICATION CLIENT`, `clusterMonitor`, tag `monitoring` RabbitMQ; sesje tylko do odczytu |
| SNMP | konto v3 tylko do odczytu, zalecane `authPriv` |

## Naprawy z listy dozwolonych

Zdalne działania są domyślnie wyłączone. Po włączeniu przepuszczają wyłącznie działania nazwane, na usługach dozwolonych przez konfigurację hosta, z listą zabronionych (SSH, sam agent, systemd). Żadnego dowolnego polecenia; skrypt jest wskazywany swoją nazwą, a jego ścieżka pochodzi z hosta. Działanie musi zostać zatwierdzone przez administratora i wygasa, jeśli nikt go nie odbierze. Zobacz [Wyjaśnij i napraw](/pl/docs/explain-and-repair/).

## Konta, klucze i zapisy

- Cztery role (tylko odczyt, członek, administrator, właściciel).
- Klucze z 40 losowych znaków; HYPHA przechowuje wyłącznie ich odcisk SHA-256 i pokazuje je tylko raz. Klucz przyjmowania danych nie otwiera API interfejsu.
- Sekrety kanałów powiadomień nigdy nie są pokazywane ponownie.
- [Dziennik audytu](/pl/docs/accounts-and-roles/#dziennik-audytu) przechowuje każdy zapis, jego autora i adres IP przez 13 miesięcy.

## Dane

- Usługa hostowana: na własnej infrastrukturze S33D, we Francji. Szyfrowanie w tranzycie (HTTPS).
- Wyjaśnienia i postmortemy pisze model S33D, na jego własnych serwerach: nic nie trafia do dostawcy AI.
- [Maskowanie](/pl/docs/logs/#maskowanie-danych-wra-liwych) usuwa sekrety z logów przed ich zapisem, domyślnie dla reguły `secrets`.
- Testy syntetyczne i webhooki uruchamiane z S33D celują wyłącznie w adresy publiczne: wewnętrzna sieć S33D jest dla nich zamknięta.
- Publiczne strony statusu i udostępnione pulpity ujawniają tylko to, co wybrałeś.
- Własny hosting: nic nie opuszcza Twojego serwera.

Przetwarzanie danych osobowych opisano w [polityce prywatności](/pl/privacy/).

## Zgłoś podatność

Napisz na [contact@s33d.fr](mailto:contact@s33d.fr), podając kroki jej odtworzenia. Prosimy o danie nam czasu na naprawę przed jakimkolwiek ujawnieniem.
