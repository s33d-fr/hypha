---
id: ai-gpu
path: /es/docs/ai-and-gpu/
title: "IA y GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp y GPU de NVIDIA"
nav: IA y GPU
section: Integraciones
order: 29
updated: 2026-11-20
description: "Monitoriza servidores de IA con HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp y GPU de NVIDIA mediante nvidia-smi o el exportador DCGM."
lead: Colas de inferencia, latencias, tokens, caché KV, modelos cargados y estado de las GPU, leídos en solo lectura por el agente, que nunca inicia una generación.
---
## De un vistazo

| Software | Recopilación | Activación | Espacio de nombres |
|---|---|---|---|
| Ollama | API local (`/api/version`, `/api/tags`, `/api/ps`) | auto en `127.0.0.1:11434` | `ollama.*` |
| vLLM | lector de OpenMetrics, perfil `vllm` (puerto 8000) | decláralo | `vllm.*` |
| LiteLLM | lector de OpenMetrics, perfil `litellm` (puerto 4000) | decláralo | `litellm.*` |
| Text Generation Inference | lector de OpenMetrics, perfil `tgi` (puerto 8080) | decláralo | `tgi.*` |
| llama.cpp (`llama-server`) | lector de OpenMetrics, perfil `llamacpp` (puerto 8080) | decláralo | `llamacpp.*` |
| GPU de NVIDIA | `nvidia-smi` | desactivada por defecto | `gpu.*` |
| GPU de NVIDIA (DCGM) | lector de OpenMetrics, perfil `dcgm` (puerto 9400) | decláralo | `gpu.*` |

Ninguna de estas integraciones envía una petición de generación: el agente lee listas y métricas, nunca carga un modelo ni genera ningún coste.

## Ollama

Una vez por minuto, el agente lee tres rutas de la API: la versión, los modelos instalados (la duración de esta lista es el tiempo de respuesta) y los modelos cargados en memoria.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Métrica | Significado |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | modelos instalados, espacio total en disco |
| `ollama.model.size` | tamaño de cada modelo (etiquetas `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | modelos cargados y memoria en uso |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | por modelo cargado; por debajo del 100 %, parte del modelo se ejecuta en la CPU |
| `ollama.model.loaded.expires_in` | segundos antes de la descarga (ausente con `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | contexto del modelo cargado |
| `ollama.response_time` | duración de la lista de modelos, en segundos |

Comprobación `ollama.can_connect`: versión, modelos instalados y cargados.

## Servidores de inferencia mediante el lector de OpenMetrics

vLLM, LiteLLM, TGI y llama.cpp publican sus métricas en formato Prometheus. Un perfil integrado define el puerto, las familias que se conservan, sus nombres en HYPHA y las etiquetas que se mantienen:

```yaml
integrations:
  openmetrics:
    - profile: vllm                          # http://127.0.0.1:8000/metrics
    - profile: litellm
      bearer_token_file: /etc/hypha/litellm.key
    - profile: tgi
      url: http://127.0.0.1:3000/metrics
    - profile: llamacpp                      # llama-server started with --metrics
```

Cada destino publica la comprobación `openmetrics.can_connect` y lleva la etiqueta `instance_name` (el nombre del perfil, salvo que se defina `name`). El funcionamiento del lector (tasas, histogramas, límite de series) se describe en [la configuración](/es/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: peticiones en ejecución y en espera.
- `vllm.kv_cache.usage`: uso de la caché KV, como fracción (1 = llena).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokens por segundo; `vllm.preemptions`, `vllm.requests.success` (etiqueta `finished_reason`).
- Latencias, en segundos, con `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Etiquetas que se conservan: `model_name`, `engine`, `finished_reason`. Los nombres de versiones anteriores de vLLM (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) se leen con los mismos nombres de HYPHA.

### LiteLLM

Las métricas de Prometheus forman parte de la edición de código abierto de LiteLLM. Activa el callback en su configuración:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Desde la versión 1.85, `/metrics` exige una clave: entrégasela al agente mediante `bearer_token_file` (un archivo que solo el agente pueda leer) o sirve las métricas en un puerto aparte.

- `litellm.requests`, `litellm.requests.failed`: peticiones y fallos de la pasarela, por segundo.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (segundos) y `litellm.overhead.latency` (milisegundos), con sus percentiles.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (gasto estimado por LiteLLM, por segundo).
- `litellm.deployment.state` (0 sano, 1 caída parcial, 2 caída), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Etiquetas que se conservan: modelo solicitado, modelo, grupo de modelos, proveedor, código de respuesta, clase de error. El usuario, su dirección de correo, su dirección IP y el hash de su clave nunca se conservan.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: cola y lote actual.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (etiqueta `err`).
- Duraciones en segundos, con percentiles: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

El perfil sigue los nombres de la documentación de TGI. La imagen de Docker escucha en el puerto 80 dentro del contenedor: define la `url` del puerto publicado.

### llama.cpp

Inicia `llama-server` con `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (peticiones a la espera de un slot libre).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokens por segundo.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: caudal medio en tokens por segundo.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## GPU de NVIDIA

### Mediante nvidia-smi

Sin exportador, el agente lee `nvidia-smi` cada 30 segundos. La integración está desactivada por defecto:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Métrica | Significado |
|---|---|
| `gpu.count` | número de GPU |
| `gpu.utilization`, `gpu.memory.utilization` | uso de la GPU y del controlador de memoria (%) |
| `gpu.memory.total`, `.used`, `.free` (bytes), `gpu.memory.usage` (%) | memoria de la GPU |
| `gpu.temperature`, `gpu.memory.temperature` | temperaturas (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | potencia |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | relojes (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventilador (%), estado de rendimiento (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | errores ECC desde que se cargó el controlador |
| `gpu.throttle.thermal` | 1 cuando los relojes se reducen por calor |
| `gpu.processes`, `gpu.process.memory` | procesos de cálculo y memoria por programa (`process_name`) |

Etiquetas: `gpu` (índice), `gpu_uuid`, `gpu_name`. Comprobaciones: `gpu.can_query` (nvidia-smi responde, controlador cargado y acorde con su biblioteca) y `gpu.health` por GPU (crítica: errores ECC no corregidos; aviso: reducción térmica).

Los valores que la GPU no proporciona (`[N/A]`, memoria unificada de las máquinas Grace y DGX Spark, sin ventilador) no se envían. Un campo desconocido para el controlador se elimina de la consulta y la lectura se reanuda.

### Mediante el exportador DCGM

Con `dcgm-exporter` (Kubernetes, clústeres de cálculo), declara el perfil `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Las métricas adoptan los mismos nombres que las de nvidia-smi cuando la unidad es la misma (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` en bytes desde dcgm-exporter 4.9); las demás conservan su propio nombre: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, hasta la 4.8), `gpu.utilization_ratio` (fracción, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Etiquetas: `gpu`, `uuid`, `modelname` y, en Kubernetes, `pod`, `namespace`, `container`. La temperatura de la memoria no se conserva: DCGM notifica un valor centinela en las GPU sin sensor.

Elige nvidia-smi o DCGM en una máquina determinada, no ambos.

## Plantillas de monitores

Familia **IA et GPU** (IA y GPU) del catálogo: Ollama inaccesible o lento, servidor de inferencia inaccesible (por `instance_name`), cola de inferencia de vLLM o TGI, tiempo hasta el primer token de vLLM, caché KV de vLLM saturada, peticiones diferidas por llama.cpp, despliegue de LiteLLM caído, GPU demasiado caliente, GPU saturada, memoria de la GPU llena, GPU defectuosa, nvidia-smi con fallos, error XID de la GPU.

## Paneles listos para usar

**Paneles › Catálogo**, familia **IA et GPU** (IA y GPU): GPU de NVIDIA, Ollama, vLLM, LiteLLM, Text Generation Inference y llama.cpp.
