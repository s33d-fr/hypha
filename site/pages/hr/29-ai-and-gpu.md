---
id: ai-gpu
path: /hr/docs/ai-and-gpu/
title: "AI i GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp i NVIDIA GPU-ovi"
nav: AI i GPU
section: Integracije
order: 29
updated: 2026-11-20
description: "Nadzirite AI poslužitelje pomoću HYPHA-e: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp i NVIDIA GPU-ovi preko nvidia-smi ili DCGM exportera."
lead: Redovi inferencije, latencije, tokeni, KV cache, učitani modeli i zdravlje GPU-a, koje agent čita samo za čitanje i nikad ne pokreće generiranje.
---
## Ukratko

| Softver | Prikupljanje | Uključivanje | Imenski prostor |
|---|---|---|---|
| Ollama | lokalni API (`/api/version`, `/api/tags`, `/api/ps`) | automatski na `127.0.0.1:11434` | `ollama.*` |
| vLLM | OpenMetrics čitač, profil `vllm` (port 8000) | deklarirajte ga | `vllm.*` |
| LiteLLM | OpenMetrics čitač, profil `litellm` (port 4000) | deklarirajte ga | `litellm.*` |
| Text Generation Inference | OpenMetrics čitač, profil `tgi` (port 8080) | deklarirajte ga | `tgi.*` |
| llama.cpp (`llama-server`) | OpenMetrics čitač, profil `llamacpp` (port 8080) | deklarirajte ga | `llamacpp.*` |
| NVIDIA GPU-ovi | `nvidia-smi` | prema zadanim postavkama isključeno | `gpu.*` |
| NVIDIA GPU-ovi (DCGM) | OpenMetrics čitač, profil `dcgm` (port 9400) | deklarirajte ga | `gpu.*` |

Nijedna od tih integracija ne šalje zahtjev za generiranje: agent čita popise i metrike, nikad ne učitava model i ne stvara trošak.

## Ollama

Jednom u minuti agent čita tri rute API-ja: verziju, instalirane modele (trajanje tog popisa je vrijeme odziva) i modele učitane u memoriju.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrika | Značenje |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | instalirani modeli, ukupni prostor na disku |
| `ollama.model.size` | veličina svakog modela (oznake `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | učitani modeli i zauzeta memorija |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | po učitanom modelu; ispod 100 % dio modela radi na CPU-u |
| `ollama.model.loaded.expires_in` | sekunde do istovara (nema ga uz `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | kontekst učitanog modela |
| `ollama.response_time` | trajanje popisa modela, u sekundama |

Provjera `ollama.can_connect`: verzija, instalirani i učitani modeli.

## Poslužitelji inferencije preko OpenMetrics čitača

vLLM, LiteLLM, TGI i llama.cpp objavljuju svoje metrike u formatu Prometheus. Ugrađeni profil određuje port, zadržane obitelji, njihove HYPHA nazive i zadržane naljepnice:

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

Svaki cilj objavljuje provjeru `openmetrics.can_connect` i nosi oznaku `instance_name` (naziv profila, osim ako je zadan `name`). Kako čitač radi (stope, histogrami, ograničenje broja serija) opisano je u [konfiguraciji](/hr/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: zahtjevi u izvođenju i na čekanju.
- `vllm.kv_cache.usage`: popunjenost KV cachea kao razlomak (1 = pun).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokeni u sekundi; `vllm.preemptions`, `vllm.requests.success` (oznaka `finished_reason`).
- Latencije, u sekundama, s `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Zadržane naljepnice: `model_name`, `engine`, `finished_reason`. Nazivi iz starijih verzija vLLM-a (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) čitaju se pod istim HYPHA nazivima.

### LiteLLM

Prometheus metrike dio su LiteLLM-ove otvorene (open-source) edicije. Uključite callback u njegovoj konfiguraciji:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Od verzije 1.85 `/metrics` traži ključ: dajte ga agentu preko `bearer_token_file` (datoteka koju može čitati samo agent) ili poslužujte metrike na zasebnom portu.

- `litellm.requests`, `litellm.requests.failed`: zahtjevi i neuspjesi gatewaya, u sekundi.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (sekunde) i `litellm.overhead.latency` (milisekunde), s njihovim percentilima.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (potrošnja koju procjenjuje LiteLLM, u sekundi).
- `litellm.deployment.state` (0 ispravan, 1 djelomičan ispad, 2 ispad), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Zadržane naljepnice: traženi model, model, grupa modela, pružatelj, kôd odgovora, klasa pogreške. Korisnik, njegova e-adresa, njegova IP adresa i hash njegova ključa nikad se ne zadržavaju.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: red i trenutna serija.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (oznaka `err`).
- Trajanja u sekundama, s percentilima: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

Profil slijedi nazive iz TGI dokumentacije. Docker slika sluša na portu 80 unutar spremnika: zadajte `url` objavljenog porta.

### llama.cpp

Pokrenite `llama-server` s `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (zahtjevi koji čekaju slobodan slot).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokeni u sekundi.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: prosječna propusnost u tokenima u sekundi.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## NVIDIA GPU-ovi

### Preko nvidia-smi

Bez exportera agent čita `nvidia-smi` svakih 30 sekundi. Integracija je prema zadanim postavkama isključena:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metrika | Značenje |
|---|---|
| `gpu.count` | broj GPU-ova |
| `gpu.utilization`, `gpu.memory.utilization` | iskorištenost GPU-a i kontrolera memorije (%) |
| `gpu.memory.total`, `.used`, `.free` (bajtovi), `gpu.memory.usage` (%) | memorija GPU-a |
| `gpu.temperature`, `gpu.memory.temperature` | temperature (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | snaga |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | taktovi (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventilator (%), stanje performansi (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | ECC pogreške od učitavanja upravljačkog programa |
| `gpu.throttle.thermal` | 1 kad su taktovi smanjeni zbog topline |
| `gpu.processes`, `gpu.process.memory` | računski procesi i memorija po programu (`process_name`) |

Oznake: `gpu` (indeks), `gpu_uuid`, `gpu_name`. Provjere: `gpu.can_query` (nvidia-smi odgovara, upravljački program je učitan i odgovara svojoj biblioteci) i `gpu.health` po GPU-u (kritično: neispravljene ECC pogreške; upozorenje: toplinsko usporavanje).

Vrijednosti koje GPU ne daje (`[N/A]`, objedinjena memorija strojeva Grace i DGX Spark, bez ventilatora) ne šalju se. Polje nepoznato upravljačkom programu uklanja se iz upita i čitanje se nastavlja.

### Preko DCGM exportera

S `dcgm-exporter` (Kubernetes, računalni klasteri) deklarirajte profil `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Metrike dobivaju ista imena kao one iz nvidia-smi kad je jedinica ista (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` u bajtovima od dcgm-exporter 4.9); ostale zadržavaju svoje ime: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, do 4.8), `gpu.utilization_ratio` (razlomak, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Oznake: `gpu`, `uuid`, `modelname` te `pod`, `namespace`, `container` na Kubernetesu. Temperatura memorije ne zadržava se: DCGM na GPU-ovima bez senzora javlja kontrolnu vrijednost.

Na pojedinom stroju odaberite nvidia-smi ili DCGM, ne oboje.

## Predlošci monitora

Obitelj **IA et GPU** (AI i GPU) kataloga: Ollama nedostupna ili spora, poslužitelj inferencije nedostupan (po `instance_name`), red inferencije vLLM-a ili TGI-ja, vrijeme do prvog tokena u vLLM-u, KV cache u vLLM-u zasićen, zahtjevi koje llama.cpp odgađa, LiteLLM deployment ne radi, GPU pretopao, GPU zasićen, memorija GPU-a puna, GPU neispravan, nvidia-smi ne uspijeva, XID pogreška GPU-a.

## Gotove nadzorne ploče

**Nadzorne ploče › Katalog**, obitelj **IA et GPU** (AI i GPU): NVIDIA GPU-ovi, Ollama, vLLM, LiteLLM, Text Generation Inference i llama.cpp.
