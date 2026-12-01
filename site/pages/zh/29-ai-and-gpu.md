---
id: ai-gpu
path: /zh/docs/ai-and-gpu/
title: "AI 与 GPU：Ollama、vLLM、LiteLLM、TGI、llama.cpp 和 NVIDIA GPU"
nav: AI 与 GPU
section: 集成
order: 29
updated: 2026-11-20
description: "用 HYPHA 监控 AI 服务器：Ollama、vLLM、LiteLLM、Text Generation Inference、llama.cpp，以及通过 nvidia-smi 或 DCGM exporter 监控 NVIDIA GPU。"
lead: 推理队列、延迟、token、KV 缓存、已加载的模型和 GPU 健康状况，由 Agent 以只读方式读取，它绝不会发起任何生成请求。
---
## 概览

| 软件 | 采集方式 | 启用方式 | 命名空间 |
|---|---|---|---|
| Ollama | 本地 API（`/api/version`、`/api/tags`、`/api/ps`） | 在 `127.0.0.1:11434` 上自动启用 | `ollama.*` |
| vLLM | OpenMetrics 读取器，`vllm` 配置文件（端口 8000） | 需声明 | `vllm.*` |
| LiteLLM | OpenMetrics 读取器，`litellm` 配置文件（端口 4000） | 需声明 | `litellm.*` |
| Text Generation Inference | OpenMetrics 读取器，`tgi` 配置文件（端口 8080） | 需声明 | `tgi.*` |
| llama.cpp（`llama-server`） | OpenMetrics 读取器，`llamacpp` 配置文件（端口 8080） | 需声明 | `llamacpp.*` |
| NVIDIA GPU | `nvidia-smi` | 默认关闭 | `gpu.*` |
| NVIDIA GPU（DCGM） | OpenMetrics 读取器，`dcgm` 配置文件（端口 9400） | 需声明 | `gpu.*` |

这些集成都不会发送生成请求：Agent 只读取列表和指标，绝不会加载模型，也不会产生费用。

## Ollama

Agent 每分钟读取三个 API 路由：版本、已安装的模型（该列表的耗时即为响应时间）以及已加载到内存中的模型。

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| 指标 | 含义 |
|---|---|
| `ollama.models.installed`、`ollama.models.size` | 已安装的模型、占用的磁盘总空间 |
| `ollama.model.size` | 每个模型的大小（标签 `ollama_model`、`ollama_family`、`ollama_parameters`、`ollama_quantization`） |
| `ollama.models.loaded`、`ollama.loaded.size`、`ollama.loaded.vram` | 已加载的模型和使用中的内存 |
| `ollama.model.loaded.size`、`.vram`、`.vram_pct` | 每个已加载的模型；低于 100 % 时，模型的一部分在 CPU 上运行 |
| `ollama.model.loaded.expires_in` | 卸载前的秒数（使用 `keep_alive: -1` 时没有） |
| `ollama.model.loaded.context_length` | 已加载模型的上下文长度 |
| `ollama.response_time` | 模型列表的耗时，单位为秒 |

检查 `ollama.can_connect`：版本、已安装和已加载的模型。

## 通过 OpenMetrics 读取器监控推理服务器

vLLM、LiteLLM、TGI 和 llama.cpp 以 Prometheus 格式发布其指标。内置配置文件会设定端口、保留的指标族、它们的 HYPHA 名称以及保留的标签：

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

每个目标都发布 `openmetrics.can_connect` 检查，并带有 `instance_name` 标签（配置文件名称，除非设置了 `name`）。读取器的工作方式（速率、直方图、序列数上限）见[配置](/zh/docs/configuration/)。

### vLLM

- `vllm.requests.running`、`vllm.requests.waiting`：运行中和等待中的请求。
- `vllm.kv_cache.usage`：KV 缓存使用率，以小数表示（1 = 已满）。
- `vllm.tokens.prompt`、`vllm.tokens.generation`：每秒 token 数；`vllm.preemptions`、`vllm.requests.success`（标签 `finished_reason`）。
- 延迟，单位为秒，带有 `.avg`、`.p50`、`.p95`、`.p99`：`vllm.time_to_first_token`、`vllm.inter_token_latency`、`vllm.request.latency`、`vllm.request.queue_time`、`vllm.request.prefill_time`、`vllm.request.decode_time`。

保留的标签：`model_name`、`engine`、`finished_reason`。早期 vLLM 版本的名称（`gpu_cache_usage_perc`、`time_per_output_token_seconds`）会以相同的 HYPHA 名称读取。

### LiteLLM

Prometheus 指标是 LiteLLM 开源版的一部分。请在其配置中启用该回调：

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

自 1.85 版起，`/metrics` 需要密钥：请通过 `bearer_token_file`（仅 Agent 可读的文件）把它交给 Agent，或在单独的端口上提供指标。

- `litellm.requests`、`litellm.requests.failed`：网关的请求和失败，每秒。
- `litellm.request.latency`、`litellm.llm_api.latency`、`litellm.time_to_first_token`（秒）和 `litellm.overhead.latency`（毫秒），及其百分位数。
- `litellm.tokens.input`、`.output`、`.total`、`litellm.spend`（LiteLLM 估算的花费，每秒）。
- `litellm.deployment.state`（0 健康，1 部分中断，2 中断）、`litellm.deployment.requests`、`.success`、`.failures`、`.cooled_down`。
- `litellm.requests.in_flight`、`litellm.remaining.requests`、`litellm.remaining.tokens`、`litellm.cache.hits`、`.misses`。

保留的标签：请求的模型、模型、模型组、提供商、响应码、错误类别。用户、其电子邮件地址、其 IP 地址和其密钥的哈希值绝不会被保留。

### Text Generation Inference

- `tgi.queue.size`、`tgi.batch.size`、`tgi.batch.max_tokens`：队列和当前批次。
- `tgi.requests`、`tgi.requests.success`、`tgi.requests.failure`（标签 `err`）。
- 以秒为单位的耗时，带百分位数：`tgi.request.duration`、`.queue_duration`、`.inference_duration`、`.time_per_token`；`tgi.request.generated_tokens`、`tgi.request.input_length`。

该配置文件遵循 TGI 文档中的名称。Docker 镜像在容器内监听 80 端口：请设置已发布端口的 `url`。

### llama.cpp

使用 `--metrics` 启动 `llama-server`。

- `llamacpp.requests.processing`、`llamacpp.requests.deferred`（等待空闲槽位的请求）。
- `llamacpp.tokens.prompt`、`.prompt_cached`、`.predicted`：每秒 token 数。
- `llamacpp.prompt.throughput`、`llamacpp.predicted.throughput`：平均吞吐量，单位为 token 每秒。
- `llamacpp.decode.calls`、`llamacpp.decode.busy_slots`。

## NVIDIA GPU

### 通过 nvidia-smi

在没有 exporter 的情况下，Agent 每 30 秒读取一次 `nvidia-smi`。该集成默认关闭：

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| 指标 | 含义 |
|---|---|
| `gpu.count` | GPU 数量 |
| `gpu.utilization`、`gpu.memory.utilization` | GPU 和显存控制器使用率（%） |
| `gpu.memory.total`、`.used`、`.free`（字节）、`gpu.memory.usage`（%） | GPU 显存 |
| `gpu.temperature`、`gpu.memory.temperature` | 温度（°C） |
| `gpu.power.draw`、`gpu.power.limit`（W）、`gpu.power.usage`（%） | 功耗 |
| `gpu.clock.sm`、`gpu.clock.mem`、`gpu.clock.sm.max` | 时钟频率（MHz） |
| `gpu.fan.speed`、`gpu.pstate` | 风扇（%）、性能状态（0 = P0） |
| `gpu.ecc.corrected`、`gpu.ecc.uncorrected` | 自驱动加载以来的 ECC 错误 |
| `gpu.throttle.thermal` | 因过热而降频时为 1 |
| `gpu.processes`、`gpu.process.memory` | 计算进程以及每个程序（`process_name`）的显存 |

标签：`gpu`（索引）、`gpu_uuid`、`gpu_name`。检查：`gpu.can_query`（nvidia-smi 有响应，驱动已加载且与其库匹配）以及每个 GPU 的 `gpu.health`（严重：存在不可纠正的 ECC 错误；警告：热降频）。

GPU 未提供的值（`[N/A]`、Grace 和 DGX Spark 机器的统一内存、没有风扇）不会发送。驱动不认识的字段会从查询中移除，然后恢复读取。

### 通过 DCGM exporter

使用 `dcgm-exporter`（Kubernetes、计算集群）时，请声明 `dcgm` 配置文件：

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

当单位相同时，指标与 nvidia-smi 的指标同名（`gpu.utilization`、`gpu.temperature`、`gpu.power.draw`、`gpu.clock.sm`，自 dcgm-exporter 4.9 起 `gpu.memory.used` 以字节为单位）；其余的保留各自的名称：`gpu.fb.used_mib`、`gpu.fb.free_mib`（MiB，至 4.8 版）、`gpu.utilization_ratio`（小数，4.9 版）、`gpu.xid_error`、`gpu.pcie.replays`、`gpu.remapped_rows.*`、`gpu.engine.active`、`gpu.tensor.active`、`gpu.dram.active`。标签：`gpu`、`uuid`、`modelname`，在 Kubernetes 上还有 `pod`、`namespace`、`container`。显存温度不会保留：在没有传感器的 GPU 上，DCGM 会报告一个哨兵值。

在同一台机器上，请在 nvidia-smi 和 DCGM 中二选一，不要同时使用。

## 监控器模板

目录中的 **IA et GPU**（AI 与 GPU）系列：Ollama 不可达或缓慢、推理服务器不可达（按 `instance_name`）、vLLM 或 TGI 推理队列、vLLM 首 token 时间、vLLM KV 缓存饱和、llama.cpp 延后的请求、LiteLLM 部署宕机、GPU 过热、GPU 饱和、GPU 显存已满、GPU 故障、nvidia-smi 失败、GPU XID 错误。

## 现成的仪表板

**仪表板 › 目录**，**IA et GPU**（AI 与 GPU）系列：NVIDIA GPU、Ollama、vLLM、LiteLLM、Text Generation Inference 和 llama.cpp。
