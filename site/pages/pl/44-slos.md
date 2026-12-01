---
id: slos
path: /pl/docs/slos/
title: Cele poziomu usług (SLO)
nav: SLO
section: Alerty i działania
order: 44
updated: 2026-11-19
description: Definiuj SLO w HYPHA, na podstawie monitora lub dwóch zapytań o metryki, i śledź budżet błędów oraz tempo wypalania.
lead: Cel liczbowy, budżet błędów i alert, gdy topnieje zbyt szybko.
---
## Dwa sposoby pomiaru

- **Z monitora**: udział czasu, w którym był OK. Ostrzeżenie lub brak danych liczą się jako OK, alert jako zły. Czas sprzed utworzenia monitora nie jest liczony.
- **Z dwóch zapytań**: stosunek „dobrych” do „wszystkich”, na przykład żądań bez błędu do wszystkich żądań. Przy braku żądań w oknie SLI wynosi 100%.

Ustawienia: cel (na przykład 99,9%), opcjonalny próg ostrzeżenia, okno 7, 30 lub 90 dni.

## Co oblicza HYPHA

- **SLI**: wartość zmierzona w oknie.
- **Pozostały budżet błędów**: (SLI − cel) ÷ (100 − cel), w procentach.
- **Tempo wypalania** (burn rate) w 1 godzinę i 6 godzin: 1 oznacza, że budżet kończy się dokładnie z końcem okna.
- **Stan**: dobry, ostrzeżenie, cel niespełniony.

Strona SLO rysuje skumulowane SLI wraz z linią celu. Widżet pulpitu `slo` i raport „SLO” korzystają z tych samych wartości.

## Alertowanie

Monitor `slo` alarmuje, gdy pozostały budżet spadnie poniżej progu albo gdy tempo wypalania przekroczy próg w 1 h lub 6 h. SLO może być także komponentem [strony statusu](/pl/docs/status-pages/): niespełniony cel jest tam pokazywany jako „awaria częściowa”.
