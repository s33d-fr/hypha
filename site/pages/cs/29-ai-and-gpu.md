---
id: ai-gpu
path: /cs/docs/ai-and-gpu/
title: "AI a GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp a GPU NVIDIA"
nav: AI a GPU
section: Integrace
order: 29
updated: 2026-11-20
description: "Sledujte servery AI pomocí HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp a GPU NVIDIA přes nvidia-smi nebo exportér DCGM."
lead: Fronty inference, latence, tokeny, mezipaměť KV, načtené modely a zdraví GPU, čtené agentem pouze pro čtení, který nikdy nespustí generování.
---
## Přehled

| Software | Sběr | Zapnutí | Jmenný prostor |
|---|---|---|---|
| Ollama | místní API (`/api/version`, `/api/tags`, `/api/ps`) | auto na `127.0.0.1:11434` | `ollama.*` |
| vLLM | čtečka OpenMetrics, profil `vllm` (port 8000) | deklarujte jej | `vllm.*` |
| LiteLLM | čtečka OpenMetrics, profil `litellm` (port 4000) | deklarujte jej | `litellm.*` |
| Text Generation Inference | čtečka OpenMetrics, profil `tgi` (port 8080) | deklarujte jej | `tgi.*` |
| llama.cpp (`llama-server`) | čtečka OpenMetrics, profil `llamacpp` (port 8080) | deklarujte jej | `llamacpp.*` |
| GPU NVIDIA | `nvidia-smi` | ve výchozím stavu vypnuto | `gpu.*` |
| GPU NVIDIA (DCGM) | čtečka OpenMetrics, profil `dcgm` (port 9400) | deklarujte jej | `gpu.*` |

Žádná z těchto integrací neodesílá požadavek na generování: agent čte seznamy a metriky, nikdy nenačítá model ani nevytváří náklady.

## Ollama

Jednou za minutu agent čte tři cesty API: verzi, nainstalované modely (doba trvání tohoto seznamu je doba odezvy) a modely načtené v paměti.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrika | Význam |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | nainstalované modely, celkové místo na disku |
| `ollama.model.size` | velikost každého modelu (štítky `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | načtené modely a využitá paměť |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | za načtený model. Pod 100 % část modelu běží na CPU |
| `ollama.model.loaded.expires_in` | sekundy do uvolnění (chybí s `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | kontext načteného modelu |
| `ollama.response_time` | doba trvání seznamu modelů, v sekundách |

Kontrola `ollama.can_connect`: verze, nainstalované a načtené modely.

## Servery inference přes čtečku OpenMetrics

vLLM, LiteLLM, TGI a llama.cpp publikují své metriky ve formátu Prometheus. Vestavěný profil určuje port, ponechané rodiny metrik, jejich názvy v HYPHA a ponechané popisky:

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

Každý cíl publikuje kontrolu `openmetrics.can_connect` a nese štítek `instance_name` (název profilu, pokud není nastaveno `name`). Fungování čtečky (rychlosti, histogramy, limit řad) popisuje [konfigurace](/cs/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: běžící a čekající požadavky.
- `vllm.kv_cache.usage`: využití mezipaměti KV jako zlomek (1 = plná).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokeny za sekundu. `vllm.preemptions`, `vllm.requests.success` (štítek `finished_reason`).
- Latence v sekundách, s `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Ponechané popisky: `model_name`, `engine`, `finished_reason`. Názvy z dřívějších verzí vLLM (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) se čtou pod stejnými názvy HYPHA.

### LiteLLM

Metriky Prometheus jsou součástí open-source edice LiteLLM. Zapněte callback v jeho konfiguraci:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Od verze 1.85 vyžaduje `/metrics` klíč: předejte jej agentovi přes `bearer_token_file` (soubor čitelný jen agentem) nebo poskytujte metriky na samostatném portu.

- `litellm.requests`, `litellm.requests.failed`: požadavky brány a selhání, za sekundu.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (sekundy) a `litellm.overhead.latency` (milisekundy), s jejich percentily.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (útrata odhadnutá LiteLLM, za sekundu).
- `litellm.deployment.state` (0 zdravé, 1 částečný výpadek, 2 výpadek), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Ponechané popisky: požadovaný model, model, skupina modelů, poskytovatel, kód odpovědi, třída chyby. Uživatel, jeho e-mailová adresa, jeho adresa IP a hash jeho klíče se nikdy neponechávají.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: fronta a aktuální dávka.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (štítek `err`).
- Doby trvání v sekundách, s percentily: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`. `tgi.request.generated_tokens`, `tgi.request.input_length`.

Profil se řídí názvy z dokumentace TGI. Obraz Dockeru naslouchá uvnitř kontejneru na portu 80: nastavte `url` publikovaného portu.

### llama.cpp

Spusťte `llama-server` s `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (požadavky čekající na volný slot).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokeny za sekundu.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: průměrná propustnost v tokenech za sekundu.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## GPU NVIDIA

### Přes nvidia-smi

Bez exportéru agent čte `nvidia-smi` každých 30 sekund. Integrace je ve výchozím stavu vypnutá:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metrika | Význam |
|---|---|
| `gpu.count` | počet GPU |
| `gpu.utilization`, `gpu.memory.utilization` | využití GPU a řadiče paměti (%) |
| `gpu.memory.total`, `.used`, `.free` (bajty), `gpu.memory.usage` (%) | paměť GPU |
| `gpu.temperature`, `gpu.memory.temperature` | teploty (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | příkon |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | takty (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventilátor (%), výkonový stav (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | chyby ECC od načtení ovladače |
| `gpu.throttle.thermal` | 1, když jsou takty sníženy kvůli teplu |
| `gpu.processes`, `gpu.process.memory` | výpočetní procesy a paměť na program (`process_name`) |

Štítky: `gpu` (index), `gpu_uuid`, `gpu_name`. Kontroly: `gpu.can_query` (nvidia-smi odpovídá, ovladač je načten a odpovídá své knihovně) a `gpu.health` na GPU (kritická: neopravené chyby ECC. Upozornění: tepelné zpomalení).

Hodnoty, které GPU neposkytuje (`[N/A]`, sjednocená paměť strojů Grace a DGX Spark, žádný ventilátor), se neodesílají. Pole neznámé ovladači se z dotazu odstraní a čtení pokračuje.

### Přes exportér DCGM

S `dcgm-exporter` (Kubernetes, výpočetní clustery) deklarujte profil `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Metriky mají stejné názvy jako ty z nvidia-smi, pokud je jednotka stejná (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` v bajtech od dcgm-exporter 4.9). Ostatní si ponechávají svůj vlastní název: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, do 4.8), `gpu.utilization_ratio` (zlomek, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Štítky: `gpu`, `uuid`, `modelname` a `pod`, `namespace`, `container` v Kubernetes. Teplota paměti se neponechává: DCGM u GPU bez čidla hlásí zástupnou hodnotu.

Na jednom stroji zvolte nvidia-smi, nebo DCGM, ne obojí.

## Šablony monitorů

Rodina **IA et GPU** (AI a GPU) v katalogu: Ollama nedostupná nebo pomalá, server inference nedostupný (podle `instance_name`), fronta inference vLLM nebo TGI, doba do prvního tokenu vLLM, nasycená mezipaměť KV vLLM, požadavky odložené llama.cpp, nasazení LiteLLM nedostupné, GPU příliš horké, GPU nasycené, paměť GPU plná, GPU vadné, nvidia-smi selhává, chyba XID GPU.

## Hotové řídicí panely

**Řídicí panely › Katalog**, rodina **IA et GPU** (AI a GPU): GPU NVIDIA, Ollama, vLLM, LiteLLM, Text Generation Inference a llama.cpp.
