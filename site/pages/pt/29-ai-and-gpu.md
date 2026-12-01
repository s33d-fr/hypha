---
id: ai-gpu
path: /pt/docs/ai-and-gpu/
title: "IA e GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp e GPU NVIDIA"
nav: IA e GPU
section: Integrações
order: 29
updated: 2026-11-20
description: "Monitorizar servidores de IA com o HYPHA: Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp, e GPU NVIDIA através do nvidia-smi ou do exportador DCGM."
lead: Filas de inferência, latências, tokens, cache KV, modelos carregados e saúde das GPU, lidos só de leitura pelo agente, que nunca inicia uma geração.
---
## Em resumo

| Software | Recolha | Ativação | Espaço de nomes |
|---|---|---|---|
| Ollama | API local (`/api/version`, `/api/tags`, `/api/ps`) | auto em `127.0.0.1:11434` | `ollama.*` |
| vLLM | leitor OpenMetrics, perfil `vllm` (porta 8000) | declarar | `vllm.*` |
| LiteLLM | leitor OpenMetrics, perfil `litellm` (porta 4000) | declarar | `litellm.*` |
| Text Generation Inference | leitor OpenMetrics, perfil `tgi` (porta 8080) | declarar | `tgi.*` |
| llama.cpp (`llama-server`) | leitor OpenMetrics, perfil `llamacpp` (porta 8080) | declarar | `llamacpp.*` |
| GPU NVIDIA | `nvidia-smi` | desativada por omissão | `gpu.*` |
| GPU NVIDIA (DCGM) | leitor OpenMetrics, perfil `dcgm` (porta 9400) | declarar | `gpu.*` |

Nenhuma destas integrações envia um pedido de geração: o agente lê listas e métricas, nunca carrega um modelo nem gera custos.

## Ollama

Uma vez por minuto, o agente lê três rotas da API: a versão, os modelos instalados (a duração desta lista é o tempo de resposta) e os modelos carregados em memória.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| Métrica | Significado |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | modelos instalados, espaço total em disco |
| `ollama.model.size` | tamanho de cada modelo (etiquetas `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | modelos carregados e memória em uso |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | por modelo carregado; abaixo de 100 %, parte do modelo corre no CPU |
| `ollama.model.loaded.expires_in` | segundos antes da descarga (ausente com `keep_alive: -1`) |
| `ollama.model.loaded.context_length` | contexto do modelo carregado |
| `ollama.response_time` | duração da lista de modelos, em segundos |

Verificação `ollama.can_connect`: versão, modelos instalados e carregados.

## Servidores de inferência através do leitor OpenMetrics

O vLLM, o LiteLLM, o TGI e o llama.cpp publicam as suas métricas no formato Prometheus. Um perfil integrado define a porta, as famílias mantidas, os seus nomes HYPHA e as etiquetas mantidas:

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

Cada alvo publica a verificação `openmetrics.can_connect` e leva a etiqueta `instance_name` (o nome do perfil, a menos que `name` esteja definido). O funcionamento do leitor (taxas, histogramas, limite de séries) é descrito na [configuração](/pt/docs/configuration/).

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: pedidos em execução e em espera.
- `vllm.kv_cache.usage`: utilização da cache KV, como fração (1 = cheia).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: tokens por segundo; `vllm.preemptions`, `vllm.requests.success` (etiqueta `finished_reason`).
- Latências, em segundos, com `.avg`, `.p50`, `.p95`, `.p99`: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

Etiquetas mantidas: `model_name`, `engine`, `finished_reason`. Os nomes de versões anteriores do vLLM (`gpu_cache_usage_perc`, `time_per_output_token_seconds`) são lidos sob os mesmos nomes HYPHA.

### LiteLLM

As métricas Prometheus fazem parte da edição de código aberto do LiteLLM. Ative o callback na sua configuração:

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

Desde a versão 1.85, `/metrics` exige uma chave: entregue-a ao agente através de `bearer_token_file` (um ficheiro que só o agente possa ler), ou sirva as métricas numa porta separada.

- `litellm.requests`, `litellm.requests.failed`: pedidos e falhas da gateway, por segundo.
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token` (segundos) e `litellm.overhead.latency` (milissegundos), com os seus percentis.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend` (despesa estimada pelo LiteLLM, por segundo).
- `litellm.deployment.state` (0 saudável, 1 falha parcial, 2 falha), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

Etiquetas mantidas: modelo pedido, modelo, grupo de modelos, fornecedor, código de resposta, classe de erro. O utilizador, o seu endereço de correio eletrónico, o seu endereço IP e o hash da sua chave nunca são conservados.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: fila e lote atual.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure` (etiqueta `err`).
- Durações em segundos, com percentis: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`; `tgi.request.generated_tokens`, `tgi.request.input_length`.

O perfil segue os nomes da documentação do TGI. A imagem Docker escuta na porta 80 dentro do contentor: defina o `url` da porta publicada.

### llama.cpp

Arranque o `llama-server` com `--metrics`.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred` (pedidos à espera de um slot livre).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: tokens por segundo.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: débito médio em tokens por segundo.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## GPU NVIDIA

### Através do nvidia-smi

Sem exportador, o agente lê o `nvidia-smi` de 30 em 30 segundos. A integração está desativada por omissão:

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| Métrica | Significado |
|---|---|
| `gpu.count` | número de GPU |
| `gpu.utilization`, `gpu.memory.utilization` | utilização da GPU e do controlador de memória (%) |
| `gpu.memory.total`, `.used`, `.free` (bytes), `gpu.memory.usage` (%) | memória da GPU |
| `gpu.temperature`, `gpu.memory.temperature` | temperaturas (°C) |
| `gpu.power.draw`, `gpu.power.limit` (W), `gpu.power.usage` (%) | potência |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | frequências (MHz) |
| `gpu.fan.speed`, `gpu.pstate` | ventoinha (%), estado de desempenho (0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | erros ECC desde o carregamento do controlador |
| `gpu.throttle.thermal` | 1 quando as frequências são reduzidas por causa do calor |
| `gpu.processes`, `gpu.process.memory` | processos de cálculo e memória por programa (`process_name`) |

Etiquetas: `gpu` (índice), `gpu_uuid`, `gpu_name`. Verificações: `gpu.can_query` (o nvidia-smi responde, controlador carregado e compatível com a sua biblioteca) e `gpu.health` por GPU (crítica: erros ECC não corrigidos; aviso: abrandamento térmico).

Os valores que a GPU não fornece (`[N/A]`, memória unificada das máquinas Grace e DGX Spark, sem ventoinha) não são enviados. Um campo desconhecido do controlador é retirado da consulta e a leitura prossegue.

### Através do exportador DCGM

Com o `dcgm-exporter` (Kubernetes, clusters de cálculo), declare o perfil `dcgm`:

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

As métricas têm os mesmos nomes que as do nvidia-smi quando a unidade é a mesma (`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, `gpu.memory.used` em bytes desde o dcgm-exporter 4.9); as outras conservam o seu próprio nome: `gpu.fb.used_mib`, `gpu.fb.free_mib` (MiB, até à 4.8), `gpu.utilization_ratio` (fração, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. Etiquetas: `gpu`, `uuid`, `modelname`, e `pod`, `namespace`, `container` no Kubernetes. A temperatura da memória não é conservada: o DCGM comunica um valor sentinela nas GPU sem sensor.

Escolha o nvidia-smi ou o DCGM numa mesma máquina, não ambos.

## Modelos de monitores

Família **IA et GPU** (IA e GPU) do catálogo: Ollama inacessível ou lento, servidor de inferência inacessível (por `instance_name`), fila de inferência vLLM ou TGI, tempo até ao primeiro token do vLLM, cache KV do vLLM saturada, pedidos diferidos pelo llama.cpp, deployment LiteLLM em baixo, GPU demasiado quente, GPU saturada, memória da GPU cheia, GPU com defeito, nvidia-smi em falha, erro XID da GPU.

## Painéis prontos a usar

**Painéis › Catálogo**, família **IA et GPU** (IA e GPU): GPU NVIDIA, Ollama, vLLM, LiteLLM, Text Generation Inference e llama.cpp.
