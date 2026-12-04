---
id: ai-gpu
path: /ro/docs/ai-and-gpu/
title: "IA și GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp și GPU-uri NVIDIA"
nav: IA și GPU
section: Integrări
order: 29
updated: 2026-11-20
description: "Monitorizează servere de IA cu HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp și GPU-uri NVIDIA prin nvidia-smi sau exporterul DCGM."
lead: Cozi de inferență, latențe, tokeni, cache KV, modele încărcate și starea GPU-urilor, citite doar în citire de agent, care nu pornește niciodată o generare.
---
## Pe scurt

| Software | Colectare | Activare | Spațiu de nume |
|---|---|---|---|
| Ollama | API local (`/api/version`, `/api/tags`, `/api/ps`) | auto pe `127.0.0.1:11434` | `ollama.*` |
| vLLM | cititorul OpenMetrics, profilul `vllm` (portul 8000) | se declară | `vllm.*` |
| LiteLLM | cititorul OpenMetrics, profilul `litellm` (portul 4000) | se declară | `litellm.*` |
| Text Generation Inference | cititorul OpenMetrics, profilul `tgi` (portul 8080) | se declară | `tgi.*` |
| llama.cpp (`llama-server`) | cititorul OpenMetrics, profilul `llamacpp` (portul 8080) | se declară | `llamacpp.*` |
| GPU-uri NVIDIA | `nvidia-smi` | oprit implicit | `gpu.*` |
| GPU-uri NVIDIA (DCGM) | cititorul OpenMetrics, profilul `dcgm` (portul 9400) | se declară | `gpu.*` |

Niciuna dintre aceste integrări nu trimite o cerere de generare: agentul citește liste și metrici, nu încarcă niciodată un model și nu generează costuri.

## Ollama

O dată pe minut, agentul citește trei rute ale API-ului: versiunea, modelele instalate (durata acestei liste este timpul de răspuns) și modelele încărcate în memorie.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrică | Semnificație |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | modele instalate, spațiu total pe disc |
| `ollama.model.size` | dimensiunea fiecărui model (etichetele `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | modele încărcate și memoria folosită |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | pe model încărcat; sub 100 %, o parte din model rulează pe CPU |
| `ollama.model.loaded.expires_in` | secunde până la descărcare (absentă cu `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | contextul modelului încărcat |
| `ollama.response_time` | durata listei de modele, în secunde |

Verificarea `ollama.can_connect`: versiune, modele instalate și încărcate.

## Servere de inferență prin cititorul OpenMetrics

vLLM, LiteLLM, TGI și llama.cpp își publică metricile în format Prometheus. Un profil încorporat stabilește portul, familiile păstrate, numele lor în HYPHA și etichetele păstrate:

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

Fiecare țintă publică verificarea `openmetrics.can_connect` și poartă eticheta `instance_name` (numele profilului, cu excepția cazului în care `name` este setat). Modul de funcționare al cititorului (rate, histograme, plafon de serii) este descris în [configurare](/ro/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: solicitări în execuție și în așteptare.
- `vllm.kv_cache.usage`: utilizarea cache-ului KV, ca fracție (1 = plin).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokeni pe secundă; `vllm.preemptions`, `vllm.requests.success` (eticheta `finished_reason`).
- Latențe, în secunde, cu `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Etichete păstrate: `model_name`, `engine`, `finished_reason`. Numele din versiunile vLLM mai vechi (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) sunt citite sub aceleași nume HYPHA.

### LiteLLM

Metricile Prometheus fac parte din ediția open-source a LiteLLM. Activează callback-ul în configurația sa:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Începând cu versiunea 1.85, `/metrics` cere o cheie: dă-o agentului prin `bearer_token_file` (un fișier pe care îl poate citi doar agentul) sau servește metricile pe un port separat.

- `litellm.requests`, `litellm.requests.failed`: solicitările gateway-ului și eșecurile, pe secundă.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (secunde) și `litellm.overhead.latency` (milisecunde), cu percentilele lor.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (cheltuiala estimată de LiteLLM, pe secundă).
- `litellm.deployment.state` (0 sănătos, 1 întrerupere parțială, 2 întrerupere), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Etichete păstrate: modelul cerut, modelul, grupul de modele, furnizorul, codul de răspuns, clasa de eroare. Utilizatorul, adresa lui de e-mail, adresa IP și hash-ul cheii sale nu sunt păstrate niciodată.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: coada și lotul curent.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (eticheta `err`).
- Durate în secunde, cu percentile: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

Profilul urmează numele din documentația TGI. Imaginea Docker ascultă pe portul 80 în interiorul containerului: setează `url` pe portul publicat.

### llama.cpp

Pornește `llama-server` cu `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (solicitări care așteaptă un slot liber).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokeni pe secundă.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: debit mediu în tokeni pe secundă.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## GPU-uri NVIDIA

### Prin nvidia-smi

Fără exporter, agentul citește `nvidia-smi` la fiecare 30 de secunde. Integrarea este oprită implicit:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metrică | Semnificație |
|---|---|
| `gpu.count` | numărul de GPU-uri |
| `gpu.utilization`, `gpu.memory.utilization` | utilizarea GPU-ului și a controlerului de memorie (%) |
| `gpu.memory.total`, `.used`, `.free` (octeți), `gpu.memory.usage` (%) | memoria GPU |
| `gpu.temperature`, `gpu.memory.temperature` | temperaturi (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | consum electric |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | frecvențe (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventilator (%), stare de performanță (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | erori ECC de la încărcarea driverului |
| `gpu.throttle.thermal` | 1 când frecvențele sunt reduse din cauza căldurii |
| `gpu.processes`, `gpu.process.memory` | procese de calcul și memorie pe program (`process_name`) |

Etichete: `gpu` (index), `gpu_uuid`, `gpu_name`. Verificări: `gpu.can_query` (nvidia-smi răspunde, driverul este încărcat și corespunde bibliotecii sale) și `gpu.health` per GPU (critic: erori ECC necorectate; avertisment: reducere termică a frecvenței).

Valorile pe care GPU-ul nu le oferă (`[N/A]`, memoria unificată a mașinilor Grace și DGX Spark, lipsa ventilatorului) nu sunt trimise. Un câmp necunoscut driverului este scos din interogare, iar citirea reia.

### Prin exporterul DCGM

Cu `dcgm-exporter` (Kubernetes, clustere de calcul), declară profilul `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Metricile au aceleași nume ca cele din nvidia-smi când unitatea este aceeași (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` în octeți începând cu dcgm-exporter 4.9); celelalte își păstrează numele propriu: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, până la 4.8), `gpu.utilization_ratio` (fracție, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Etichete: `gpu`, `uuid`, `modelname`, iar pe Kubernetes `pod`, `namespace`, `container`. Temperatura memoriei nu este păstrată: DCGM raportează o valoare santinelă pe GPU-urile fără senzor.

Alege nvidia-smi sau DCGM pe o mașină dată, nu pe amândouă.

## Șabloane de monitor

Familia **IA et GPU** (IA și GPU) din catalog: Ollama inaccesibil sau lent, server de inferență inaccesibil (după `instance_name`), coadă de inferență vLLM sau TGI, timpul vLLM până la primul token, cache KV vLLM saturat, solicitări amânate de llama.cpp, deployment LiteLLM căzut, GPU prea fierbinte, GPU saturat, memorie GPU plină, GPU defect, nvidia-smi care eșuează, eroare GPU XID.

## Panouri de control gata făcute

**Panouri de control › Catalog**, familia **IA et GPU** (IA și GPU): GPU-uri NVIDIA, Ollama, vLLM, LiteLLM, Text Generation Inference și llama.cpp.
