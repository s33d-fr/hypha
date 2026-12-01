---
id: fleet
path: /pl/docs/fleet/
title: Flota agentów i podpisane aktualizacje
nav: Flota i aktualizacje
section: Instalacja agenta
order: 15
updated: 2026-11-19
description: Śledź wersję i stan każdego agenta, aktualizuj całą flotę z interfejsu, z podpisanymi i weryfikowanymi plikami binarnymi.
lead: Wybierz wersję docelową w interfejsie, a każdy agent zaktualizuje się sam po sprawdzeniu podpisu pliku binarnego.
---
## Strona Agenci

**Ustawienia › Agenci** wylicza każdego agenta: host, wersję (wyróżnioną kolorem, gdy jest w tyle), system, ostatni kontakt, stan każdego kolektora i integracji, możliwości (działania, prywatne testy syntetyczne, automatyczna aktualizacja, urządzenia SNMP) oraz ostatni błąd.

## Kanał sterowania

Agent odpytuje serwer co 30 sekund (`control.interval`). Odczytuje swoją wersję docelową, zatwierdzone działania i przypisane mu testy syntetyczne. Serwer nigdy nie łączy się z agentem: na Twoich maszynach nie jest otwierany żaden port.

## Aktualizacja floty

1. Ustaw `auto_update: true` w konfiguracji danych agentów.
2. W **Ustawienia › Agenci** zaznacz jednego agenta, kilku albo całą flotę danego systemu, a następnie wybierz wersję docelową.
3. Śledź stan na żywo: pobieranie, weryfikacja, instalacja, a przy następnym kontakcie nowa wersja.

Przy każdej aktualizacji agent:

1. pobiera `SHA256SUMS` i jego podpis `SHA256SUMS.sig` z `<url>/install/`;
2. sprawdza podpis **ed25519** za pomocą klucza publicznego wbudowanego w agenta;
3. pobiera plik binarny dla swojej platformy i sprawdza jego sumę SHA-256;
4. uruchamia nowy plik binarny, aby sprawdzić jego wersję i bieżącą konfigurację;
5. instaluje go, a następnie restartuje się: w Linuksie przez systemd, w Windows przez odłączony proces.

Brakujący lub błędny podpis zatrzymuje wszystko: agent zachowuje swój plik binarny i zgłasza niepowodzenie. Po niepowodzeniu próba jest ponawiana godzinę później, najwyżej trzy razy. Agent nigdy nie wraca do starszej wersji, chyba że wybierzesz to jawnie.

W Linuksie `/usr` pozostaje dla agenta tylko do odczytu: przygotowuje zweryfikowany plik binarny w `/var/lib/hypha`, a przy następnym starcie jednostka ponownie sprawdza podpis i go instaluje.

W kontenerze agent nigdy nie aktualizuje się sam: zmień wersję obrazu.

## Własny hosting

Zestaw do własnego hostingu serwuje podpisane pliki binarne i ich podpis pod `/install/` na Twoim serwerze: Twoi agenci aktualizują się z Twojej siedziby, bez kontaktu z S33D.
