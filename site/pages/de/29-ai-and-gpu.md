---
id: ai-gpu
path: /de/docs/ai-and-gpu/
title: "KI und GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp und NVIDIA-GPUs"
nav: KI und GPU
section: Integrationen
order: 29
updated: 2026-11-20
description: "KI-Server mit HYPHA überwachen: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp und NVIDIA-GPUs über nvidia-smi oder den DCGM-Exporter."
lead: Inferenz-Queues, Latenzen, Tokens, KV-Cache, geladene Modelle und GPU-Gesundheit, vom Agent schreibgeschützt ausgelesen, der nie eine Generierung startet.
---
## Auf einen Blick

| Software | Erfassung | Aktivierung | Namespace |
|---|---|---|---|
| Ollama | lokale API (`/api/version`, `/api/tags`, `/api/ps`) | auto auf `127.0.0.1:11434` | `ollama.*` |
| vLLM | OpenMetrics-Reader, Profil `vllm` (Port 8000) | deklarieren | `vllm.*` |
| LiteLLM | OpenMetrics-Reader, Profil `litellm` (Port 4000) | deklarieren | `litellm.*` |
| Text Generation Inference | OpenMetrics-Reader, Profil `tgi` (Port 8080) | deklarieren | `tgi.*` |
| llama.cpp (`llama-server`) | OpenMetrics-Reader, Profil `llamacpp` (Port 8080) | deklarieren | `llamacpp.*` |
| NVIDIA-GPUs | `nvidia-smi` | standardmäßig aus | `gpu.*` |
| NVIDIA-GPUs (DCGM) | OpenMetrics-Reader, Profil `dcgm` (Port 9400) | deklarieren | `gpu.*` |

Keine dieser Integrationen sendet eine Generierungsanfrage: Der Agent liest Listen und Metriken, lädt nie ein Modell und verursacht keine Kosten.

## Ollama

Einmal pro Minute liest der Agent drei API-Routen: die Version, die installierten Modelle (die Dauer dieser Liste ist die Antwortzeit) und die im Speicher geladenen Modelle.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrik | Bedeutung |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | installierte Modelle, gesamter Speicherplatz auf dem Datenträger |
| `ollama.model.size` | Größe jedes Modells (Tags `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | geladene Modelle und belegter Speicher |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | pro geladenem Modell; unter 100 % läuft ein Teil des Modells auf der CPU |
| `ollama.model.loaded.expires_in` | Sekunden bis zum Entladen (fehlt bei `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | Kontext des geladenen Modells |
| `ollama.response_time` | Dauer der Modellliste, in Sekunden |

Prüfung `ollama.can_connect`: Version, installierte und geladene Modelle.

## Inferenzserver über den OpenMetrics-Reader

vLLM, LiteLLM, TGI und llama.cpp veröffentlichen ihre Metriken im Prometheus-Format. Ein eingebautes Profil legt Port, behaltene Familien, ihre HYPHA-Namen und die behaltenen Labels fest:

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

Jedes Ziel veröffentlicht die Prüfung `openmetrics.can_connect` und trägt den Tag `instance_name` (den Profilnamen, sofern nicht `name` gesetzt ist). Wie der Reader arbeitet (Raten, Histogramme, Serienlimit), ist in [der Konfiguration](/de/docs/configuration/) beschrieben.

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: laufende und wartende Anfragen.
- `vllm.kv_cache.usage`: Belegung des KV-Caches als Bruchteil (1 = voll).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: Tokens pro Sekunde; `vllm.preemptions`, `vllm.requests.success` (Tag `finished_reason`).
- Latenzen in Sekunden, mit `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Behaltene Labels: `model_name`, `engine`, `finished_reason`. Namen früherer vLLM-Versionen (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) werden unter denselben HYPHA-Namen gelesen.

### LiteLLM

Prometheus-Metriken gehören zur Open-Source-Edition von LiteLLM. Schalten Sie den Callback in seiner Konfiguration ein:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Seit Version 1.85 verlangt `/metrics` einen Schlüssel: Übergeben Sie ihn dem Agent über `bearer_token_file` (eine Datei, die nur der Agent lesen kann), oder stellen Sie die Metriken auf einem separaten Port bereit.

- `litellm.requests`, `litellm.requests.failed`: Gateway-Anfragen und Fehler, pro Sekunde.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (Sekunden) und `litellm.overhead.latency` (Millisekunden), mit ihren Perzentilen.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (von LiteLLM geschätzte Ausgaben, pro Sekunde).
- `litellm.deployment.state` (0 gesund, 1 Teilausfall, 2 Ausfall), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Behaltene Labels: angefragtes Modell, Modell, Modellgruppe, Anbieter, Antwortcode, Fehlerklasse. Der Benutzer, seine E-Mail-Adresse, seine IP-Adresse und der Hash seines Schlüssels werden nie behalten.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: Queue und aktueller Batch.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (Tag `err`).
- Dauern in Sekunden, mit Perzentilen: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

Das Profil folgt den Namen der TGI-Dokumentation. Das Docker-Image lauscht im Container auf Port 80: Setzen Sie die `url` des veröffentlichten Ports.

### llama.cpp

Starten Sie `llama-server` mit `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (Anfragen, die auf einen freien Slot warten).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: Tokens pro Sekunde.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: mittlerer Durchsatz in Tokens pro Sekunde.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## NVIDIA-GPUs

### Über nvidia-smi

Ohne Exporter liest der Agent `nvidia-smi` alle 30 Sekunden. Die Integration ist standardmäßig aus:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metrik | Bedeutung |
|---|---|
| `gpu.count` | Anzahl der GPUs |
| `gpu.utilization`, `gpu.memory.utilization` | Auslastung von GPU und Speichercontroller (%) |
| `gpu.memory.total`, `.used`, `.free` (Bytes), `gpu.memory.usage` (%) | GPU-Speicher |
| `gpu.temperature`, `gpu.memory.temperature` | Temperaturen (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | Leistungsaufnahme |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | Taktraten (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | Lüfter (%), Leistungszustand (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | ECC-Fehler seit dem Laden des Treibers |
| `gpu.throttle.thermal` | 1, wenn die Taktraten wegen Hitze reduziert sind |
| `gpu.processes`, `gpu.process.memory` | Compute-Prozesse und Speicher pro Programm (`process_name`) |

Tags: `gpu` (Index), `gpu_uuid`, `gpu_name`. Prüfungen: `gpu.can_query` (nvidia-smi antwortet, Treiber geladen und zu seiner Bibliothek passend) und `gpu.health` pro GPU (kritisch: unkorrigierte ECC-Fehler; Warnung: thermische Drosselung).

Werte, die die GPU nicht liefert (`[N/A]`, Unified Memory auf Grace- und DGX-Spark-Maschinen, kein Lüfter), werden nicht gesendet. Ein dem Treiber unbekanntes Feld wird aus der Abfrage entfernt, und das Lesen wird fortgesetzt.

### Über den DCGM-Exporter

Mit `dcgm-exporter` (Kubernetes, Compute-Cluster) deklarieren Sie das Profil `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Die Metriken tragen dieselben Namen wie die von nvidia-smi, wenn die Einheit dieselbe ist (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` in Bytes seit dcgm-exporter 4.9); die übrigen behalten ihren eigenen Namen: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, bis 4.8), `gpu.utilization_ratio` (Bruchteil, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Tags: `gpu`, `uuid`, `modelname`, sowie `pod`, `namespace`, `container` unter Kubernetes. Die Speichertemperatur wird nicht behalten: DCGM meldet bei GPUs ohne Sensor einen Platzhalterwert.

Wählen Sie auf einer Maschine nvidia-smi oder DCGM, nicht beides.

## Monitor-Vorlagen

Familie **IA et GPU** (KI und GPU) des Katalogs: Ollama nicht erreichbar oder langsam, Inferenzserver nicht erreichbar (nach `instance_name`), Inferenz-Queue bei vLLM oder TGI, vLLM Time to First Token, vLLM-KV-Cache ausgelastet, von llama.cpp zurückgestellte Anfragen, LiteLLM-Deployment ausgefallen, GPU zu heiß, GPU ausgelastet, GPU-Speicher voll, GPU gestört, nvidia-smi schlägt fehl, GPU-XID-Fehler.

## Fertige Dashboards

**Dashboards › Katalog**, Familie **IA et GPU** (KI und GPU): NVIDIA-GPUs, Ollama, vLLM, LiteLLM, Text Generation Inference und llama.cpp.
