---
id: ai-gpu
path: /nl/docs/ai-and-gpu/
title: "AI en GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp en NVIDIA-GPU's"
nav: AI en GPU
section: Integraties
order: 29
updated: 2026-11-20
description: "Monitor AI-servers met HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp en NVIDIA-GPU's via nvidia-smi of de DCGM exporter."
lead: Inferentiewachtrijen, latenties, tokens, KV-cache, geladen modellen en de gezondheid van de GPU, alleen-lezen door de agent, die nooit een generatie start.
---
## In een oogopslag

| Software | Verzameling | Activering | Naamruimte |
|---|---|---|---|
| Ollama | lokale API (`/api/version`, `/api/tags`, `/api/ps`) | automatisch op `127.0.0.1:11434` | `ollama.*` |
| vLLM | OpenMetrics-lezer, profiel `vllm` (poort 8000) | declareren | `vllm.*` |
| LiteLLM | OpenMetrics-lezer, profiel `litellm` (poort 4000) | declareren | `litellm.*` |
| Text Generation Inference | OpenMetrics-lezer, profiel `tgi` (poort 8080) | declareren | `tgi.*` |
| llama.cpp (`llama-server`) | OpenMetrics-lezer, profiel `llamacpp` (poort 8080) | declareren | `llamacpp.*` |
| NVIDIA-GPU's | `nvidia-smi` | standaard uit | `gpu.*` |
| NVIDIA-GPU's (DCGM) | OpenMetrics-lezer, profiel `dcgm` (poort 9400) | declareren | `gpu.*` |

Geen van deze integraties stuurt een generatieverzoek: de agent leest lijsten en metrieken, laadt nooit een model en veroorzaakt geen kosten.

## Ollama

Eén keer per minuut leest de agent drie API-routes: de versie, de geïnstalleerde modellen (de duur van deze lijst is de antwoordtijd) en de modellen die in het geheugen zijn geladen.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metriek | Betekenis |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | geïnstalleerde modellen, totale schijfruimte |
| `ollama.model.size` | grootte van elk model (tags `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | geladen modellen en gebruikt geheugen |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | per geladen model; onder 100 % draait een deel van het model op de CPU |
| `ollama.model.loaded.expires_in` | seconden voordat het uit het geheugen wordt verwijderd (afwezig bij `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | context van het geladen model |
| `ollama.response_time` | duur van de modellijst, in seconden |

Controle `ollama.can_connect`: versie, geïnstalleerde en geladen modellen.

## Inferentieservers via de OpenMetrics-lezer

vLLM, LiteLLM, TGI en llama.cpp publiceren hun metrieken in het Prometheus-formaat. Een ingebouwd profiel legt de poort, de bewaarde families, hun HYPHA-namen en de bewaarde labels vast:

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

Elk doel publiceert de controle `openmetrics.can_connect` en draagt de tag `instance_name` (de profielnaam, tenzij `name` is ingesteld). Hoe de lezer werkt (snelheden, histogrammen, reeksenlimiet) staat beschreven in [de configuratie](/nl/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: lopende en wachtende verzoeken.
- `vllm.kv_cache.usage`: gebruik van de KV-cache, als fractie (1 = vol).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokens per seconde; `vllm.preemptions`, `vllm.requests.success` (tag `finished_reason`).
- Latenties, in seconden, met `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Bewaarde labels: `model_name`, `engine`, `finished_reason`. Namen uit eerdere versies van vLLM (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) worden onder dezelfde HYPHA-namen gelezen.

### LiteLLM

Prometheus-metrieken maken deel uit van de open-sourceeditie van LiteLLM. Schakel de callback in in zijn configuratie:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Sinds versie 1.85 vereist `/metrics` een sleutel: geef die aan de agent via `bearer_token_file` (een bestand dat alleen de agent kan lezen), of serveer de metrieken op een aparte poort.

- `litellm.requests`, `litellm.requests.failed`: verzoeken en fouten van de gateway, per seconde.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (seconden) en `litellm.overhead.latency` (milliseconden), met hun percentielen.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (door LiteLLM geschatte uitgaven, per seconde).
- `litellm.deployment.state` (0 gezond, 1 gedeeltelijke storing, 2 storing), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Bewaarde labels: gevraagd model, model, modelgroep, aanbieder, antwoordcode, foutklasse. De gebruiker, zijn e-mailadres, zijn IP-adres en de hash van zijn sleutel worden nooit bewaard.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: wachtrij en huidige batch.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (tag `err`).
- Duur in seconden, met percentielen: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

Het profiel volgt de namen uit de documentatie van TGI. De Docker-image luistert in de container op poort 80: stel de `url` in op de gepubliceerde poort.

### llama.cpp

Start `llama-server` met `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (verzoeken die op een vrije slot wachten).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokens per seconde.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: gemiddelde doorvoer in tokens per seconde.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## NVIDIA-GPU's

### Via nvidia-smi

Zonder exporter leest de agent elke 30 seconden `nvidia-smi`. De integratie staat standaard uit:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metriek | Betekenis |
|---|---|
| `gpu.count` | aantal GPU's |
| `gpu.utilization`, `gpu.memory.utilization` | gebruik van de GPU en de geheugencontroller (%) |
| `gpu.memory.total`, `.used`, `.free` (bytes), `gpu.memory.usage` (%) | GPU-geheugen |
| `gpu.temperature`, `gpu.memory.temperature` | temperaturen (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | stroomverbruik |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | kloksnelheden (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventilator (%), prestatietoestand (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | ECC-fouten sinds het laden van de driver |
| `gpu.throttle.thermal` | 1 wanneer de kloksnelheden door hitte worden verlaagd |
| `gpu.processes`, `gpu.process.memory` | rekenprocessen en geheugen per programma (`process_name`) |

Tags: `gpu` (index), `gpu_uuid`, `gpu_name`. Controles: `gpu.can_query` (nvidia-smi antwoordt, driver geladen en passend bij zijn bibliotheek) en `gpu.health` per GPU (kritiek: niet-gecorrigeerde ECC-fouten; waarschuwing: thermische vertraging).

Waarden die de GPU niet levert (`[N/A]`, uniform geheugen van Grace- en DGX Spark-machines, geen ventilator) worden niet verzonden. Een veld dat de driver niet kent, wordt uit de query gehaald en het lezen gaat weer verder.

### Via de DCGM exporter

Declareer met `dcgm-exporter` (Kubernetes, rekenclusters) het profiel `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

De metrieken krijgen dezelfde namen als die van nvidia-smi wanneer de eenheid gelijk is (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` in bytes sinds dcgm-exporter 4.9); de andere houden hun eigen naam: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, tot 4.8), `gpu.utilization_ratio` (fractie, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Tags: `gpu`, `uuid`, `modelname`, en `pod`, `namespace`, `container` op Kubernetes. De geheugentemperatuur wordt niet bewaard: DCGM geeft op GPU's zonder sensor een controlewaarde terug.

Kies op een gegeven machine nvidia-smi of DCGM, niet beide.

## Monitorsjablonen

Familie **IA et GPU** (AI en GPU) van de catalogus: Ollama onbereikbaar of traag, inferentieserver onbereikbaar (per `instance_name`), inferentiewachtrij van vLLM of TGI, tijd tot het eerste token van vLLM, KV-cache van vLLM verzadigd, door llama.cpp uitgestelde verzoeken, LiteLLM-deployment down, GPU te heet, GPU verzadigd, GPU-geheugen vol, GPU defect, nvidia-smi mislukt, GPU-XID-fout.

## Kant-en-klare dashboards

**Dashboards › Catalogus**, familie **IA et GPU** (AI en GPU): NVIDIA-GPU's, Ollama, vLLM, LiteLLM, Text Generation Inference en llama.cpp.
