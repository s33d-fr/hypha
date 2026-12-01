---
id: synthetics
path: /es/docs/synthetics/
title: Pruebas sintéticas
nav: Pruebas sintéticas
section: Observar
order: 33
updated: 2026-11-19
description: "Pruebas sintéticas de HYPHA: HTTP, TCP, TLS, DNS, ICMP, recorridos de varios pasos, SMTP, IMAP, ida y vuelta de correo y DNS de correo, desde S33D o desde tus agentes."
lead: HYPHA pone a prueba tus sitios, API y correo a intervalos regulares, desde S33D o desde el interior de tu red.
---
## Tipos de prueba

| Tipo | Qué comprueba |
|---|---|
| `http` | estado esperado, texto esperado, duración, redirecciones, caducidad del certificado |
| `multistep` | un recorrido de varias peticiones, con aserciones y variables extraídas de un paso al siguiente |
| `tcp` | un puerto está abierto |
| `ssl` | el certificado presentado (cadena, nombre, caducidad), también detrás de STARTTLS (SMTP, IMAP, POP3) |
| `dns` | la respuesta para un registro (tipo, servidor consultado, valor esperado) |
| `icmp` | respuesta a ping |
| `smtp`, `imap` | banner, capacidades, STARTTLS o TLS según el puerto, certificado |
| `mail_roundtrip` | envío autenticado y posterior recepción del mensaje por IMAP; o mediante un eco externo cuyo informe de SPF y DKIM se lee |
| `mail_dns` | MX, SPF (único, calificador final, 10 consultas como máximo), DMARC, DKIM para los selectores indicados, listas de bloqueo |

Intervalo: de 30 segundos a 24 horas; 5 minutos como mínimo para `mail_roundtrip` y `mail_dns`.

## Aserciones

Las pruebas `http`, `ssl` y cada paso de una `multistep` aceptan aserciones:

| Aserción | Ejemplo |
|---|---|
| `status` | es igual a 200 |
| `header` | `content-type` contiene `json` |
| `body_contains` | el cuerpo contiene `Order confirmed` |
| `json_path` | `$.stock` mayor que 0 |
| `latency_ms` | menor que 800 |

Operadores: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Recorridos de varios pasos

Cada paso puede extraer un valor (`json_path`, cabecera o expresión regular) y reutilizarlo después como `{{name}}` en la dirección, las cabeceras o el cuerpo. Ejemplo: obtener un token y llamar después a la API con él. El resultado detalla la duración, el estado y las aserciones de cada paso.

## Ubicaciones

- **S33D**: la prueba se ejecuta desde los servidores de S33D, solo hacia direcciones públicas.
- **Tus agentes** (ubicación privada): la prueba se ejecuta desde la red de un host, incluidas las direcciones internas. Activa `synthetics.enabled: true` en el agente; este recibe sus pruebas por el canal de control y devuelve los resultados. `max_concurrent` limita las pruebas simultáneas (4 por defecto).

Una prueba puede ejecutarse desde varias ubicaciones; la página de la prueba muestra los resultados por ubicación, y el monitor puede alertar solo a partir de un número determinado de ubicaciones con fallos. Las pruebas `mail_roundtrip` y `mail_dns` se ejecutan solo desde S33D.

## Correo

Para monitorizar el correo de extremo a extremo:

1. `smtp` en cada MX (puerto 25) y en el envío (587);
2. `imap` en el 993;
3. `ssl` con STARTTLS para la caducidad del certificado;
4. `mail_roundtrip`: un buzón dedicado se envía un mensaje a sí mismo y lo recibe; cada ejecución solo elimina su propio mensaje;
5. `mail_dns` en cada uno de tus dominios: SPF, DMARC, DKIM y listas de bloqueo.

La API devuelve enmascarada la contraseña de un buzón de prueba y nunca se muestra.

## Alertas

La plantilla **Prueba sintética fallida** alerta tras N fallos consecutivos (2 por defecto). Los certificados recopilados por las pruebas también aparecen en la página **Certificados**.

## Qué cuentan los planes

Las pruebas ejecutadas desde S33D se cuentan por plan; las ejecutadas desde tus agentes nunca están limitadas. Consulta los [precios](/es/pricing/).
