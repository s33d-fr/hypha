---
id: ai-gpu
path: /pl/docs/ai-and-gpu/
title: "AI i GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp i GPU NVIDIA"
nav: AI i GPU
section: Integracje
order: 29
updated: 2026-11-20
description: "Monitoruj serwery AI z HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp oraz GPU NVIDIA przez nvidia-smi lub eksporter DCGM."
lead: Kolejki inferencji, opóźnienia, tokeny, cache KV, załadowane modele i kondycja GPU, odczytywane tylko do odczytu przez agenta, który nigdy nie uruchamia generacji.
---
## W skrócie

| Oprogramowanie | Zbieranie | Aktywacja | Przestrzeń nazw |
|---|---|---|---|
| Ollama | lokalne API (`/api/version`, `/api/tags`, `/api/ps`) | auto na `127.0.0.1:11434` | `ollama.*` |
| vLLM | czytnik OpenMetrics, profil `vllm` (port 8000) | zadeklaruj | `vllm.*` |
| LiteLLM | czytnik OpenMetrics, profil `litellm` (port 4000) | zadeklaruj | `litellm.*` |
| Text Generation Inference | czytnik OpenMetrics, profil `tgi` (port 8080) | zadeklaruj | `tgi.*` |
| llama.cpp (`llama-server`) | czytnik OpenMetrics, profil `llamacpp` (port 8080) | zadeklaruj | `llamacpp.*` |
| GPU NVIDIA | `nvidia-smi` | domyślnie wyłączone | `gpu.*` |
| GPU NVIDIA (DCGM) | czytnik OpenMetrics, profil `dcgm` (port 9400) | zadeklaruj | `gpu.*` |

Żadna z tych integracji nie wysyła żądania generacji: agent czyta listy i metryki, nigdy nie ładuje modelu ani nie generuje kosztów.

## Ollama

Raz na minutę agent czyta trzy trasy API: wersję, zainstalowane modele (czas trwania tej listy to czas odpowiedzi) i modele załadowane do pamięci.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metryka | Znaczenie |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | zainstalowane modele, łączne miejsce na dysku |
| `ollama.model.size` | rozmiar każdego modelu (tagi `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | modele załadowane i używana pamięć |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | dla każdego załadowanego modelu; poniżej 100 % część modelu działa na CPU |
| `ollama.model.loaded.expires_in` | sekundy do wyładowania (brak przy `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | kontekst załadowanego modelu |
| `ollama.response_time` | czas trwania listy modeli, w sekundach |

Kontrola `ollama.can_connect`: wersja, modele zainstalowane i załadowane.

## Serwery inferencji przez czytnik OpenMetrics

vLLM, LiteLLM, TGI i llama.cpp publikują swoje metryki w formacie Prometheus. Wbudowany profil ustala port, zachowywane rodziny metryk, ich nazwy w HYPHA i zachowywane etykiety:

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

Każdy cel publikuje kontrolę `openmetrics.can_connect` i niesie tag `instance_name` (nazwa profilu, chyba że ustawiono `name`). Działanie czytnika (tempa, histogramy, limit serii) opisano w [konfiguracji](/pl/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: żądania w toku i oczekujące.
- `vllm.kv_cache.usage`: zajętość cache KV, jako ułamek (1 = pełny).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokeny na sekundę; `vllm.preemptions`, `vllm.requests.success` (tag `finished_reason`).
- Opóźnienia, w sekundach, z `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Zachowywane etykiety: `model_name`, `engine`, `finished_reason`. Nazwy z wcześniejszych wersji vLLM (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) są czytane pod tymi samymi nazwami HYPHA.

### LiteLLM

Metryki Prometheus są częścią edycji open source LiteLLM. Włącz callback w jego konfiguracji:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Od wersji 1.85 `/metrics` wymaga klucza: przekaż go agentowi przez `bearer_token_file` (plik czytelny tylko dla agenta) albo serwuj metryki na osobnym porcie.

- `litellm.requests`, `litellm.requests.failed`: żądania bramy i błędy, na sekundę.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (sekundy) i `litellm.overhead.latency` (milisekundy), z ich percentylami.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (wydatek szacowany przez LiteLLM, na sekundę).
- `litellm.deployment.state` (0 zdrowe, 1 awaria częściowa, 2 awaria), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Zachowywane etykiety: żądany model, model, grupa modeli, dostawca, kod odpowiedzi, klasa błędu. Użytkownik, jego adres e-mail, jego adres IP i skrót jego klucza nigdy nie są zachowywane.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: kolejka i bieżąca partia.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (tag `err`).
- Czasy trwania w sekundach, z percentylami: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

Profil podąża za nazwami z dokumentacji TGI. Obraz Docker nasłuchuje na porcie 80 wewnątrz kontenera: ustaw `url` opublikowanego portu.

### llama.cpp

Uruchom `llama-server` z `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (żądania oczekujące na wolny slot).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokeny na sekundę.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: średnia przepustowość w tokenach na sekundę.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## GPU NVIDIA

### Przez nvidia-smi

Bez eksportera agent czyta `nvidia-smi` co 30 sekund. Integracja jest domyślnie wyłączona:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metryka | Znaczenie |
|---|---|
| `gpu.count` | liczba GPU |
| `gpu.utilization`, `gpu.memory.utilization` | obciążenie GPU i kontrolera pamięci (%) |
| `gpu.memory.total`, `.used`, `.free` (bajty), `gpu.memory.usage` (%) | pamięć GPU |
| `gpu.temperature`, `gpu.memory.temperature` | temperatury (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | moc |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | zegary (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | wentylator (%), stan wydajności (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | błędy ECC od załadowania sterownika |
| `gpu.throttle.thermal` | 1, gdy zegary są obniżone z powodu temperatury |
| `gpu.processes`, `gpu.process.memory` | procesy obliczeniowe i pamięć na program (`process_name`) |

Tagi: `gpu` (indeks), `gpu_uuid`, `gpu_name`. Kontrole: `gpu.can_query` (nvidia-smi odpowiada, sterownik załadowany i zgodny ze swoją biblioteką) oraz `gpu.health` dla każdego GPU (krytyczna: nieskorygowane błędy ECC; ostrzeżenie: spowolnienie termiczne).

Wartości, których GPU nie dostarcza (`[N/A]`, pamięć zunifikowana maszyn Grace i DGX Spark, brak wentylatora), nie są wysyłane. Pole nieznane sterownikowi jest usuwane z zapytania, a odczyt jest wznawiany.

### Przez eksporter DCGM

Przy `dcgm-exporter` (Kubernetes, klastry obliczeniowe) zadeklaruj profil `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Metryki mają te same nazwy co z nvidia-smi, gdy jednostka jest ta sama (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` w bajtach od dcgm-exporter 4.9); pozostałe zachowują własną nazwę: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, do 4.8), `gpu.utilization_ratio` (ułamek, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Tagi: `gpu`, `uuid`, `modelname` oraz `pod`, `namespace`, `container` w Kubernetes. Temperatura pamięci nie jest zachowywana: DCGM raportuje wartość wartownika na GPU bez czujnika.

Na danej maszynie wybierz nvidia-smi albo DCGM, nie oba naraz.

## Szablony monitorów

Rodzina **IA et GPU** (AI i GPU) katalogu: Ollama nieosiągalna lub wolna, serwer inferencji nieosiągalny (według `instance_name`), kolejka inferencji vLLM lub TGI, czas do pierwszego tokenu vLLM, nasycony cache KV vLLM, żądania odroczone przez llama.cpp, wdrożenie LiteLLM niedostępne, GPU zbyt gorące, GPU nasycone, pamięć GPU pełna, GPU uszkodzone, nvidia-smi w błędzie, błąd XID GPU.

## Gotowe pulpity

**Pulpity › Katalog**, rodzina **IA et GPU** (AI i GPU): GPU NVIDIA, Ollama, vLLM, LiteLLM, Text Generation Inference i llama.cpp.
