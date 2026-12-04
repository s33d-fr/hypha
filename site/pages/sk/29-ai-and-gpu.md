---
id: ai-gpu
path: /sk/docs/ai-and-gpu/
title: "AI a GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp a GPU NVIDIA"
nav: AI a GPU
section: Integrácie
order: 29
updated: 2026-11-20
description: "Sledujte servery AI pomocou HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp a GPU NVIDIA cez nvidia-smi alebo exportér DCGM."
lead: Fronty inferencie, latencie, tokeny, vyrovnávacia pamäť KV, načítané modely a zdravie GPU, čítané agentom iba na čítanie, ktorý nikdy nespustí generovanie.
---
## Prehľad

| Softvér | Zber | Zapnutie | Menný priestor |
|---|---|---|---|
| Ollama | lokálne API (`/api/version`, `/api/tags`, `/api/ps`) | auto na `127.0.0.1:11434` | `ollama.*` |
| vLLM | čítačka OpenMetrics, profil `vllm` (port 8000) | deklarujte ho | `vllm.*` |
| LiteLLM | čítačka OpenMetrics, profil `litellm` (port 4000) | deklarujte ho | `litellm.*` |
| Text Generation Inference | čítačka OpenMetrics, profil `tgi` (port 8080) | deklarujte ho | `tgi.*` |
| llama.cpp (`llama-server`) | čítačka OpenMetrics, profil `llamacpp` (port 8080) | deklarujte ho | `llamacpp.*` |
| GPU NVIDIA | `nvidia-smi` | v predvolenom stave vypnuté | `gpu.*` |
| GPU NVIDIA (DCGM) | čítačka OpenMetrics, profil `dcgm` (port 9400) | deklarujte ho | `gpu.*` |

Žiadna z týchto integrácií neodosiela požiadavku na generovanie: agent číta zoznamy a metriky, nikdy nenačítava model ani nevytvára náklady.

## Ollama

Raz za minútu agent číta tri cesty API: verziu, nainštalované modely (trvanie tohto zoznamu je čas odozvy) a modely načítané v pamäti.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrika | Význam |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | nainštalované modely, celkové miesto na disku |
| `ollama.model.size` | veľkosť každého modelu (štítky `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | načítané modely a využitá pamäť |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | za načítaný model. Pod 100 % časť modelu beží na CPU |
| `ollama.model.loaded.expires_in` | sekundy do uvoľnenia (chýba s `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | kontext načítaného modelu |
| `ollama.response_time` | trvanie zoznamu modelov, v sekundách |

Kontrola `ollama.can_connect`: verzia, nainštalované a načítané modely.

## Servery inferencie cez čítačku OpenMetrics

vLLM, LiteLLM, TGI a llama.cpp publikujú svoje metriky vo formáte Prometheus. Vstavaný profil určuje port, ponechané rodiny metrík, ich názvy v HYPHA a ponechané popisky:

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

Každý cieľ publikuje kontrolu `openmetrics.can_connect` a nesie štítok `instance_name` (názov profilu, ak nie je nastavené `name`). Fungovanie čítačky (rýchlosti, histogramy, limit radov) popisuje [konfigurácia](/sk/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: bežiace a čakajúce požiadavky.
- `vllm.kv_cache.usage`: využitie vyrovnávacej pamäte KV ako zlomok (1 = plná).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokeny za sekundu. `vllm.preemptions`, `vllm.requests.success` (štítok `finished_reason`).
- Latencie v sekundách, s `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Ponechané popisky: `model_name`, `engine`, `finished_reason`. Názvy zo skorších verzií vLLM (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) sa čítajú pod rovnakými názvami HYPHA.

### LiteLLM

Metriky Prometheus sú súčasťou open-source edície LiteLLM. Zapnite callback v jeho konfigurácii:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Od verzie 1.85 vyžaduje `/metrics` kľúč: odovzdajte ho agentovi cez `bearer_token_file` (súbor čitateľný len agentom) alebo poskytujte metriky na samostatnom porte.

- `litellm.requests`, `litellm.requests.failed`: požiadavky brány a zlyhania, za sekundu.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (sekundy) a `litellm.overhead.latency` (milisekundy), s ich percentilmi.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (útrata odhadnutá LiteLLM, za sekundu).
- `litellm.deployment.state` (0 zdravé, 1 čiastočný výpadok, 2 výpadok), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Ponechané popisky: požadovaný model, model, skupina modelov, poskytovateľ, kód odpovede, trieda chyby. Používateľ, jeho e-mailová adresa, jeho adresa IP a hash jeho kľúča sa nikdy neponechávajú.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: fronta a aktuálna dávka.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (štítok `err`).
- Trvania v sekundách, s percentilmi: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`. `tgi.request.generated_tokens`, `tgi.request.input_length`.

Profil sa riadi názvami z dokumentácie TGI. Obraz Dockeru počúva vnútri kontajnera na porte 80: nastavte `url` publikovaného portu.

### llama.cpp

Spustite `llama-server` s `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (požiadavky čakajúce na voľný slot).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokeny za sekundu.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: priemerná priepustnosť v tokenoch za sekundu.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## GPU NVIDIA

### Cez nvidia-smi

Bez exportéra agent číta `nvidia-smi` každých 30 sekúnd. Integrácia je v predvolenom stave vypnutá:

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
| `gpu.utilization`, `gpu.memory.utilization` | využitie GPU a radiča pamäte (%) |
| `gpu.memory.total`, `.used`, `.free` (bajty), `gpu.memory.usage` (%) | pamäť GPU |
| `gpu.temperature`, `gpu.memory.temperature` | teploty (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | príkon |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | takty (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventilátor (%), výkonový stav (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | chyby ECC od načítania ovládača |
| `gpu.throttle.thermal` | 1, keď sú takty znížené kvôli teplu |
| `gpu.processes`, `gpu.process.memory` | výpočtové procesy a pamäť na program (`process_name`) |

Štítky: `gpu` (index), `gpu_uuid`, `gpu_name`. Kontroly: `gpu.can_query` (nvidia-smi odpovedá, ovládač je načítaný a zodpovedá svojej knižnici) a `gpu.health` na GPU (kritická: neopravené chyby ECC. Upozornenie: tepelné spomalenie).

Hodnoty, ktoré GPU neposkytuje (`[N/A]`, zjednotená pamäť strojov Grace a DGX Spark, žiadny ventilátor), sa neodosielajú. Pole neznáme ovládaču sa z dopytu odstráni a čítanie pokračuje.

### Cez exportér DCGM

S `dcgm-exporter` (Kubernetes, výpočtové clustre) deklarujte profil `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Metriky majú rovnaké názvy ako tie z nvidia-smi, ak je jednotka rovnaká (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` v bajtoch od dcgm-exporter 4.9). Ostatné si ponechávajú svoj vlastný názov: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, do 4.8), `gpu.utilization_ratio` (zlomok, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Štítky: `gpu`, `uuid`, `modelname` a `pod`, `namespace`, `container` v Kubernetes. Teplota pamäte sa neponecháva: DCGM pri GPU bez snímača hlási zástupnú hodnotu.

Na jednom stroji zvoľte nvidia-smi, alebo DCGM, nie oboje.

## Šablóny monitorov

Rodina **IA et GPU** (AI a GPU) v katalógu: Ollama nedostupná alebo pomalá, server inferencie nedostupný (podľa `instance_name`), fronta inferencie vLLM alebo TGI, čas do prvého tokenu vLLM, nasýtená vyrovnávacia pamäť KV vLLM, požiadavky odložené llama.cpp, nasadenie LiteLLM nedostupné, GPU príliš horúce, GPU nasýtené, pamäť GPU plná, GPU chybné, nvidia-smi zlyháva, chyba XID GPU.

## Hotové prístrojové panely

**Prístrojové panely › Katalóg**, rodina **IA et GPU** (AI a GPU): GPU NVIDIA, Ollama, vLLM, LiteLLM, Text Generation Inference a llama.cpp.
