---
id: ai-gpu
path: /ar/docs/ai-and-gpu/
title: "الذكاء الاصطناعي وGPU: Ollama وvLLM وLiteLLM وTGI وllama.cpp ووحدات NVIDIA GPU"
nav: الذكاء الاصطناعي وGPU
section: التكاملات
order: 29
updated: 2026-11-20
description: راقب خوادم الذكاء الاصطناعي بواسطة HYPHA: Ollama وvLLM وLiteLLM وText Generation Inference وllama.cpp، ووحدات NVIDIA GPU عبر nvidia-smi أو مُصدِّر DCGM.
lead: طوابير الاستدلال، وأزمنة الاستجابة، والرموز (tokens)، وذاكرة KV المؤقتة، والنماذج المحمَّلة، وسلامة GPU، يقرؤها الوكيل للقراءة فقط، ولا يبدأ أبدًا أي توليد.
---
## في لمحة

| البرنامج | الجمع | التفعيل | فضاء الأسماء |
|---|---|---|---|
| Ollama | واجهة API محلية (`/api/version` و`/api/tags` و`/api/ps`) | تلقائي على `127.0.0.1:11434` | `ollama.*` |
| vLLM | قارئ OpenMetrics، ملف `vllm` التعريفي (المنفذ 8000) | صرّح به | `vllm.*` |
| LiteLLM | قارئ OpenMetrics، ملف `litellm` التعريفي (المنفذ 4000) | صرّح به | `litellm.*` |
| Text Generation Inference | قارئ OpenMetrics، ملف `tgi` التعريفي (المنفذ 8080) | صرّح به | `tgi.*` |
| llama.cpp (`llama-server`) | قارئ OpenMetrics، ملف `llamacpp` التعريفي (المنفذ 8080) | صرّح به | `llamacpp.*` |
| وحدات NVIDIA GPU | `nvidia-smi` | معطل افتراضيًا | `gpu.*` |
| وحدات NVIDIA GPU (DCGM) | قارئ OpenMetrics، ملف `dcgm` التعريفي (المنفذ 9400) | صرّح به | `gpu.*` |

لا يرسل أي من هذه التكاملات طلب توليد: يقرأ الوكيل قوائم ومقاييس، ولا يحمّل نموذجًا أبدًا ولا يتسبب في أي كلفة.

## Ollama

مرة كل دقيقة يقرأ الوكيل ثلاثة مسارات API: الإصدار، والنماذج المثبتة (مدة هذه القائمة هي زمن الاستجابة)، والنماذج المحمَّلة في الذاكرة.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| المقياس | المعنى |
|---|---|
| `ollama.models.installed` و`ollama.models.size` | النماذج المثبتة، والمساحة الإجمالية على القرص |
| `ollama.model.size` | حجم كل نموذج (الوسوم `ollama_model` و`ollama_family` و`ollama_parameters` و`ollama_quantization`) |
| `ollama.models.loaded` و`ollama.loaded.size` و`ollama.loaded.vram` | النماذج المحمَّلة والذاكرة المستخدمة |
| `ollama.model.loaded.size` و`.vram` و`.vram_pct` | لكل نموذج محمَّل؛ وأقل من 100 %، يعمل جزء من النموذج على المعالج |
| `ollama.model.loaded.expires_in` | الثواني قبل التفريغ (غائب مع `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | سياق النموذج المحمَّل |
| `ollama.response_time` | مدة قائمة النماذج، بالثواني |

الفحص `ollama.can_connect`: الإصدار، والنماذج المثبتة والمحمَّلة.

## خوادم الاستدلال عبر قارئ OpenMetrics

تنشر vLLM وLiteLLM وTGI وllama.cpp مقاييسها بتنسيق Prometheus. ويضبط ملف تعريفي مدمج المنفذ والعائلات المحتفَظ بها وأسماءها في HYPHA والتسميات المحتفَظ بها:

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

ينشر كل هدف الفحص `openmetrics.can_connect` ويحمل الوسم `instance_name` (اسم الملف التعريفي، ما لم يُضبط `name`). وتوصف آلية عمل القارئ (المعدلات، والمخططات التكرارية، وحد السلاسل) في [الإعدادات](/ar/docs/configuration/).

### vLLM

- `vllm.requests.running` و`vllm.requests.waiting`: الطلبات الجارية والمنتظرة.
- `vllm.kv_cache.usage`: استخدام ذاكرة KV المؤقتة، ككسر (1 = ممتلئة).
- `vllm.tokens.prompt` و`vllm.tokens.generation`: الرموز في الثانية؛ و`vllm.preemptions` و`vllm.requests.success` (الوسم `finished_reason`).
- أزمنة الاستجابة، بالثواني، مع `.avg` و`.p50` و`.p95` و`.p99`: `vllm.time_to_first_token` و`vllm.inter_token_latency` و`vllm.request.latency` و`vllm.request.queue_time` و`vllm.request.prefill_time` و`vllm.request.decode_time`.

التسميات المحتفَظ بها: `model_name` و`engine` و`finished_reason`. وتُقرأ أسماء الإصدارات الأقدم من vLLM (`gpu_cache_usage_perc` و`time_per_output_token_seconds`) بأسماء HYPHA نفسها.

### LiteLLM

مقاييس Prometheus جزء من إصدار LiteLLM مفتوح المصدر. فعّل الاستدعاء المرتد (callback) في إعداداته:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

منذ الإصدار 1.85، يتطلب `/metrics` مفتاحًا: أعطه للوكيل عبر `bearer_token_file` (ملف لا يقرؤه إلا الوكيل)، أو قدّم المقاييس على منفذ منفصل.

- `litellm.requests` و`litellm.requests.failed`: طلبات البوابة وإخفاقاتها، في الثانية.
- `litellm.request.latency` و`litellm.llm_api.latency` و`litellm.time_to_first_token` (بالثواني) و`litellm.overhead.latency` (بالميلي ثانية)، مع مئيناتها.
- `litellm.tokens.input` و`.output` و`.total` و`litellm.spend` (الإنفاق المقدَّر من LiteLLM، في الثانية).
- `litellm.deployment.state` (0 سليم، 1 انقطاع جزئي، 2 انقطاع)، و`litellm.deployment.requests` و`.success` و`.failures` و`.cooled_down`.
- `litellm.requests.in_flight` و`litellm.remaining.requests` و`litellm.remaining.tokens` و`litellm.cache.hits` و`.misses`.

التسميات المحتفَظ بها: النموذج المطلوب، والنموذج، ومجموعة النماذج، والمزوّد، ورمز الاستجابة، وفئة الخطأ. أما المستخدم وبريده الإلكتروني وعنوان IP الخاص به وتجزئة مفتاحه فلا يُحتفَظ بها أبدًا.

### Text Generation Inference

- `tgi.queue.size` و`tgi.batch.size` و`tgi.batch.max_tokens`: الطابور والدفعة الحالية.
- `tgi.requests` و`tgi.requests.success` و`tgi.requests.failure` (الوسم `err`).
- المدد بالثواني، مع المئينات: `tgi.request.duration` و`.queue_duration` و`.inference_duration` و`.time_per_token`؛ و`tgi.request.generated_tokens` و`tgi.request.input_length`.

يتبع الملف التعريفي أسماء توثيق TGI. وتستمع صورة Docker على المنفذ 80 داخل الحاوية: اضبط `url` للمنفذ المنشور.

### llama.cpp

شغّل `llama-server` مع `--metrics`.

- `llamacpp.requests.processing` و`llamacpp.requests.deferred` (الطلبات المنتظرة لفتحة حرة).
- `llamacpp.tokens.prompt` و`.prompt_cached` و`.predicted`: الرموز في الثانية.
- `llamacpp.prompt.throughput` و`llamacpp.predicted.throughput`: متوسط الإنتاجية بالرموز في الثانية.
- `llamacpp.decode.calls` و`llamacpp.decode.busy_slots`.

## وحدات NVIDIA GPU

### عبر nvidia-smi

دون مُصدِّر، يقرأ الوكيل `nvidia-smi` كل 30 ثانية. والتكامل معطل افتراضيًا:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| المقياس | المعنى |
|---|---|
| `gpu.count` | عدد وحدات GPU |
| `gpu.utilization` و`gpu.memory.utilization` | استخدام GPU ووحدة التحكم في الذاكرة (%) |
| `gpu.memory.total` و`.used` و`.free` (بايت)، و`gpu.memory.usage` (%) | ذاكرة GPU |
| `gpu.temperature` و`gpu.memory.temperature` | درجات الحرارة (°C) |
| `gpu.power.draw` و`gpu.power.limit` (واط)، و`gpu.power.usage` (%) | الطاقة |
| `gpu.clock.sm` و`gpu.clock.mem` و`gpu.clock.sm.max` | الترددات (MHz) |
| `gpu.fan.speed` و`gpu.pstate` | المروحة (%)، وحالة الأداء (0 = P0) |
| `gpu.ecc.corrected` و`gpu.ecc.uncorrected` | أخطاء ECC منذ تحميل برنامج التشغيل |
| `gpu.throttle.thermal` | 1 عندما تُخفَّض الترددات بسبب الحرارة |
| `gpu.processes` و`gpu.process.memory` | عمليات الحوسبة والذاكرة لكل برنامج (`process_name`) |

الوسوم: `gpu` (الفهرس) و`gpu_uuid` و`gpu_name`. الفحوص: `gpu.can_query` (يستجيب nvidia-smi، وبرنامج التشغيل محمَّل ومطابق لمكتبته) و`gpu.health` لكل GPU (حرج: أخطاء ECC غير مصحَّحة؛ تحذير: إبطاء حراري).

لا تُرسل القيم التي لا يوفرها GPU (`[N/A]`، والذاكرة الموحدة في أجهزة Grace وDGX Spark، وغياب المروحة). ويُزال الحقل المجهول لبرنامج التشغيل من الاستعلام وتُستأنف القراءة.

### عبر مُصدِّر DCGM

مع `dcgm-exporter` (Kubernetes، وعناقيد الحوسبة)، صرّح بالملف التعريفي `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

تأخذ المقاييس الأسماء نفسها كمقاييس nvidia-smi عندما تكون الوحدة نفسها (`gpu.utilization` و`gpu.temperature` و`gpu.power.draw` و`gpu.clock.sm` و`gpu.memory.used` بالبايت منذ dcgm-exporter 4.9)؛ وتحتفظ الأخرى باسمها الخاص: `gpu.fb.used_mib` و`gpu.fb.free_mib` (MiB، حتى 4.8) و`gpu.utilization_ratio` (كسر، 4.9) و`gpu.xid_error` و`gpu.pcie.replays` و`gpu.remapped_rows.*` و`gpu.engine.active` و`gpu.tensor.active` و`gpu.dram.active`. الوسوم: `gpu` و`uuid` و`modelname`، و`pod` و`namespace` و`container` على Kubernetes. ولا تُحفظ درجة حرارة الذاكرة: فتعيد DCGM قيمة حارسة على وحدات GPU التي لا تملك حساسًا.

اختر nvidia-smi أو DCGM على جهاز معين، لا كليهما.

## قوالب المراقبين

عائلة **IA et GPU** (الذكاء الاصطناعي وGPU) في الفهرس: Ollama لا يمكن الوصول إليه أو بطيء، وخادم استدلال لا يمكن الوصول إليه (حسب `instance_name`)، وطابور استدلال vLLM أو TGI، وزمن vLLM حتى أول رمز، وذاكرة KV المؤقتة في vLLM مشبعة، وطلبات أجّلتها llama.cpp، ونشر LiteLLM متوقف، وGPU شديد الحرارة، وGPU مشبع، وذاكرة GPU ممتلئة، وGPU معطوب، وفشل nvidia-smi، وخطأ XID في GPU.

## لوحات المعلومات الجاهزة

**لوحات المعلومات › الفهرس**، عائلة **IA et GPU** (الذكاء الاصطناعي وGPU): وحدات NVIDIA GPU، وOllama، وvLLM، وLiteLLM، وText Generation Inference، وllama.cpp.
