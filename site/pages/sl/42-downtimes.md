---
id: downtimes
path: /sl/docs/downtimes/
title: Načrtovani časi nedelovanja
nav: Časi nedelovanja
section: Alarmi in ukrepanje
order: 42
updated: 2026-11-19
description: Monitorje, gostitelje ali oznake postavite v HYPHA v čas nedelovanja, enkrat ali po urniku, brez izgube zgodovine.
lead: Med časom nedelovanja HYPHA še naprej ovrednoti in beleži, a nikogar ne obvesti.
---
## Kaj naredi čas nedelovanja

- Zajeti monitorji se ovrednotijo in njihova stanja zabeležijo; nobeno obvestilo ne odide.
- Zadevne skupine v pogledu Težave nosijo oznako „čas nedelovanja“.
- Ob koncu skupina, ki je še vedno izven OK, običajno obvesti, enkrat.
- Dogodek zaznamuje začetek in konec.
- Na strani stanja komponenta v času nedelovanja to pokaže.

## Obseg

- **Monitorji**: seznam ali vsi.
- **Oznake**: skupina ali gostitelj mora nositi vse dane oznake (`env:preprod`, `role:db`).
- **Skupine**: določene skupine (`host:web-02`).

## Trajanje in ponavljanje

- Enkrat: zdaj za določeno trajanje (1 h, 4 h, 1 dan ali po meri) ali med dvema datumoma.
- Vsak dan, vsak teden (izbrani dnevi) ali vsak mesec (dan v mesecu), ob določeni uri, za določeno trajanje, v izbranem časovnem pasu, do neobveznega končnega datuma.

## Kje ga nastaviti

- Stran **Časi nedelovanja**: seznam (najprej dejavni), ustvarjanje s predogledom zadetih monitorjev.
- Stran gostitelja: **Postavi v čas nedelovanja** (1 h, 4 h, 1 dan, po meri).
- Stran monitorja in vrstica pogleda Težave.
- Prek API: `POST /api/v1/downtimes` z `{"duration_s": 3600, …}` se začne takoj (glejte [API](/sl/docs/api/)).
