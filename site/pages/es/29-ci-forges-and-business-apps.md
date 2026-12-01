---
id: ci-forges
path: /es/docs/ci-forges-and-business-apps/
title: "CI, forjas, registros y aplicaciones de negocio: Jenkins, GitHub, Zot, Odoo"
nav: CI, forjas y aplicaciones de negocio
section: Integraciones
order: 29
updated: 2026-11-21
description: "Integraciones del agente de HYPHA para Jenkins (API JSON), GitHub y GitHub Enterprise Cloud (conector de solo lectura), el registro OCI Zot (extensión de métricas) y Odoo (estado de salud, versión, workers): ajustes, permisos, métricas, comprobaciones, plantillas de monitores."
lead: Compilaciones fallidas, colas que crecen, workflows en rojo, el registro y el ERP, en solo lectura por el agente.
---
## Principio

Estas integraciones siguen las reglas de las demás ([Aplicaciones y servicios](/es/docs/applications-and-services/)): en modo `auto`, una sonda cuyo software responde en su dirección habitual se activa sola; una dirección o una cuenta definidas en la configuración expresan la intención, y los fallos se notifican desde la primera ejecución. Una vez visto el software, su comprobación `<name>.can_connect` pasa a crítica si deja de responder. Varios destinos se declaran con `instances` ([Configuración](/es/docs/configuration/)). Nunca se escribe nada: no se inicia ninguna compilación, no se vuelve a ejecutar ningún workflow, no se sube ninguna imagen, no se abre ninguna base de datos de Odoo.

Cada integración tiene sus [plantillas de monitores](/es/docs/monitors/) (familias «CI et forges», «Dépôts et registres», «Applications métier») y su panel listo para usar (**Paneles › Catálogo**).

## Jenkins

El agente lee la API JSON de Jenkins cada 60 segundos: `/api/json` (jobs y sus últimas compilaciones, carpetas y proyectos multibranch hasta tres niveles), `/queue/api/json` (cola de compilaciones), `/computer/api/json` (ejecutores y nodos) y, cuando el plugin Metrics está instalado, sus comprobaciones de salud. En modo `auto`, la sonda se activa cuando un Jenkins responde en `127.0.0.1:8080` (cabecera `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Permisos de la cuenta (estrategia de matriz): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Opcionales: **Metrics/HealthCheck** (plugin Metrics) para sus comprobaciones de salud; **Agent/Connect** para el espacio libre y el tiempo de respuesta de los nodos, que Jenkins solo muestra con ese permiso. Agent/Connect también permite conectar un agente de compilación: concédelo solo si el espacio en disco de los nodos te importa más que ese riesgo.

| Métrica | Significado |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | jobs seguidos, con la última compilación fallida, inestable, desactivados, en ejecución |
| `jenkins.job.health` (`job`) | salud del job (0 a 100, el «tiempo» de Jenkins) |
| `jenkins.job.last_build.duration` (`job`) | duración de la última compilación terminada, en segundos |
| `jenkins.job.last_success.age` (`job`) | tiempo desde la última compilación correcta |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | cola de compilaciones: en espera, bloqueadas, listas, marcadas como «atascadas», espera de la más antigua |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | ejecutores, ocupados, inactivos, proporción ocupada (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | nodos y nodos fuera de línea |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | espacio libre y tiempo de respuesta de los nodos (permiso Agent/Connect) |
| `jenkins.health_check` (`check`) | comprobaciones del plugin Metrics (1 sano, 0 con fallos) |
| `jenkins.quieting_down` | 1 mientras se prepara un apagado |

Comprobaciones: `jenkins.can_connect`; `jenkins.job.status` por job (CRIT cuando la última compilación falló, WARN cuando es inestable o se abortó; un job nunca compilado o desactivado no se juzga); `jenkins.node.status` por nodo (CRIT fuera de línea, WARN puesto fuera de línea por un administrador); `jenkins.queue` (WARN cuando Jenkins marca compilaciones como atascadas, con el motivo: «there are no nodes with the label…»); `jenkins.health` (CRIT cuando falla una comprobación del plugin Metrics, WARN durante un apagado preparado).

Plantillas: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Panel listo para usar: **Jenkins**.

Probado en Jenkins 2.580.2 LTS (imagen `jenkins/jenkins:lts-jdk21`, plugins Folders y Metrics), con una cuenta que tenía los permisos anteriores: jobs correctos, fallidos, inestables y anidados, una compilación atascada por falta de un nodo con su etiqueta, un nodo nunca conectado (CRIT), Jenkins detenido (CRIT, y después de nuevo en verde).

## GitHub

Conector de solo lectura a **github.com** o **GitHub Enterprise Cloud** (`*.ghe.com`), construido como los [conectores de nube](/es/docs/cloud/): un único agente lo consulta, y sus métricas llevan el nombre de ese agente. Cada `interval` (5 minutos por defecto), para cada repositorio indicado:

- la rama predeterminada (se vuelve a leer cada 6 horas);
- las últimas 100 ejecuciones de GitHub Actions: la última ejecución terminada de cada workflow en la rama predeterminada (se excluyen las pull requests y las etiquetas), y las ejecuciones en cola y en curso;
- con un token que lo permita: alertas abiertas de Dependabot, de code scanning y de secret scanning (100 como máximo por tipo);
- la cuota de la API (`/rate_limit`, que no cuenta para la cuota).

```yaml
integrations:
  github:
    repositories: [my-org/site, my-org/api]
    token: github_pat_…           # optional for a public repository
    # endpoint: https://api.my-company.ghe.com   # GitHub Enterprise Cloud (data residency)
    interval: 5m
    security: auto                # alerts read when the token allows it; false to skip them
    tags: {forge: github}
```

Sin token, solo se pueden leer repositorios públicos y GitHub concede **60 peticiones por hora** a la dirección pública de la máquina (dos por repositorio y por consulta): el intervalo es entonces de 5 minutos como mínimo, y el agente avisa cuando los repositorios indicados superarían esa cuota. Con un token (5000 peticiones por hora), un minuto como mínimo. Token recomendado: un **fine-grained token** limitado a los repositorios seguidos, de solo lectura: **Actions**, **Metadata** y, para las alertas, **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Un tipo de alerta que el token no puede leer se omite y se nombra en el mensaje de `github.can_connect`.

| Métrica | Significado |
|---|---|
| `github.workflows.failing` (`repo`) | workflows cuya última ejecución en la rama predeterminada falló |
| `github.workflow.run.duration` (`repo`, `workflow`) | duración de la última ejecución terminada |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | ejecuciones en cola, en curso, espera de la ejecución en cola más antigua (segundos) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | alertas abiertas por gravedad (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | secretos expuestos, alertas abiertas |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | cuota de la API |

Comprobaciones: `github.can_connect`; `github.workflow.status` por workflow (CRIT fallido o con tiempo agotado, WARN cancelado o a la espera de una acción); `github.security` por repositorio (CRIT cuando hay abierta una alerta crítica o un secreto expuesto, WARN para una alerta de gravedad alta); `github.rate_limit` (WARN por debajo del 10 % de la cuota, CRIT cuando se agota). Los workflows propios de GitHub (Dependabot, grafo de dependencias) se nombran por su ruta (`dependabot/update-graph`).

Plantillas: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Panel listo para usar: **GitHub**.

Probado en la API pública de github.com, sin token, con un repositorio público (workflows correctos, workflow dinámico de Dependabot). El token, las alertas de seguridad y GitHub Enterprise Cloud siguen la documentación de la API REST de GitHub (versión 2022-11-28) y sus formatos de respuesta, reproducidos en las pruebas del agente; todavía no se han leído en una cuenta real.

## Zot

El registro OCI [Zot](https://zotregistry.dev) publica sus métricas en formato Prometheus mediante su extensión `metrics` (imagen completa; la imagen «minimal» no la incluye). En el `config.json` de Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Después, el perfil `zot` del [lector de OpenMetrics](/es/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Métrica | Significado |
|---|---|
| `zot.http.requests` (`code`, `method`) | peticiones por segundo |
| `zot.http.latency` (`method`) | latencia (histograma: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | descargas y subidas de imágenes por segundo |
| `zot.repo.storage` (`repo`) | espacio usado por repositorio, en bytes |
| `zot.storage.lock_latency` (`locktype`) | espera de bloqueo del almacenamiento (histograma) |
| `zot.gc.duration` | recolección de basura del almacenamiento (resumen) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | tareas en segundo plano: cola, workers ocupados o inactivos |

Plantillas: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Panel listo para usar: **Zot**.

Probado en Zot v2.1.23 (imagen `zot-linux-amd64`, en un contenedor): una imagen subida y después descargada, el registro detenido (`openmetrics.can_connect` CRIT, y después de nuevo en verde).

## Odoo

El agente lee Odoo (17 y posteriores) cada 30 segundos, sin cuenta:

- `/web/health`; desde Odoo 18, `?db_server_status=1` comprueba además que el servidor PostgreSQL responde: su fallo devuelve «fail»;
- la versión mediante XML-RPC (`/xmlrpc/2/common`, método `version`), con recurso a `/web/webclient/version_info` cuando XML-RPC está desactivado o eliminado;
- el tiempo de respuesta de cada uno;
- cuando la url apunta a la propia máquina: los procesos de Odoo en `/proc` (servidor maestro o con hilos, workers, proceso gevent para las notificaciones en directo) y su memoria residente. Con `setproctitle` instalado, se distinguen los workers HTTP y cron; sin él (imagen oficial), todos son «worker».

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Métrica | Significado |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` o `version_info`) | tiempo de respuesta, en milisegundos |
| `odoo.database.reachable` | 1 cuando el servidor PostgreSQL de Odoo responde (Odoo 18 y posteriores) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | procesos y memoria residente por rol |
| `odoo.workers` | workers en ejecución (modo multiproceso, `workers` > 0) |

Comprobaciones: `odoo.can_connect` (con la versión) y `odoo.health` (CRIT cuando `/web/health` devuelve «fail»). El propio PostgreSQL lo sigue la [integración de PostgreSQL](/es/docs/databases/).

Plantillas: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Panel listo para usar: **Odoo**.

Probado en Odoo 19.0 (imagen oficial `odoo:19`, modo multiproceso con dos workers HTTP y uno cron, PostgreSQL 17): versión leída mediante XML-RPC, cinco procesos vistos (maestro, tres workers, gevent), conexiones a la base de datos prohibidas (`odoo.health` CRIT, y después de nuevo en verde), Odoo detenido (CRIT).
