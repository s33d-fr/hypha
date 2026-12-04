---
id: ai-gpu
path: /sv/docs/ai-and-gpu/
title: "AI och GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp och NVIDIA-GPU:er"
nav: AI och GPU
section: Integrationer
order: 29
updated: 2026-11-20
description: "Övervaka AI-servrar med HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp och NVIDIA-GPU:er via nvidia-smi eller DCGM exporter."
lead: Inferenskörer, latenser, tokens, KV-cache, laddade modeller och GPU:ns hälsa, skrivskyddat av agenten, som aldrig startar en generering.
---
## Översikt

| Programvara | Insamling | Aktivering | Namnrymd |
|---|---|---|---|
| Ollama | lokalt API (`/api/version`, `/api/tags`, `/api/ps`) | automatiskt på `127.0.0.1:11434` | `ollama.*` |
| vLLM | OpenMetrics-läsare, profilen `vllm` (port 8000) | deklarera den | `vllm.*` |
| LiteLLM | OpenMetrics-läsare, profilen `litellm` (port 4000) | deklarera den | `litellm.*` |
| Text Generation Inference | OpenMetrics-läsare, profilen `tgi` (port 8080) | deklarera den | `tgi.*` |
| llama.cpp (`llama-server`) | OpenMetrics-läsare, profilen `llamacpp` (port 8080) | deklarera den | `llamacpp.*` |
| NVIDIA-GPU:er | `nvidia-smi` | avstängd som standard | `gpu.*` |
| NVIDIA-GPU:er (DCGM) | OpenMetrics-läsare, profilen `dcgm` (port 9400) | deklarera den | `gpu.*` |

Ingen av dessa integrationer skickar någon genereringsförfrågan: agenten läser listor och mätvärden, laddar aldrig en modell och orsakar ingen kostnad.

## Ollama

En gång i minuten läser agenten tre API-rutter: versionen, de installerade modellerna (varaktigheten för denna lista är svarstiden) och de modeller som är laddade i minnet.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Mätvärde | Betydelse |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | installerade modeller, total diskplats |
| `ollama.model.size` | storlek på varje modell (taggarna `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | laddade modeller och använt minne |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | per laddad modell; under 100 % körs en del av modellen på CPU:n |
| `ollama.model.loaded.expires_in` | sekunder innan avlastning (saknas med `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | den laddade modellens kontext |
| `ollama.response_time` | varaktighet för modelllistan, i sekunder |

Kontroll `ollama.can_connect`: version, installerade och laddade modeller.

## Inferensservrar via OpenMetrics-läsaren

vLLM, LiteLLM, TGI och llama.cpp publicerar sina mätvärden i Prometheus-format. En inbyggd profil anger port, de bevarade familjerna, deras HYPHA-namn och de bevarade etiketterna:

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

Varje mål publicerar kontrollen `openmetrics.can_connect` och bär taggen `instance_name` (profilens namn, om inte `name` är satt). Hur läsaren fungerar (takter, histogram, serietak) beskrivs i [konfigurationen](/sv/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: pågående och väntande förfrågningar.
- `vllm.kv_cache.usage`: användning av KV-cachen, som andel (1 = full).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokens per sekund; `vllm.preemptions`, `vllm.requests.success` (taggen `finished_reason`).
- Latenser, i sekunder, med `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Bevarade etiketter: `model_name`, `engine`, `finished_reason`. Namn från tidigare vLLM-versioner (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) läses under samma HYPHA-namn.

### LiteLLM

Prometheus-mätvärden ingår i LiteLLM:s öppen källkod-utgåva. Slå på callbacken i dess konfiguration:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Sedan version 1.85 kräver `/metrics` en nyckel: ge den till agenten via `bearer_token_file` (en fil som bara agenten kan läsa), eller servera mätvärdena på en separat port.

- `litellm.requests`, `litellm.requests.failed`: gatewayns förfrågningar och fel, per sekund.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (sekunder) och `litellm.overhead.latency` (millisekunder), med sina percentiler.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (kostnad uppskattad av LiteLLM, per sekund).
- `litellm.deployment.state` (0 frisk, 1 delvis avbrott, 2 avbrott), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Bevarade etiketter: begärd modell, modell, modellgrupp, leverantör, svarskod, felklass. Användaren, dennes e-postadress, dennes IP-adress och hashen av dennes nyckel bevaras aldrig.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: kön och den aktuella batchen.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (taggen `err`).
- Varaktigheter i sekunder, med percentiler: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

Profilen följer namnen i TGI:s dokumentation. Docker-avbilden lyssnar på port 80 inne i containern: ange `url` för den publicerade porten.

### llama.cpp

Starta `llama-server` med `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (förfrågningar som väntar på en ledig plats).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokens per sekund.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: genomsnittlig genomströmning i tokens per sekund.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## NVIDIA-GPU:er

### Via nvidia-smi

Utan exportör läser agenten `nvidia-smi` var 30:e sekund. Integrationen är avstängd som standard:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Mätvärde | Betydelse |
|---|---|
| `gpu.count` | antal GPU:er |
| `gpu.utilization`, `gpu.memory.utilization` | användning av GPU:n och minneskontrollern (%) |
| `gpu.memory.total`, `.used`, `.free` (byte), `gpu.memory.usage` (%) | GPU-minne |
| `gpu.temperature`, `gpu.memory.temperature` | temperaturer (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | effekt |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | klockfrekvenser (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | fläkt (%), prestandatillstånd (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | ECC-fel sedan drivrutinen laddades |
| `gpu.throttle.thermal` | 1 när klockfrekvenserna sänks på grund av värme |
| `gpu.processes`, `gpu.process.memory` | beräkningsprocesser och minne per program (`process_name`) |

Taggar: `gpu` (index), `gpu_uuid`, `gpu_name`. Kontroller: `gpu.can_query` (nvidia-smi svarar, drivrutinen laddad och matchande sitt bibliotek) och `gpu.health` per GPU (kritisk: okorrigerade ECC-fel; varning: termisk nedstrypning).

Värden som GPU:n inte lämnar (`[N/A]`, enhetligt minne i Grace- och DGX Spark-maskiner, ingen fläkt) skickas inte. Ett fält som drivrutinen inte känner till tas bort från frågan och avläsningen återupptas.

### Via DCGM exporter

Med `dcgm-exporter` (Kubernetes, beräkningskluster) deklarerar du profilen `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Mätvärdena får samma namn som nvidia-smi-värdena när enheten är densamma (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` i byte sedan dcgm-exporter 4.9); de övriga behåller sitt eget namn: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, till och med 4.8), `gpu.utilization_ratio` (andel, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Taggar: `gpu`, `uuid`, `modelname`, samt `pod`, `namespace`, `container` på Kubernetes. Minnestemperaturen bevaras inte: DCGM rapporterar ett markörvärde på GPU:er utan sensor.

Välj nvidia-smi eller DCGM på en given maskin, inte båda.

## Övervakarmallar

Familjen **IA et GPU** (AI och GPU) i katalogen: Ollama onåbar eller långsam, inferensserver onåbar (per `instance_name`), inferenskö i vLLM eller TGI, tid till första token i vLLM, KV-cache i vLLM mättad, förfrågningar uppskjutna av llama.cpp, LiteLLM-deployment nere, GPU för varm, GPU mättad, GPU-minne fullt, GPU felaktig, nvidia-smi misslyckas, GPU-XID-fel.

## Färdiga instrumentpaneler

**Instrumentpaneler › Katalog**, familjen **IA et GPU** (AI och GPU): NVIDIA-GPU:er, Ollama, vLLM, LiteLLM, Text Generation Inference och llama.cpp.
