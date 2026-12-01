---
id: billing
path: /pl/docs/plans-and-billing/
title: Formuły, limity i rozliczenia
nav: Formuły i rozliczenia
section: Administracja
order: 51
updated: 2026-11-19
description: Wybierz i zmień formułę HYPHA, poznaj limity Découverte, rozliczanie według zużycia w Pro, zobowiązanie roczne, VAT, faktury i powrót do Découverte.
lead: Strona Ustawienia › Formuła i rozliczenia pokazuje Twoją formułę, limity, zużycie i szacunek za okres. Ceny znajdziesz na stronie Cennik.
---
{{video:7-formule-et-consommation}}

## Formuły w skrócie

| Formuła | Dla kogo | Cena netto (bez VAT) |
|---|---|---|
| Libre | własny hosting, bez limitu | 0 € |
| Découverte | usługa hostowana, do wypróbowania lub dla małej floty | 0 €, bez karty kredytowej |
| Pro | usługa hostowana, według zużycia | 2 € za host miesięcznie, 1,50 € przy planie rocznym |
| Entreprise | Pro z gwarantowanym wsparciem i umową RODO | Pro + 250 € miesięcznie |

Każda formuła jest opisana szczegółowo na stronie [Cennik](/pl/pricing/), a zasady umowne w [warunkach sprzedaży](/pl/terms/).

## Strona Formuła i rozliczenia

**Ustawienia › Formuła i rozliczenia** pokazuje:

- Twoją formułę, stan subskrypcji, bieżący okres, stosowany VAT, wybraną retencję;
- **Limity i zużycie**: hosty i urządzenia aktywne w ostatniej godzinie, logi i ślady odebrane dzisiaj, testy uruchamiane z S33D, strony statusu, wyjaśnienia z tego miesiąca;
- **hosty odrzucone** przez limit w ostatnich 24 godzinach;
- **szacunek za bieżący okres**, liczony jak faktura, a w Découverte to, ile kosztowałoby Pro w tym miesiącu przy Twoim zużyciu.

Tylko **właściciel** przestrzeni roboczej wybiera formułę i zarządza rozliczeniami.

## Gdy osiągnięto limit Découverte

HYPHA nigdy nie pobiera opłat po cichu: osiągnięty limit odrzuca to, co go przekracza, zgłasza to i niczego nie nalicza.

| Limit | Co się dzieje |
|---|---|
| 5 aktywnych hostów | hosty już obecne zachowują swoje miejsce; kolejny host jest odrzucany, a jego dane nie są zapisywane. Host milczący przez godzinę zwalnia swoje miejsce. |
| 10 urządzeń lub zasobów chmurowych | ta sama zasada |
| 500 MB logów i śladów dziennie | wysyłki są odrzucane do północy UTC; odrzucone wiersze są liczone |
| 10 testów uruchamianych z S33D, najwyżej co 5 minut | utworzenie kolejnego testu jest odrzucane; test uruchamiany przez Twoich agentów nie jest ograniczany |
| 30 wyjaśnień AI miesięcznie | ponownie dostępne pierwszego dnia miesiąca |
| 1 strona statusu | utworzenie kolejnej strony jest odrzucane |

Baner w interfejsie i komunikat zwracany agentowi mówią, który limit został osiągnięty. Agent odrzuca wtedy odrzuconą wysyłkę bez jej zapisywania, aby nie zapełniać swojego bufora.

Retencja w Découverte: logi i ślady widoczne przez 3 dni, metryki 1 dzień w pełnej rozdzielczości i 30 dni w rozdzielczości 5-minutowej.

## Przejście na Pro

1. **Ustawienia › Formuła i rozliczenia › Wybierz Pro**.
2. Wybierz rozliczanie miesięczne (bez zobowiązania) albo roczne (liczba zobowiązanych hostów, płatna z góry).
3. Podaj e-mail rozliczeniowy, kraj, a dla firmy nazwę firmy i numer VAT UE.
4. Płatność odbywa się na bezpiecznej stronie Stripe. Formuła włącza się, gdy tylko Stripe potwierdzi płatność.

## Jak rozliczane jest Pro

- **Hosty według rzeczywistego zużycia**, liczone godzinowo, a nie według szczytu: host obecny przez pół miesiąca liczy się jako pół hosto-miesiąca.
- **Urządzenia sieciowe i zasoby chmurowe**: 0,50 € netto za sztukę miesięcznie, również liczone godzinowo.
- **Logi i ślady**: 10 GB logów i 5 GB śladów wliczone na host miesięcznie, łącznie w przestrzeni roboczej; powyżej 0,10 € netto za GB odebrany.
- **Wydłużona retencja** (opcja): 30 dni (+0,05 € netto za GB odebrany) lub 90 dni (+0,15 € netto za GB odebrany), dla logów i śladów odebranych od dnia wyboru.
- **Testy uruchamiane z S33D**: 50 testów wliczonych; powyżej 1 € netto za 10 000 uruchomień.
- Okres miesięczny biegnie od 1. do ostatniego dnia miesiąca. Zużycie jest wysyłane do Stripe co godzinę; faktura za miesiąc przyjmuje sumę.
- **Rocznie**: hosty objęte zobowiązaniem są płatne z góry (18 € netto za host rocznie); godziny ponad zobowiązanie podlegają cenie miesięcznej.

## VAT i faktury

- Ceny nie zawierają VAT. Francuski VAT w wysokości 20%.
- Firma w innym kraju Unii Europejskiej z ważnym numerem VAT (sprawdzanym przez Stripe w VIES): odwrotne obciążenie, wskazane na dole faktury.
- Faktury i metoda płatności: przycisk **Płatność i faktury**, który otwiera portal Stripe.
- HYPHA nigdy nie widzi Twoich danych bankowych.

## Zniżki

- Organizacje non-profit, edukacja, badania naukowe: −50% na hosty Pro, na prośbę do S33D wraz z dowodem; S33D stosuje zniżkę w Twojej przestrzeni roboczej.
- Samorządy: cena Pro, możliwa płatność francuskim mandatem administracji publicznej.

## Zmiana lub rezygnacja

- **Przejście na Entreprise**: miesięczna opłata 250 € netto jest dodawana, proporcjonalnie za bieżący miesiąc. **Powrót do Pro** usuwa ją z proporcjonalnym uznaniem.
- **Powrót do Découverte**: subskrypcja kończy się z końcem bieżącego okresu (lub rocznego zobowiązania). Zużycie za okres jest nadal rozliczane, a następnie obowiązują limity Découverte.
