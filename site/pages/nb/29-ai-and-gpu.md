---
id: ai-gpu
path: /nb/docs/ai-and-gpu/
title: "AI og GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp og NVIDIA-GPU-er"
nav: AI og GPU
section: Integrasjoner
order: 29
updated: 2026-11-20
description: "Overvåk AI-servere med HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp og NVIDIA-GPU-er via nvidia-smi eller DCGM exporter."
lead: Inferenskøer, ventetider, tokens, KV-cache, lastede modeller og GPU-helse, lest skrivebeskyttet av agenten, som aldri starter en generering.
---
## Oversikt

| Programvare | Innsamling | Aktivering | Navnerom |
|---|---|---|---|
| Ollama | lokalt API (`/api/version`, `/api/tags`, `/api/ps`) | auto på `127.0.0.1:11434` | `ollama.*` |
| vLLM | OpenMetrics-leser, profilen `vllm` (port 8000) | deklarer den | `vllm.*` |
| LiteLLM | OpenMetrics-leser, profilen `litellm` (port 4000) | deklarer den | `litellm.*` |
| Text Generation Inference | OpenMetrics-leser, profilen `tgi` (port 8080) | deklarer den | `tgi.*` |
| llama.cpp (`llama-server`) | OpenMetrics-leser, profilen `llamacpp` (port 8080) | deklarer den | `llamacpp.*` |
| NVIDIA-GPU-er | `nvidia-smi` | av som standard | `gpu.*` |
| NVIDIA-GPU-er (DCGM) | OpenMetrics-leser, profilen `dcgm` (port 9400) | deklarer den | `gpu.*` |

Ingen av disse integrasjonene sender en genereringsforespørsel: agenten leser lister og metrikker, den laster aldri en modell og påfører aldri kostnad.

## Ollama

Én gang i minuttet leser agenten tre API-ruter: versjonen, de installerte modellene (varigheten av denne listen er svartiden) og modellene som er lastet i minnet.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrikk | Betydning |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | installerte modeller, total diskplass |
| `ollama.model.size` | størrelsen på hver modell (taggene `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | lastede modeller og minne i bruk |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | per lastet modell. Under 100 % kjører en del av modellen på CPU-en |
| `ollama.model.loaded.expires_in` | sekunder før den lastes ut (fraværende med `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | konteksten til den lastede modellen |
| `ollama.response_time` | varigheten av modelllisten, i sekunder |

Kontrollen `ollama.can_connect`: versjon, installerte og lastede modeller.

## Inferensservere via OpenMetrics-leseren

vLLM, LiteLLM, TGI og llama.cpp publiserer metrikkene sine i Prometheus-formatet. En innebygd profil angir porten, familiene som beholdes, HYPHA-navnene deres og etikettene som beholdes:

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

Hvert mål publiserer kontrollen `openmetrics.can_connect` og bærer taggen `instance_name` (profilnavnet, med mindre `name` er satt). Hvordan leseren fungerer (rater, histogrammer, seriegrense) er beskrevet i [konfigurasjonen](/nb/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: kjørende og ventende forespørsler.
- `vllm.kv_cache.usage`: bruk av KV-cachen, som en brøk (1 = full).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokens per sekund. `vllm.preemptions`, `vllm.requests.success` (taggen `finished_reason`).
- Ventetider, i sekunder, med `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Etiketter som beholdes: `model_name`, `engine`, `finished_reason`. Navn fra tidligere vLLM-versjoner (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) leses under de samme HYPHA-navnene.

### LiteLLM

Prometheus-metrikker er en del av LiteLLMs åpne kildekode-utgave. Slå på callbacken i konfigurasjonen:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Siden versjon 1.85 krever `/metrics` en nøkkel: gi den til agenten via `bearer_token_file` (en fil bare agenten kan lese), eller server metrikkene på en egen port.

- `litellm.requests`, `litellm.requests.failed`: gateway-forespørsler og feil, per sekund.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (sekunder) og `litellm.overhead.latency` (millisekunder), med persentilene sine.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (forbruk estimert av LiteLLM, per sekund).
- `litellm.deployment.state` (0 frisk, 1 delvis driftsavbrudd, 2 driftsavbrudd), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Etiketter som beholdes: forespurt modell, modell, modellgruppe, leverandør, svarkode, feilklasse. Brukeren, e-postadressen, IP-adressen og hashen av nøkkelen beholdes aldri.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: køen og gjeldende batch.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (taggen `err`).
- Varigheter i sekunder, med persentiler: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`. `tgi.request.generated_tokens`, `tgi.request.input_length`.

Profilen følger navnene i TGI-dokumentasjonen. Docker-imaget lytter på port 80 inne i containeren: sett `url` til den publiserte porten.

### llama.cpp

Start `llama-server` med `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (forespørsler som venter på en ledig slot).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokens per sekund.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: gjennomsnittlig gjennomstrømning i tokens per sekund.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## NVIDIA-GPU-er

### Via nvidia-smi

Uten exporter leser agenten `nvidia-smi` hvert 30. sekund. Integrasjonen er av som standard:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metrikk | Betydning |
|---|---|
| `gpu.count` | antall GPU-er |
| `gpu.utilization`, `gpu.memory.utilization` | bruk av GPU og minnekontroller (%) |
| `gpu.memory.total`, `.used`, `.free` (byte), `gpu.memory.usage` (%) | GPU-minne |
| `gpu.temperature`, `gpu.memory.temperature` | temperaturer (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | strøm |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | klokkefrekvenser (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | vifte (%), ytelsestilstand (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | ECC-feil siden driveren ble lastet |
| `gpu.throttle.thermal` | 1 når klokkefrekvensene er redusert på grunn av varme |
| `gpu.processes`, `gpu.process.memory` | beregningsprosesser og minne per program (`process_name`) |

Tagger: `gpu` (indeks), `gpu_uuid`, `gpu_name`. Kontroller: `gpu.can_query` (nvidia-smi svarer, driveren er lastet og samsvarer med biblioteket sitt) og `gpu.health` per GPU (kritisk: ikke-korrigerte ECC-feil. Advarsel: termisk nedsetting).

Verdier GPU-en ikke oppgir (`[N/A]`, enhetlig minne på Grace- og DGX Spark-maskiner, ingen vifte) sendes ikke. Et felt driveren ikke kjenner, fjernes fra spørringen, og lesingen gjenopptas.

### Via DCGM exporter

Med `dcgm-exporter` (Kubernetes, beregningsklynger), deklarer profilen `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Metrikkene får de samme navnene som nvidia-smi-metrikkene når enheten er den samme (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` i byte siden dcgm-exporter 4.9). De andre beholder sitt eget navn: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, til og med 4.8), `gpu.utilization_ratio` (brøk, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Tagger: `gpu`, `uuid`, `modelname`, og `pod`, `namespace`, `container` på Kubernetes. Minnetemperaturen beholdes ikke: DCGM rapporterer en sentinelverdi på GPU-er uten sensor.

Velg nvidia-smi eller DCGM på en gitt maskin, ikke begge.

## Overvåkingsmaler

Familien **IA et GPU** (AI og GPU) i katalogen: Ollama utilgjengelig eller treg, inferensserver utilgjengelig (etter `instance_name`), inferenskø i vLLM eller TGI, vLLM time to first token, vLLM KV-cache mettet, forespørsler utsatt av llama.cpp, LiteLLM-deployment nede, GPU for varm, GPU mettet, GPU-minne fullt, GPU med feil, nvidia-smi som feiler, GPU XID-feil.

## Ferdige dashbord

**Dashbord › Katalog**, familien **IA et GPU** (AI og GPU): NVIDIA-GPU-er, Ollama, vLLM, LiteLLM, Text Generation Inference og llama.cpp.
