---
id: slos
path: /hu/docs/slos/
title: Szolgáltatásiszint-célok (SLO-k)
nav: SLO-k
section: Riasztás és beavatkozás
order: 44
updated: 2026-11-19
description: Definiálj SLO-kat a HYPHA-ban egy monitorból vagy két metrikalekérdezésből, és kövesd a hibakeretet és a kimerülési sebességet.
lead: Egy számszerű cél, egy hibakeret, és egy riasztás, ha túl gyorsan fogy.
---
## Két mérési mód

- **Egy monitorból**: az idő azon hányada, amikor OK volt. A figyelmeztetés vagy az adathiány OK-nak számít, a riasztás rossznak. A monitor létrehozása előtti idő nem számít.
- **Két lekérdezésből**: a „jó” és az „összes” aránya, például a hibátlan kérések az összes kéréshez képest. Ha az ablakban nincs kérés, az SLI 100%.

Beállítások: cél (például 99,9%), opcionális figyelmeztetési küszöb, 7, 30 vagy 90 napos ablak.

## Amit a HYPHA kiszámít

- **SLI**: az ablakon mért érték.
- **Hátralévő hibakeret**: (SLI − cél) ÷ (100 − cél), százalékban.
- **Kimerülési sebesség** 1 órára és 6 órára: az 1 azt jelenti, hogy a keret pontosan az ablak végén fogy el.
- **Állapot**: jó, figyelmeztetés, cél nem teljesítve.

Egy SLO-oldal kirajzolja a kumulált SLI-t a célvonallal. Az `slo` irányítópult-widget és az „SLO” jelentés ugyanezeket az értékeket használja.

## Riasztás

Egy `slo` monitor riaszt, ha a hátralévő keret egy küszöb alá esik, vagy ha a kimerülési sebesség 1 vagy 6 órán át meghalad egy küszöböt. Egy SLO egy [állapotoldal](/hu/docs/status-pages/) összetevője is lehet: a nem teljesített cél ott „részleges kiesésként” jelenik meg.
