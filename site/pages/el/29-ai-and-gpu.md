---
id: ai-gpu
path: /el/docs/ai-and-gpu/
title: "Τεχνητή νοημοσύνη και GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp και GPU NVIDIA"
nav: Τεχνητή νοημοσύνη και GPU
section: Ενσωματώσεις
order: 29
updated: 2026-11-20
description: "Παρακολουθήστε διακομιστές τεχνητής νοημοσύνης με το HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp και GPU NVIDIA μέσω nvidia-smi ή του DCGM exporter."
lead: Ουρές εξαγωγής συμπερασμάτων, καθυστερήσεις, tokens, KV cache, φορτωμένα μοντέλα και υγεία των GPU, που διαβάζονται μόνο για ανάγνωση από τον agent, ο οποίος δεν ξεκινά ποτέ μια παραγωγή κειμένου.
---
## Με μια ματιά

| Λογισμικό | Συλλογή | Ενεργοποίηση | Namespace |
|---|---|---|---|
| Ollama | τοπικό API (`/api/version`, `/api/tags`, `/api/ps`) | auto στο `127.0.0.1:11434` | `ollama.*` |
| vLLM | αναγνώστης OpenMetrics, προφίλ `vllm` (θύρα 8000) | δηλώστε το | `vllm.*` |
| LiteLLM | αναγνώστης OpenMetrics, προφίλ `litellm` (θύρα 4000) | δηλώστε το | `litellm.*` |
| Text Generation Inference | αναγνώστης OpenMetrics, προφίλ `tgi` (θύρα 8080) | δηλώστε το | `tgi.*` |
| llama.cpp (`llama-server`) | αναγνώστης OpenMetrics, προφίλ `llamacpp` (θύρα 8080) | δηλώστε το | `llamacpp.*` |
| GPU NVIDIA | `nvidia-smi` | απενεργοποιημένο από προεπιλογή | `gpu.*` |
| GPU NVIDIA (DCGM) | αναγνώστης OpenMetrics, προφίλ `dcgm` (θύρα 9400) | δηλώστε το | `gpu.*` |

Καμία από αυτές τις ενσωματώσεις δεν στέλνει αίτημα παραγωγής κειμένου: ο agent διαβάζει λίστες και μετρήσεις, δεν φορτώνει ποτέ μοντέλο και δεν προκαλεί κόστος.

## Ollama

Μία φορά το λεπτό ο agent διαβάζει τρεις διαδρομές του API: την έκδοση, τα εγκατεστημένα μοντέλα (η διάρκεια αυτής της λίστας είναι ο χρόνος απόκρισης) και τα μοντέλα που είναι φορτωμένα στη μνήμη.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Μέτρηση | Σημασία |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | εγκατεστημένα μοντέλα, συνολικός χώρος δίσκου |
| `ollama.model.size` | μέγεθος κάθε μοντέλου (ετικέτες `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | φορτωμένα μοντέλα και μνήμη σε χρήση |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | ανά φορτωμένο μοντέλο· κάτω από 100 %, μέρος του μοντέλου εκτελείται στη CPU |
| `ollama.model.loaded.expires_in` | δευτερόλεπτα πριν από την εκφόρτωση (απόν με `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | περιβάλλον (context) του φορτωμένου μοντέλου |
| `ollama.response_time` | διάρκεια της λίστας μοντέλων, σε δευτερόλεπτα |

Έλεγχος `ollama.can_connect`: έκδοση, εγκατεστημένα και φορτωμένα μοντέλα.

## Διακομιστές εξαγωγής συμπερασμάτων μέσω του αναγνώστη OpenMetrics

Τα vLLM, LiteLLM, TGI και llama.cpp δημοσιεύουν τις μετρήσεις τους στη μορφή Prometheus. Ένα ενσωματωμένο προφίλ ορίζει τη θύρα, τις οικογένειες που διατηρούνται, τα ονόματά τους στο HYPHA και τις ετικέτες που διατηρούνται:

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

Κάθε στόχος δημοσιεύει τον έλεγχο `openmetrics.can_connect` και φέρει την ετικέτα `instance_name` (το όνομα του προφίλ, εκτός αν ορίζεται `name`). Ο τρόπος λειτουργίας του αναγνώστη (ρυθμοί, ιστογράμματα, όριο σειρών) περιγράφεται στις [ρυθμίσεις](/el/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: αιτήματα σε εκτέλεση και σε αναμονή.
- `vllm.kv_cache.usage`: χρήση του KV cache, ως κλάσμα (1 = γεμάτο).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokens ανά δευτερόλεπτο· `vllm.preemptions`, `vllm.requests.success` (ετικέτα `finished_reason`).
- Καθυστερήσεις, σε δευτερόλεπτα, με `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Ετικέτες που διατηρούνται: `model_name`, `engine`, `finished_reason`. Τα ονόματα από παλαιότερες εκδόσεις του vLLM (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) διαβάζονται με τα ίδια ονόματα HYPHA.

### LiteLLM

Οι μετρήσεις Prometheus ανήκουν στην ανοιχτή έκδοση του LiteLLM. Ενεργοποιήστε το callback στη ρύθμισή του:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Από την έκδοση 1.85, το `/metrics` απαιτεί κλειδί: δώστε το στον agent μέσω του `bearer_token_file` (ένα αρχείο που διαβάζει μόνο ο agent) ή εξυπηρετήστε τις μετρήσεις σε ξεχωριστή θύρα.

- `litellm.requests`, `litellm.requests.failed`: αιτήματα και αποτυχίες της πύλης, ανά δευτερόλεπτο.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (δευτερόλεπτα) και `litellm.overhead.latency` (χιλιοστά του δευτερολέπτου), με τα εκατοστημόριά τους.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (δαπάνη που εκτιμά το LiteLLM, ανά δευτερόλεπτο).
- `litellm.deployment.state` (0 υγιές, 1 μερική διακοπή, 2 διακοπή), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Ετικέτες που διατηρούνται: μοντέλο που ζητήθηκε, μοντέλο, ομάδα μοντέλων, πάροχος, κωδικός απόκρισης, κλάση σφάλματος. Ο χρήστης, η διεύθυνση email του, η διεύθυνση IP του και το hash του κλειδιού του δεν διατηρούνται ποτέ.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: ουρά και τρέχουσα δέσμη (batch).
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (ετικέτα `err`).
- Διάρκειες σε δευτερόλεπτα, με εκατοστημόρια: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`· `tgi.request.generated_tokens`, `tgi.request.input_length`.

Το προφίλ ακολουθεί τα ονόματα της τεκμηρίωσης του TGI. Η εικόνα Docker ακούει στη θύρα 80 μέσα στο container: ορίστε το `url` της δημοσιευμένης θύρας.

### llama.cpp

Ξεκινήστε το `llama-server` με `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (αιτήματα που περιμένουν ελεύθερο slot).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokens ανά δευτερόλεπτο.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: μέσος ρυθμός διέλευσης σε tokens ανά δευτερόλεπτο.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## GPU NVIDIA

### Μέσω nvidia-smi

Χωρίς exporter, ο agent διαβάζει το `nvidia-smi` κάθε 30 δευτερόλεπτα. Η ενσωμάτωση είναι απενεργοποιημένη από προεπιλογή:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Μέτρηση | Σημασία |
|---|---|
| `gpu.count` | αριθμός GPU |
| `gpu.utilization`, `gpu.memory.utilization` | χρήση του GPU και του ελεγκτή μνήμης (%) |
| `gpu.memory.total`, `.used`, `.free` (byte), `gpu.memory.usage` (%) | μνήμη GPU |
| `gpu.temperature`, `gpu.memory.temperature` | θερμοκρασίες (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | ισχύς |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | ρολόγια (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ανεμιστήρας (%), κατάσταση επιδόσεων (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | σφάλματα ECC από τη φόρτωση του οδηγού |
| `gpu.throttle.thermal` | 1 όταν τα ρολόγια μειώνονται λόγω θερμότητας |
| `gpu.processes`, `gpu.process.memory` | διεργασίες υπολογισμού και μνήμη ανά πρόγραμμα (`process_name`) |

Ετικέτες: `gpu` (δείκτης), `gpu_uuid`, `gpu_name`. Έλεγχοι: `gpu.can_query` (το nvidia-smi απαντά, ο οδηγός είναι φορτωμένος και ταιριάζει με τη βιβλιοθήκη του) και `gpu.health` ανά GPU (κρίσιμο: μη διορθωμένα σφάλματα ECC· προειδοποίηση: θερμική επιβράδυνση).

Οι τιμές που δεν παρέχει το GPU (`[N/A]`, ενιαία μνήμη των μηχανημάτων Grace και DGX Spark, χωρίς ανεμιστήρα) δεν αποστέλλονται. Ένα πεδίο άγνωστο στον οδηγό αφαιρείται από το ερώτημα και η ανάγνωση συνεχίζεται.

### Μέσω του DCGM exporter

Με το `dcgm-exporter` (Kubernetes, clusters υπολογισμού), δηλώστε το προφίλ `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

Οι μετρήσεις παίρνουν τα ίδια ονόματα με εκείνες του nvidia-smi όταν η μονάδα είναι η ίδια (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` σε byte από το dcgm-exporter 4.9)· οι υπόλοιπες κρατούν το δικό τους όνομα: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, έως 4.8), `gpu.utilization_ratio` (κλάσμα, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Ετικέτες: `gpu`, `uuid`, `modelname`, και `pod`, `namespace`, `container` στο Kubernetes. Η θερμοκρασία μνήμης δεν διατηρείται: το DCGM αναφέρει μια τιμή-φρουρό σε GPU χωρίς αισθητήρα.

Επιλέξτε nvidia-smi ή DCGM σε ένα συγκεκριμένο μηχάνημα, όχι και τα δύο.

## Πρότυπα monitors

Οικογένεια **IA et GPU** (Τεχνητή νοημοσύνη και GPU) του καταλόγου: Ollama μη προσβάσιμο ή αργό, διακομιστής εξαγωγής συμπερασμάτων μη προσβάσιμος (ανά `instance_name`), ουρά εξαγωγής συμπερασμάτων vLLM ή TGI, χρόνος μέχρι το πρώτο token του vLLM, κορεσμένο KV cache του vLLM, αιτήματα που αναβλήθηκαν από το llama.cpp, deployment LiteLLM εκτός λειτουργίας, GPU πολύ ζεστό, GPU κορεσμένο, μνήμη GPU γεμάτη, GPU με βλάβη, nvidia-smi που αποτυγχάνει, σφάλμα XID του GPU.

## Έτοιμοι πίνακες ελέγχου

**Πίνακες ελέγχου › Κατάλογος**, οικογένεια **IA et GPU** (Τεχνητή νοημοσύνη και GPU): GPU NVIDIA, Ollama, vLLM, LiteLLM, Text Generation Inference και llama.cpp.
