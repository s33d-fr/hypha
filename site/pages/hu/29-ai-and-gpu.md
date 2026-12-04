---
id: ai-gpu
path: /hu/docs/ai-and-gpu/
title: "MI és GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp és NVIDIA GPU-k"
nav: MI és GPU
section: Integrációk
order: 29
updated: 2026-11-20
description: "Figyelj MI-szervereket a HYPHA-val: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp, valamint NVIDIA GPU-k az nvidia-smi vagy a DCGM exporter segítségével."
lead: Következtetési sorok, késleltetések, tokenek, KV-gyorsítótár, betöltött modellek és GPU-állapot, az ügynök csak olvassa őket, és soha nem indít generálást.
---
## Áttekintés

| Szoftver | Gyűjtés | Bekapcsolás | Névtér |
|---|---|---|---|
| Ollama | helyi API (`/api/version`, `/api/tags`, `/api/ps`) | auto a `127.0.0.1:11434` címen | `ollama.*` |
| vLLM | OpenMetrics-olvasó, `vllm` profil (8000-es port) | deklarálni kell | `vllm.*` |
| LiteLLM | OpenMetrics-olvasó, `litellm` profil (4000-es port) | deklarálni kell | `litellm.*` |
| Text Generation Inference | OpenMetrics-olvasó, `tgi` profil (8080-as port) | deklarálni kell | `tgi.*` |
| llama.cpp (`llama-server`) | OpenMetrics-olvasó, `llamacpp` profil (8080-as port) | deklarálni kell | `llamacpp.*` |
| NVIDIA GPU-k | `nvidia-smi` | alapértelmezés szerint kikapcsolva | `gpu.*` |
| NVIDIA GPU-k (DCGM) | OpenMetrics-olvasó, `dcgm` profil (9400-as port) | deklarálni kell | `gpu.*` |

Ezen integrációk egyike sem küld generálási kérést: az ügynök listákat és metrikákat olvas, soha nem tölt be modellt, és nem okoz költséget.

## Ollama

Percenként egyszer az ügynök három API-útvonalat olvas: a verziót, a telepített modelleket (ennek a listának az időtartama a válaszidő) és a memóriába betöltött modelleket.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrika | Jelentés |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | telepített modellek, teljes lemezhely |
| `ollama.model.size` | az egyes modellek mérete (`ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization` címke) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | betöltött modellek és használt memória |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | betöltött modellenként; 100 % alatt a modell egy része a CPU-n fut |
| `ollama.model.loaded.expires_in` | a kiürítésig hátralévő másodpercek (`keep_alive: -1` esetén hiányzik) |
| `ollama.model.loaded.context_length` | a betöltött modell kontextusa |
| `ollama.response_time` | a modelllista időtartama másodpercben |

Ellenőrzés: `ollama.can_connect`: verzió, telepített és betöltött modellek.

## Következtetési szerverek az OpenMetrics-olvasón át

A vLLM, a LiteLLM, a TGI és a llama.cpp Prometheus-formátumban publikálja a metrikáit. A beépített profil megadja a portot, a megtartott családokat, azok HYPHA-beli nevét és a megtartott címkéket:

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

Minden célpont közzéteszi az `openmetrics.can_connect` ellenőrzést, és viseli az `instance_name` címkét (a profil neve, hacsak a `name` nincs megadva). Az olvasó működését (ráták, hisztogramok, adatsorkorlát) [a konfiguráció](/hu/docs/configuration/) írja le.

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: futó és várakozó kérések.
- `vllm.kv_cache.usage`: a KV-gyorsítótár használata törtként (1 = tele).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: token másodpercenként; `vllm.preemptions`, `vllm.requests.success` (`finished_reason` címke).
- Késleltetések másodpercben, `.avg`, `.p50`, `.p95`, `.p99` értékekkel: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Megtartott címkék: `model_name`, `engine`, `finished_reason`. A korábbi vLLM-verziók nevei (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) ugyanazokon a HYPHA-neveken olvashatók.

### LiteLLM

A Prometheus-metrikák a LiteLLM nyílt forráskódú kiadásának részei. Kapcsold be a callbacket a konfigurációjában:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Az 1.85-ös verzió óta a `/metrics` kulcsot kér: add át az ügynöknek a `bearer_token_file` beállítással (olyan fájl, amelyet csak az ügynök olvashat), vagy szolgáld ki a metrikákat külön porton.

- `litellm.requests`, `litellm.requests.failed`: átjáró-kérések és hibák másodpercenként.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (másodperc) és `litellm.overhead.latency` (ezredmásodperc), percentiliseikkel.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (a LiteLLM által becsült költés, másodpercenként).
- `litellm.deployment.state` (0 egészséges, 1 részleges kiesés, 2 kiesés), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Megtartott címkék: kért modell, modell, modellcsoport, szolgáltató, válaszkód, hibaosztály. A felhasználót, az e-mail-címét, az IP-címét és a kulcsa hash-ét soha nem tartjuk meg.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: a sor és az aktuális köteg.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (`err` címke).
- Időtartamok másodpercben, percentilisekkel: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

A profil a TGI dokumentációjának neveit követi. A Docker-kép a konténeren belül a 80-as porton figyel: add meg a közzétett port `url` értékét.

### llama.cpp

Indítsd a `llama-server` programot `--metrics` kapcsolóval.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (szabad slotra váró kérések).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: token másodpercenként.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: átlagos átbocsátás token/másodpercben.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## NVIDIA GPU-k

### Az nvidia-smi segítségével

Exporter nélkül az ügynök 30 másodpercenként olvassa az `nvidia-smi` kimenetét. Az integráció alapértelmezés szerint ki van kapcsolva:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metrika | Jelentés |
|---|---|
| `gpu.count` | a GPU-k száma |
| `gpu.utilization`, `gpu.memory.utilization` | a GPU és a memóriavezérlő terheltsége (%) |
| `gpu.memory.total`, `.used`, `.free` (bájt), `gpu.memory.usage` (%) | GPU-memória |
| `gpu.temperature`, `gpu.memory.temperature` | hőmérsékletek (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | teljesítményfelvétel |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | órajelek (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventilátor (%), teljesítményállapot (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | ECC-hibák az illesztőprogram betöltése óta |
| `gpu.throttle.thermal` | 1, ha az órajelek a hő miatt csökkentettek |
| `gpu.processes`, `gpu.process.memory` | számítási folyamatok és a program szerinti memória (`process_name`) |

Címkék: `gpu` (index), `gpu_uuid`, `gpu_name`. Ellenőrzések: `gpu.can_query` (az nvidia-smi válaszol, az illesztőprogram be van töltve, és megfelel a könyvtárának) és `gpu.health` GPU-nként (kritikus: nem javított ECC-hibák; figyelmeztetés: hő miatti lassulás).

Azokat az értékeket, amelyeket a GPU nem ad meg (`[N/A]`, a Grace és DGX Spark gépek egységes memóriája, ventilátor hiánya), nem küldjük el. Az illesztőprogram által nem ismert mezőt kivesszük a lekérdezésből, és az olvasás folytatódik.

### A DCGM exporteren át

A `dcgm-exporter` esetén (Kubernetes, számítási fürtök) deklaráld a `dcgm` profilt:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

A metrikák ugyanazt a nevet kapják, mint az nvidia-smi-é, ha az egység azonos (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` bájtban a dcgm-exporter 4.9 óta); a többi megtartja a saját nevét: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, a 4.8-ig), `gpu.utilization_ratio` (tört, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Címkék: `gpu`, `uuid`, `modelname`, Kubernetesen pedig `pod`, `namespace`, `container`. A memória hőmérsékletét nem tartjuk meg: a DCGM a szenzor nélküli GPU-kon egy őrértéket jelent.

Egy adott gépen az nvidia-smi és a DCGM közül válassz egyet, ne mindkettőt.

## Monitorsablonok

A katalógus **IA et GPU** (MI és GPU) családja: elérhetetlen vagy lassú Ollama, elérhetetlen következtetési szerver (`instance_name` szerint), vLLM- vagy TGI-következtetési sor, a vLLM első tokenig tartó ideje, telített vLLM KV-gyorsítótár, a llama.cpp által elhalasztott kérések, leállt LiteLLM-telepítés, túl forró GPU, telített GPU, tele GPU-memória, hibás GPU, hibázó nvidia-smi, GPU XID-hiba.

## Kész irányítópultok

**Irányítópultok › Katalógus**, **IA et GPU** (MI és GPU) család: NVIDIA GPU-k, Ollama, vLLM, LiteLLM, Text Generation Inference és llama.cpp.
