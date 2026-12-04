---
id: ai-gpu
path: /sl/docs/ai-and-gpu/
title: "UI in GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp in grafične kartice NVIDIA"
nav: UI in GPU
section: Integracije
order: 29
updated: 2026-11-20
description: "Nadzorujte strežnike umetne inteligence s HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp in grafične kartice NVIDIA prek nvidia-smi ali izvoznika DCGM."
lead: Čakalne vrste inference, zakasnitve, žetoni, predpomnilnik KV, naloženi modeli in zdravje GPU, ki jih agent bere samo za branje in nikoli ne zažene generiranja.
---
## Na kratko

| Programska oprema | Zbiranje | Vklop | Imenski prostor |
|---|---|---|---|
| Ollama | lokalni API (`/api/version`, `/api/tags`, `/api/ps`) | samodejno na `127.0.0.1:11434` | `ollama.*` |
| vLLM | bralnik OpenMetrics, profil `vllm` (vrata 8000) | deklarirajte ga | `vllm.*` |
| LiteLLM | bralnik OpenMetrics, profil `litellm` (vrata 4000) | deklarirajte ga | `litellm.*` |
| Text Generation Inference | bralnik OpenMetrics, profil `tgi` (vrata 8080) | deklarirajte ga | `tgi.*` |
| llama.cpp (`llama-server`) | bralnik OpenMetrics, profil `llamacpp` (vrata 8080) | deklarirajte ga | `llamacpp.*` |
| Grafične kartice NVIDIA | `nvidia-smi` | privzeto izklopljeno | `gpu.*` |
| Grafične kartice NVIDIA (DCGM) | bralnik OpenMetrics, profil `dcgm` (vrata 9400) | deklarirajte ga | `gpu.*` |

Nobena od teh integracij ne pošilja zahteve za generiranje: agent bere sezname in metrike, nikoli ne naloži modela in ne povzroča stroškov.

## Ollama

Enkrat na minuto agent prebere tri poti API: različico, nameščene modele (trajanje tega seznama je odzivni čas) in modele, naložene v pomnilnik.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrika | Pomen |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | nameščeni modeli, skupni prostor na disku |
| `ollama.model.size` | velikost vsakega modela (oznake `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | naloženi modeli in uporabljeni pomnilnik |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | na naloženi model; pod 100 % se del modela izvaja na CPE |
| `ollama.model.loaded.expires_in` | sekunde do razlaganja (odsotno pri `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | kontekst naloženega modela |
| `ollama.response_time` | trajanje seznama modelov v sekundah |

Preverjanje `ollama.can_connect`: različica, nameščeni in naloženi modeli.

## Strežniki inference prek bralnika OpenMetrics

vLLM, LiteLLM, TGI in llama.cpp objavljajo svoje metrike v obliki Prometheus. Vgrajen profil določi vrata, ohranjene družine, njihova imena HYPHA in ohranjene nalepke:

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

Vsak cilj objavi preverjanje `openmetrics.can_connect` in nosi oznako `instance_name` (ime profila, razen če je nastavljen `name`). Delovanje bralnika (stopnje, histogrami, omejitev števila serij) je opisano v [konfiguraciji](/sl/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: tekoče in čakajoče zahteve.
- `vllm.kv_cache.usage`: zasedenost predpomnilnika KV kot ulomek (1 = poln).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: žetoni na sekundo; `vllm.preemptions`, `vllm.requests.success` (oznaka `finished_reason`).
- Zakasnitve v sekundah, z `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Ohranjene nalepke: `model_name`, `engine`, `finished_reason`. Imena iz starejših različic vLLM (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) se berejo pod istimi imeni HYPHA.

### LiteLLM

Metrike Prometheus so del odprtokodne izdaje LiteLLM. V njegovi konfiguraciji vklopite povratni klic:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Od različice 1.85 `/metrics` zahteva ključ: agentu ga posredujte prek `bearer_token_file` (datoteka, ki jo lahko bere samo agent) ali pa metrike strežite na ločenih vratih.

- `litellm.requests`, `litellm.requests.failed`: zahteve in napake prehoda na sekundo.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (sekunde) in `litellm.overhead.latency` (milisekunde), z njihovimi percentili.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (poraba, ki jo oceni LiteLLM, na sekundo).
- `litellm.deployment.state` (0 zdrava, 1 delni izpad, 2 izpad), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Ohranjene nalepke: zahtevani model, model, skupina modelov, ponudnik, koda odgovora, razred napake. Uporabnik, njegov e-poštni naslov, njegov naslov IP in zgoščena vrednost njegovega ključa se nikoli ne ohranijo.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: čakalna vrsta in trenutna serija.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (oznaka `err`).
- Trajanja v sekundah, s percentili: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

Profil sledi imenom iz dokumentacije TGI. Slika Docker posluša na vratih 80 znotraj vsebnika: nastavite `url` objavljenih vrat.

### llama.cpp

Zaženite `llama-server` z `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (zahteve, ki čakajo na prosto režo).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: žetoni na sekundo.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: povprečna prepustnost v žetonih na sekundo.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## Grafične kartice NVIDIA

### Prek nvidia-smi

Brez izvoznika agent bere `nvidia-smi` vsakih 30 sekund. Integracija je privzeto izklopljena:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metrika | Pomen |
|---|---|
| `gpu.count` | število GPU |
| `gpu.utilization`, `gpu.memory.utilization` | zasedenost GPU in krmilnika pomnilnika (%) |
| `gpu.memory.total`, `.used`, `.free` (bajti), `gpu.memory.usage` (%) | pomnilnik GPU |
| `gpu.temperature`, `gpu.memory.temperature` | temperature (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | moč |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | ure (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventilator (%), stanje zmogljivosti (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | napake ECC od nalaganja gonilnika |
| `gpu.throttle.thermal` | 1, kadar so ure znižane zaradi vročine |
| `gpu.processes`, `gpu.process.memory` | računski procesi in pomnilnik na program (`process_name`) |

Oznake: `gpu` (indeks), `gpu_uuid`, `gpu_name`. Preverjanji: `gpu.can_query` (nvidia-smi odgovarja, gonilnik je naložen in se ujema s svojo knjižnico) in `gpu.health` na GPU (kritično: nepopravljene napake ECC; opozorilo: toplotno upočasnjevanje).

Vrednosti, ki jih GPU ne zagotavlja (`[N/A]`, enoten pomnilnik računalnikov Grace in DGX Spark, brez ventilatorja), se ne pošiljajo. Polje, ki ga gonilnik ne pozna, se odstrani iz poizvedbe in branje se nadaljuje.

### Prek izvoznika DCGM

Z `dcgm-exporter` (Kubernetes, računske gruče) deklarirajte profil `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Metrike dobijo ista imena kot pri nvidia-smi, kadar je enota enaka (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` v bajtih od dcgm-exporter 4.9); druge ohranijo svoje ime: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, do 4.8), `gpu.utilization_ratio` (ulomek, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Oznake: `gpu`, `uuid`, `modelname` ter `pod`, `namespace`, `container` v Kubernetesu. Temperatura pomnilnika se ne ohrani: DCGM na GPU brez tipala poroča kontrolno vrednost.

Na posameznem računalniku izberite nvidia-smi ali DCGM, ne obeh.

## Predloge monitorjev

Družina **IA et GPU** (UI in GPU) kataloga: Ollama nedosegljiv ali počasen, strežnik inference nedosegljiv (po `instance_name`), čakalna vrsta inference vLLM ali TGI, čas do prvega žetona pri vLLM, predpomnilnik KV pri vLLM nasičen, zahteve, ki jih llama.cpp odlaga, razmestitev LiteLLM nedosegljiva, GPU pregret, GPU nasičen, pomnilnik GPU poln, GPU okvarjen, nvidia-smi ne uspe, napaka XID pri GPU.

## Že pripravljene nadzorne plošče

**Nadzorne plošče › Katalog**, družina **IA et GPU** (UI in GPU): grafične kartice NVIDIA, Ollama, vLLM, LiteLLM, Text Generation Inference in llama.cpp.
