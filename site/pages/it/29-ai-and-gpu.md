---
id: ai-gpu
path: /it/docs/ai-and-gpu/
title: "IA e GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp e GPU NVIDIA"
nav: IA e GPU
section: Integrazioni
order: 29
updated: 2026-11-20
description: "Monitora i server di IA con HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp e GPU NVIDIA tramite nvidia-smi o il DCGM exporter."
lead: Code di inferenza, latenze, token, KV cache, modelli caricati e salute delle GPU, letti in sola lettura dall’agente, che non avvia mai una generazione.
---
## In sintesi

| Software | Raccolta | Attivazione | Namespace |
|---|---|---|---|
| Ollama | API locale (`/api/version`, `/api/tags`, `/api/ps`) | auto su `127.0.0.1:11434` | `ollama.*` |
| vLLM | lettore OpenMetrics, profilo `vllm` (porta 8000) | da dichiarare | `vllm.*` |
| LiteLLM | lettore OpenMetrics, profilo `litellm` (porta 4000) | da dichiarare | `litellm.*` |
| Text Generation Inference | lettore OpenMetrics, profilo `tgi` (porta 8080) | da dichiarare | `tgi.*` |
| llama.cpp (`llama-server`) | lettore OpenMetrics, profilo `llamacpp` (porta 8080) | da dichiarare | `llamacpp.*` |
| GPU NVIDIA | `nvidia-smi` | disattivata per impostazione predefinita | `gpu.*` |
| GPU NVIDIA (DCGM) | lettore OpenMetrics, profilo `dcgm` (porta 9400) | da dichiarare | `gpu.*` |

Nessuna di queste integrazioni invia una richiesta di generazione: l’agente legge elenchi e metriche, non carica mai un modello e non genera alcun costo.

## Ollama

Una volta al minuto l’agente legge tre route dell’API: la versione, i modelli installati (la durata di questo elenco è il tempo di risposta) e i modelli caricati in memoria.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrica | Significato |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | modelli installati, spazio su disco totale |
| `ollama.model.size` | dimensione di ciascun modello (tag `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | modelli caricati e memoria in uso |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | per modello caricato; sotto il 100 %, una parte del modello gira sulla CPU |
| `ollama.model.loaded.expires_in` | secondi prima dello scaricamento (assente con `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | contesto del modello caricato |
| `ollama.response_time` | durata dell’elenco dei modelli, in secondi |

Controllo `ollama.can_connect`: versione, modelli installati e caricati.

## Server di inferenza tramite il lettore OpenMetrics

vLLM, LiteLLM, TGI e llama.cpp pubblicano le loro metriche in formato Prometheus. Un profilo integrato definisce la porta, le famiglie conservate, i loro nomi HYPHA e le label mantenute:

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

Ogni destinazione pubblica il controllo `openmetrics.can_connect` e porta il tag `instance_name` (il nome del profilo, a meno che `name` sia impostato). Il funzionamento del lettore (tassi, histogram, limite di serie) è descritto nella [configurazione](/it/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: richieste in esecuzione e in attesa.
- `vllm.kv_cache.usage`: uso della KV cache, come frazione (1 = piena).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: token al secondo; `vllm.preemptions`, `vllm.requests.success` (tag `finished_reason`).
- Latenze, in secondi, con `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Label mantenute: `model_name`, `engine`, `finished_reason`. I nomi delle versioni precedenti di vLLM (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) vengono letti con gli stessi nomi HYPHA.

### LiteLLM

Le metriche Prometheus fanno parte dell’edizione open source di LiteLLM. Attiva il callback nella sua configurazione:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Dalla versione 1.85, `/metrics` richiede una chiave: forniscila all’agente tramite `bearer_token_file` (un file leggibile solo dall’agente), oppure servi le metriche su una porta separata.

- `litellm.requests`, `litellm.requests.failed`: richieste e fallimenti del gateway, al secondo.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (secondi) e `litellm.overhead.latency` (millisecondi), con i loro percentili.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (spesa stimata da LiteLLM, al secondo).
- `litellm.deployment.state` (0 in salute, 1 disservizio parziale, 2 disservizio), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Label mantenute: modello richiesto, modello, gruppo di modelli, provider, codice di risposta, classe di errore. L’utente, il suo indirizzo email, il suo indirizzo IP e l’hash della sua chiave non vengono mai conservati.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: coda e batch corrente.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (tag `err`).
- Durate in secondi, con percentili: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

Il profilo segue i nomi della documentazione di TGI. L’immagine Docker è in ascolto sulla porta 80 all’interno del container: imposta l’`url` della porta pubblicata.

### llama.cpp

Avvia `llama-server` con `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (richieste in attesa di uno slot libero).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: token al secondo.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: throughput medio in token al secondo.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## GPU NVIDIA

### Tramite nvidia-smi

Senza exporter, l’agente legge `nvidia-smi` ogni 30 secondi. L’integrazione è disattivata per impostazione predefinita:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metrica | Significato |
|---|---|
| `gpu.count` | numero di GPU |
| `gpu.utilization`, `gpu.memory.utilization` | uso della GPU e del controller di memoria (%) |
| `gpu.memory.total`, `.used`, `.free` (byte), `gpu.memory.usage` (%) | memoria della GPU |
| `gpu.temperature`, `gpu.memory.temperature` | temperature (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | potenza |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | frequenze (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventola (%), stato di prestazione (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | errori ECC dal caricamento del driver |
| `gpu.throttle.thermal` | 1 quando le frequenze sono ridotte a causa del calore |
| `gpu.processes`, `gpu.process.memory` | processi di calcolo e memoria per programma (`process_name`) |

Tag: `gpu` (indice), `gpu_uuid`, `gpu_name`. Controlli: `gpu.can_query` (nvidia-smi risponde, driver caricato e corrispondente alla sua libreria) e `gpu.health` per GPU (critico: errori ECC non corretti; avvertimento: rallentamento termico).

I valori che la GPU non fornisce (`[N/A]`, memoria unificata delle macchine Grace e DGX Spark, assenza di ventola) non vengono inviati. Un campo sconosciuto al driver viene rimosso dalla query e la lettura riprende.

### Tramite il DCGM exporter

Con `dcgm-exporter` (Kubernetes, cluster di calcolo), dichiara il profilo `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Le metriche prendono gli stessi nomi di quelle di nvidia-smi quando l’unità è la stessa (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` in byte da dcgm-exporter 4.9); le altre conservano il proprio nome: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, fino alla 4.8), `gpu.utilization_ratio` (frazione, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Tag: `gpu`, `uuid`, `modelname`, e `pod`, `namespace`, `container` su Kubernetes. La temperatura della memoria non viene conservata: DCGM riporta un valore sentinella sulle GPU senza sensore.

Scegli nvidia-smi o DCGM su una data macchina, non entrambi.

## Modelli di monitor

Famiglia **IA et GPU** (IA e GPU) del catalogo: Ollama irraggiungibile o lento, server di inferenza irraggiungibile (per `instance_name`), coda di inferenza vLLM o TGI, time to first token di vLLM, KV cache di vLLM satura, richieste differite da llama.cpp, deployment LiteLLM giù, GPU troppo calda, GPU satura, memoria GPU piena, GPU difettosa, nvidia-smi in errore, errore XID della GPU.

## Dashboard pronte all’uso

**Dashboard › Catalogo**, famiglia **IA et GPU** (IA e GPU): GPU NVIDIA, Ollama, vLLM, LiteLLM, Text Generation Inference e llama.cpp.
