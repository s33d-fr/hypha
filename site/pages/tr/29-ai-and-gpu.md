---
id: ai-gpu
path: /tr/docs/ai-and-gpu/
title: "Yapay zekâ ve GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp ve NVIDIA GPU'lar"
nav: Yapay zekâ ve GPU
section: Entegrasyonlar
order: 29
updated: 2026-11-20
description: "Yapay zekâ sunucularını HYPHA ile izleyin: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp ve nvidia-smi veya DCGM exporter üzerinden NVIDIA GPU'lar."
lead: Çıkarım kuyrukları, gecikmeler, token'lar, KV önbelleği, yüklü modeller ve GPU sağlığı; ajan tarafından salt okunur okunur ve ajan hiçbir zaman bir üretim başlatmaz.
---
## Bir bakışta

| Yazılım | Toplama | Etkinleştirme | Ad alanı |
|---|---|---|---|
| Ollama | yerel API (`/api/version`, `/api/tags`, `/api/ps`) | `127.0.0.1:11434` adresinde auto | `ollama.*` |
| vLLM | OpenMetrics okuyucusu, `vllm` profili (8000 portu) | tanımlayın | `vllm.*` |
| LiteLLM | OpenMetrics okuyucusu, `litellm` profili (4000 portu) | tanımlayın | `litellm.*` |
| Text Generation Inference | OpenMetrics okuyucusu, `tgi` profili (8080 portu) | tanımlayın | `tgi.*` |
| llama.cpp (`llama-server`) | OpenMetrics okuyucusu, `llamacpp` profili (8080 portu) | tanımlayın | `llamacpp.*` |
| NVIDIA GPU'lar | `nvidia-smi` | varsayılan olarak kapalı | `gpu.*` |
| NVIDIA GPU'lar (DCGM) | OpenMetrics okuyucusu, `dcgm` profili (9400 portu) | tanımlayın | `gpu.*` |

Bu entegrasyonların hiçbiri üretim isteği göndermez: ajan listeleri ve metrikleri okur, hiçbir zaman bir model yüklemez ve maliyet doğurmaz.

## Ollama

Ajan dakikada bir üç API yolunu okur: sürümü, kurulu modelleri (bu listenin süresi yanıt süresidir) ve bellekte yüklü modelleri.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Metrik | Anlamı |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | kurulu modeller, toplam disk alanı |
| `ollama.model.size` | her modelin boyutu (`ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization` etiketleri) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | yüklü modeller ve kullanılan bellek |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | yüklü model başına; %100'ün altında modelin bir kısmı CPU üzerinde çalışır |
| `ollama.model.loaded.expires_in` | boşaltılmadan önceki saniye (`keep_alive: -1` ile yoktur) |
| `ollama.model.loaded.context_length` | yüklü modelin bağlamı |
| `ollama.response_time` | model listesinin süresi, saniye cinsinden |

`ollama.can_connect` kontrolü: sürüm, kurulu ve yüklü modeller.

## OpenMetrics okuyucusuyla çıkarım sunucuları

vLLM, LiteLLM, TGI ve llama.cpp metriklerini Prometheus biçiminde yayımlar. Yerleşik bir profil portu, tutulan aileleri, HYPHA adlarını ve tutulan etiketleri belirler:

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

Her hedef `openmetrics.can_connect` kontrolünü yayımlar ve `instance_name` etiketini taşır (`name` verilmedikçe profil adı). Okuyucunun nasıl çalıştığı (oranlar, histogramlar, seri sınırı) [yapılandırma](/tr/docs/configuration/) sayfasında anlatılır.

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: çalışan ve bekleyen istekler.
- `vllm.kv_cache.usage`: KV önbelleği kullanımı, kesir olarak (1 = dolu).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: saniye başına token; `vllm.preemptions`, `vllm.requests.success` (`finished_reason` etiketi).
- Saniye cinsinden gecikmeler, `.avg`, `.p50`, `.p95`, `.p99` ile: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Tutulan etiketler: `model_name`, `engine`, `finished_reason`. Önceki vLLM sürümlerinin adları (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) aynı HYPHA adları altında okunur.

### LiteLLM

Prometheus metrikleri LiteLLM'in açık kaynak sürümünün parçasıdır. Yapılandırmasında callback'i açın:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

1.85 sürümünden beri `/metrics` bir anahtar gerektirir: bunu ajana `bearer_token_file` ile verin (yalnızca ajanın okuyabildiği bir dosya) veya metrikleri ayrı bir portta sunun.

- `litellm.requests`, `litellm.requests.failed`: ağ geçidi istekleri ve hataları, saniye başına.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (saniye) ve `litellm.overhead.latency` (milisaniye), yüzdelik değerleriyle.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (LiteLLM'in tahmin ettiği harcama, saniye başına).
- `litellm.deployment.state` (0 sağlıklı, 1 kısmi kesinti, 2 kesinti), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Tutulan etiketler: istenen model, model, model grubu, sağlayıcı, yanıt kodu, hata sınıfı. Kullanıcı, e-posta adresi, IP adresi ve anahtarının özeti hiçbir zaman tutulmaz.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: kuyruk ve geçerli batch.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (`err` etiketi).
- Saniye cinsinden süreler, yüzdelik değerlerle: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

Profil, TGI belgelerindeki adları izler. Docker imajı kapsayıcının içinde 80 portunu dinler: `url` değerini yayımlanan porta göre ayarlayın.

### llama.cpp

`llama-server` programını `--metrics` ile başlatın.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (boş bir slot bekleyen istekler).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: saniye başına token.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: saniye başına token cinsinden ortalama verim.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## NVIDIA GPU'lar

### nvidia-smi ile

Exporter olmadan ajan `nvidia-smi` çıktısını her 30 saniyede bir okur. Entegrasyon varsayılan olarak kapalıdır:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Metrik | Anlamı |
|---|---|
| `gpu.count` | GPU sayısı |
| `gpu.utilization`, `gpu.memory.utilization` | GPU ve bellek denetleyicisi kullanımı (%) |
| `gpu.memory.total`, `.used`, `.free` (bayt), `gpu.memory.usage` (%) | GPU belleği |
| `gpu.temperature`, `gpu.memory.temperature` | sıcaklıklar (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | güç |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | saat hızları (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | fan (%), performans durumu (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | sürücü yüklendiğinden beri ECC hataları |
| `gpu.throttle.thermal` | ısı nedeniyle saat hızları düşürüldüğünde 1 |
| `gpu.processes`, `gpu.process.memory` | hesaplama süreçleri ve program başına bellek (`process_name`) |

Etiketler: `gpu` (dizin), `gpu_uuid`, `gpu_name`. Kontroller: `gpu.can_query` (nvidia-smi yanıt veriyor, sürücü yüklü ve kütüphanesiyle uyumlu) ve GPU başına `gpu.health` (kritik: düzeltilmemiş ECC hataları; uyarı: termal yavaşlama).

GPU'nun sağlamadığı değerler (`[N/A]`, Grace ve DGX Spark makinelerinin birleşik belleği, fan yok) gönderilmez. Sürücünün tanımadığı bir alan sorgudan çıkarılır ve okuma devam eder.

### DCGM exporter ile

`dcgm-exporter` ile (Kubernetes, hesaplama kümeleri) `dcgm` profilini tanımlayın:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Birim aynı olduğunda metrikler nvidia-smi metrikleriyle aynı adları alır (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, dcgm-exporter 4.9'dan beri bayt cinsinden `gpu.memory.used`); diğerleri kendi adını korur: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, 4.8'e kadar), `gpu.utilization_ratio` (kesir, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Etiketler: `gpu`, `uuid`, `modelname` ve Kubernetes'te `pod`, `namespace`, `container`. Bellek sıcaklığı tutulmaz: DCGM, sensörü olmayan GPU'larda bir nöbetçi değer bildirir.

Belirli bir makinede nvidia-smi veya DCGM'den birini seçin, ikisini birden değil.

## İzleyici şablonları

Kataloğun **IA et GPU** (yapay zekâ ve GPU) ailesi: Ollama'ya ulaşılamıyor veya yavaş, çıkarım sunucusuna ulaşılamıyor (`instance_name` başına), vLLM veya TGI çıkarım kuyruğu, vLLM ilk token süresi, vLLM KV önbelleği doygun, llama.cpp tarafından ertelenen istekler, LiteLLM dağıtımı kapalı, GPU çok sıcak, GPU doygun, GPU belleği dolu, arızalı GPU, nvidia-smi başarısız, GPU XID hatası.

## Hazır panolar

**Panolar › Katalog**, **IA et GPU** (yapay zekâ ve GPU) ailesi: NVIDIA GPU'lar, Ollama, vLLM, LiteLLM, Text Generation Inference ve llama.cpp.
