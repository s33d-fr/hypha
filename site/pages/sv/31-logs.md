---
id: logs
path: /sv/docs/logs/
title: Loggar
nav: Loggar
section: Observera
order: 31
updated: 2026-11-19
description: "Samla in, sök i och styr loggar i HYPHA: söksyntax, fasetter, mönster, live tail, uteslutningsfilter, tolkning vid ankomst, maskering, mätvärden baserade på loggar."
lead: Alla loggar i serverparken på ett ställe, genomsökta på en rad, tolkade och maskerade vid ankomst, med kontroll över deras volym.
---
## Var loggar kommer ifrån

- **Linux**: systemd-journalen och filerna som deklarerats i `logs.files`.
- **Windows**: händelseloggar (System och Application som standard; andra kanaler och filter: se [Windows](/sv/docs/windows/)).
- **Applikationer**: OpenTelemetry (`/v1/logs`), direkt eller via agentens relä.
- En JSON-rad avkodas av agenten: `message` eller `msg`, `level` eller `severity`, resten som attribut.

Se [loggkonfiguration](/sv/docs/configuration/#logs).

{{video:2-journaux}}

## Sök

| Syntax | Effekt |
|---|---|
| `timeout connection` | rader som innehåller båda orden (underförstått OCH, skiftlägesokänsligt) |
| `"exact phrase"` | frasen som den är |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | likhet för ett fält; `service:shop*` för ett prefix |
| `@http.status_code:502` | värdet på ett attribut |
| `-service:sshd` | uteslutning |
| `status:error OR status:critical` | någon av dem |

Statusar: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Sidan visar histogrammet per status och fasetterna: status, service, host, source och, när de finns, HTTP-kod och metod. Ett klick på ett värde lägger till det i frågan.

- **Live**: nya rader kommer in var 2:a sekund.
- **Kontext**: raderna från samma värd och tjänst runt en rad.
- **Mönster**: liknande meddelanden grupperade i mallar (tal, identifierare, adresser och sökvägar ersatta), räknade, med sin andel och sina statusar. Ett klick filtrerar på mönstret.
- **Visningar**: en sökning kan sparas och hittas igen i menyn Visningar.
- **Förklara**: från en rads detaljer beskriver S33D:s AI vad som händer (se [Förklara och reparera](/sv/docs/explain-and-repair/)).

## Tolkning vid ankomst

HYPHA tolkar vanliga format till attribut, utan att skriva över ett befintligt attribut:

- åtkomstloggar från uvicorn, nginx och Apache (combined-format), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

En info-rad med HTTP-kod 500 eller högre blir ett fel, 400 eller högre en varning. En allvarligare status som redan är satt sänks aldrig.

## Uteslutningsfilter och sampling

Åtkomstloggar och hälsosonder utgör ofta största delen av volymen. **Inställningar › Loggar** visar volymen per tjänst och per värd och anger filter som tillämpas vid ankomst, före skrivning:

- **Uteslut**: rader som matchar frågan kastas.
- **Sampla**: en andel av raderna behålls (till exempel 10 %), dragna på ett stabilt sätt.
- Det första matchande filtret avgör; ändra ordningen genom att dra.
- Före sparandet ger förhandsvisningen berörda rader per timme, deras andel av totalen och fem exempel.
- Fel och allvarligare rader kastas aldrig av sampling, bara av en uttrycklig uteslutning på statusen.

Från sidan Loggar förifyller **Uteslut de här raderna** ett filter med den aktuella frågan. Kastade rader räknas inte i din förbrukning.

## Maskera känsliga data

Tillämpas vid ankomst, före skrivning, på meddelandet och textattributen i loggar och på de andra data som kan bära en hemlighet: processers kommandorader, span-meddelande, resurs och attribut, frågetext i databaser (DBM), adress, namn och attribut för RUM-händelser, händelsers rubrik och text, utdata från fjärråtgärder. Kontexten som skickas till modellen (förklaring, postmortem) går också genom de aktiva reglerna, äldre data inräknade. Utanför loggar gäller en regel utan sitt omfång, som är en loggfråga. Maskerade data blir `[masqué:<rule>]`.

| Regel | Vad den maskerar | Tillstånd i en ny miljö |
|---|---|---|
| `secrets` | Bearer-token, `password=…`, lösenord som anges som argument (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) eller i en URL (`postgresql://account:…@host`), nycklar för AWS, GitHub och Slack, nycklar för HYPHA, JWT, privata PEM-nycklar | på |
| `credit_card` | kortnummer (Luhn-kontroll) | erbjuden |
| `iban` | IBAN | erbjuden |
| `email` | e-postadresser | erbjuden |
| `phone_fr` | franska telefonnummer | erbjuden |
| `ipv4_public` | publika IPv4-adresser | erbjuden |
| `fr_nir` | franska personnummer (social trygghet) | erbjuden |

En administratör slår på regler och testar en exempeltext i **Inställningar › Loggar**.

En egen regel är ett reguljärt uttryck, som körs av RE2-motorn i linjär tid: ingen rad, hur lång den än är, saktar ner mottagandet. RE2 saknar bakåtreferenser (`\1`) samt lookahead och lookbehind (`(?=…)`, `(?<=…)`), och dess `\w`, `\d` och `\b` matchar bara ASCII. Ett nekat uttryck nekas vid sparandet, med skälet; en redan sparad regel som inte längre kompileras ignoreras och rapporteras av en händelse (source `hypha`). Påståenden i syntetiska test använder samma motor, agentens.

## Mätvärden baserade på loggar

En loggfråga kan mata ett mätvärde: ett antal rader, eller fördelningen av ett attribut (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), per grupp. Dessa mätvärden ritas och larmas på som alla andra och finns kvar sedan loggarnas lagringstid har gått ut.

## Applikationsfel

En felrad med en stackspårning (Python, Java, Go, Node) eller med attributen `error.kind` och `error.stack` matar sidan **Fel**, tillsammans med fel från spårningar och webbläsare. Se [Spårningar](/sv/docs/traces/#error-tracking).

## Lagringstid

Lagringstiden beror på planen: se [priser](/sv/pricing/). Vid egen drift anger du den själv.
