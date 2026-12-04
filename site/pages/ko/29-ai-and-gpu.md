---
id: ai-gpu
path: /ko/docs/ai-and-gpu/
title: "AI와 GPU: Ollama, vLLM, LiteLLM, TGI, llama.cpp, NVIDIA GPU"
nav: AI와 GPU
section: 통합
order: 29
updated: 2026-11-20
description: "HYPHA로 AI 서버를 모니터링해요. Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp, 그리고 nvidia-smi나 DCGM 익스포터를 통한 NVIDIA GPU를 다뤄요."
lead: 추론 큐, 지연 시간, 토큰, KV 캐시, 로드된 모델, GPU 상태를 에이전트가 읽기 전용으로 수집해요. 에이전트가 생성을 시작하는 일은 없어요.
---
## 한눈에 보기

| 소프트웨어 | 수집 방식 | 활성화 | 네임스페이스 |
|---|---|---|---|
| Ollama | 로컬 API(`/api/version`, `/api/tags`, `/api/ps`) | `127.0.0.1:11434`에서 자동 | `ollama.*` |
| vLLM | OpenMetrics 리더, `vllm` 프로필(포트 8000) | 선언 필요 | `vllm.*` |
| LiteLLM | OpenMetrics 리더, `litellm` 프로필(포트 4000) | 선언 필요 | `litellm.*` |
| Text Generation Inference | OpenMetrics 리더, `tgi` 프로필(포트 8080) | 선언 필요 | `tgi.*` |
| llama.cpp(`llama-server`) | OpenMetrics 리더, `llamacpp` 프로필(포트 8080) | 선언 필요 | `llamacpp.*` |
| NVIDIA GPU | `nvidia-smi` | 기본으로 꺼짐 | `gpu.*` |
| NVIDIA GPU(DCGM) | OpenMetrics 리더, `dcgm` 프로필(포트 9400) | 선언 필요 | `gpu.*` |

이 통합들은 생성 요청을 전혀 보내지 않아요. 에이전트는 목록과 메트릭만 읽을 뿐이고, 모델을 로드하지도 않으며 비용이 발생하지도 않아요.

## Ollama

에이전트는 1분에 한 번 세 가지 API 경로를 읽어요. 버전, 설치된 모델(이 목록을 가져오는 데 걸린 시간이 응답 시간이에요), 메모리에 로드된 모델이에요.

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| 메트릭 | 의미 |
|---|---|
| `ollama.models.installed`, `ollama.models.size` | 설치된 모델, 디스크 사용량 합계 |
| `ollama.model.size` | 각 모델의 크기(태그는 `ollama_model`, `ollama_family`, `ollama_parameters`, `ollama_quantization`) |
| `ollama.models.loaded`, `ollama.loaded.size`, `ollama.loaded.vram` | 로드된 모델과 사용 중인 메모리 |
| `ollama.model.loaded.size`, `.vram`, `.vram_pct` | 로드된 모델별. 100 % 미만이면 모델 일부가 CPU에서 실행돼요 |
| `ollama.model.loaded.expires_in` | 언로드까지 남은 초(`keep_alive: -1`이면 없어요) |
| `ollama.model.loaded.context_length` | 로드된 모델의 컨텍스트 길이 |
| `ollama.response_time` | 모델 목록을 가져오는 데 걸린 시간(초) |

`ollama.can_connect` 점검: 버전, 설치된 모델, 로드된 모델.

## OpenMetrics 리더를 통한 추론 서버

vLLM, LiteLLM, TGI, llama.cpp는 메트릭을 Prometheus 형식으로 공개해요. 내장 프로필이 포트, 남길 패밀리, HYPHA에서의 이름, 남길 레이블을 정해 줘요.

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

각 대상은 `openmetrics.can_connect` 점검을 공개하고 `instance_name` 태그(`name`을 설정하지 않으면 프로필 이름)가 붙어요. 리더의 동작(비율, 히스토그램, 시리즈 상한)은 [설정](/ko/docs/configuration/)에서 설명해요.

### vLLM

- `vllm.requests.running`, `vllm.requests.waiting`: 실행 중인 요청과 대기 중인 요청.
- `vllm.kv_cache.usage`: KV 캐시 사용량. 비율로 표시해요(1 = 가득 참).
- `vllm.tokens.prompt`, `vllm.tokens.generation`: 초당 토큰 수. `vllm.preemptions`, `vllm.requests.success`(태그 `finished_reason`).
- 지연 시간(초). `.avg`, `.p50`, `.p95`, `.p99`가 붙어요: `vllm.time_to_first_token`, `vllm.inter_token_latency`, `vllm.request.latency`, `vllm.request.queue_time`, `vllm.request.prefill_time`, `vllm.request.decode_time`.

남기는 레이블: `model_name`, `engine`, `finished_reason`. 이전 vLLM 버전의 이름(`gpu_cache_usage_perc`, `time_per_output_token_seconds`)도 같은 HYPHA 이름으로 읽혀요.

### LiteLLM

Prometheus 메트릭은 LiteLLM의 오픈 소스 에디션에 포함돼 있어요. 설정에서 콜백을 켜세요.

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

버전 1.85부터 `/metrics`에는 키가 필요해요. `bearer_token_file`(에이전트만 읽을 수 있는 파일)로 에이전트에 키를 전달하거나, 메트릭을 별도 포트로 제공하세요.

- `litellm.requests`, `litellm.requests.failed`: 게이트웨이 요청과 실패(초당).
- `litellm.request.latency`, `litellm.llm_api.latency`, `litellm.time_to_first_token`(초)과 `litellm.overhead.latency`(밀리초), 그리고 그 백분위수.
- `litellm.tokens.input`, `.output`, `.total`, `litellm.spend`(LiteLLM이 추정한 지출, 초당).
- `litellm.deployment.state`(0은 정상, 1은 부분 장애, 2는 장애), `litellm.deployment.requests`, `.success`, `.failures`, `.cooled_down`.
- `litellm.requests.in_flight`, `litellm.remaining.requests`, `litellm.remaining.tokens`, `litellm.cache.hits`, `.misses`.

남기는 레이블: 요청된 모델, 모델, 모델 그룹, 프로바이더, 응답 코드, 오류 클래스. 사용자, 이메일 주소, IP 주소, 키의 해시는 보관하지 않아요.

### Text Generation Inference

- `tgi.queue.size`, `tgi.batch.size`, `tgi.batch.max_tokens`: 큐와 현재 배치.
- `tgi.requests`, `tgi.requests.success`, `tgi.requests.failure`(태그 `err`).
- 소요 시간(초)과 백분위수: `tgi.request.duration`, `.queue_duration`, `.inference_duration`, `.time_per_token`. `tgi.request.generated_tokens`, `tgi.request.input_length`.

프로필은 TGI 문서의 이름을 따라요. Docker 이미지는 컨테이너 안에서 80번 포트로 수신 대기해요. 공개한 포트의 `url`을 설정하세요.

### llama.cpp

`llama-server`를 `--metrics`와 함께 시작하세요.

- `llamacpp.requests.processing`, `llamacpp.requests.deferred`(빈 슬롯을 기다리는 요청).
- `llamacpp.tokens.prompt`, `.prompt_cached`, `.predicted`: 초당 토큰 수.
- `llamacpp.prompt.throughput`, `llamacpp.predicted.throughput`: 초당 토큰 수로 나타낸 평균 처리량.
- `llamacpp.decode.calls`, `llamacpp.decode.busy_slots`.

## NVIDIA GPU

### nvidia-smi 사용

익스포터가 없으면 에이전트는 30초마다 `nvidia-smi`를 읽어요. 이 통합은 기본으로 꺼져 있어요.

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| 메트릭 | 의미 |
|---|---|
| `gpu.count` | GPU 수 |
| `gpu.utilization`, `gpu.memory.utilization` | GPU와 메모리 컨트롤러 사용률(%) |
| `gpu.memory.total`, `.used`, `.free`(바이트), `gpu.memory.usage`(%) | GPU 메모리 |
| `gpu.temperature`, `gpu.memory.temperature` | 온도(°C) |
| `gpu.power.draw`, `gpu.power.limit`(W), `gpu.power.usage`(%) | 전력 |
| `gpu.clock.sm`, `gpu.clock.mem`, `gpu.clock.sm.max` | 클록(MHz) |
| `gpu.fan.speed`, `gpu.pstate` | 팬(%), 성능 상태(0 = P0) |
| `gpu.ecc.corrected`, `gpu.ecc.uncorrected` | 드라이버를 로드한 이후의 ECC 오류 |
| `gpu.throttle.thermal` | 열 때문에 클록이 낮아졌으면 1 |
| `gpu.processes`, `gpu.process.memory` | 컴퓨트 프로세스와 프로그램별 메모리(`process_name`) |

태그: `gpu`(인덱스), `gpu_uuid`, `gpu_name`. 점검: `gpu.can_query`(nvidia-smi가 응답하고, 드라이버가 로드돼 있고, 라이브러리와 일치함)와 GPU별 `gpu.health`(심각: 정정 불가능한 ECC 오류, 경고: 열로 인한 속도 저하).

GPU가 제공하지 않는 값(`[N/A]`, Grace와 DGX Spark 머신의 통합 메모리, 팬 없음)은 보내지 않아요. 드라이버가 모르는 필드는 쿼리에서 빼고 읽기를 다시 시작해요.

### DCGM 익스포터 사용

`dcgm-exporter`(Kubernetes, 컴퓨트 클러스터)를 쓴다면 `dcgm` 프로필을 선언하세요.

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

메트릭은 단위가 같으면 nvidia-smi와 같은 이름을 써요(`gpu.utilization`, `gpu.temperature`, `gpu.power.draw`, `gpu.clock.sm`, dcgm-exporter 4.9부터는 바이트 단위의 `gpu.memory.used`). 나머지는 고유한 이름을 유지해요: `gpu.fb.used_mib`, `gpu.fb.free_mib`(MiB, 4.8까지), `gpu.utilization_ratio`(비율, 4.9), `gpu.xid_error`, `gpu.pcie.replays`, `gpu.remapped_rows.*`, `gpu.engine.active`, `gpu.tensor.active`, `gpu.dram.active`. 태그: `gpu`, `uuid`, `modelname`, Kubernetes에서는 `pod`, `namespace`, `container`도 붙어요. 메모리 온도는 보관하지 않아요. 센서가 없는 GPU에서는 DCGM이 센티널 값을 보고하기 때문이에요.

한 머신에서는 nvidia-smi와 DCGM 중 하나만 고르세요. 둘 다 쓰지는 마세요.

## 모니터 템플릿

카탈로그의 **IA et GPU**(AI와 GPU) 패밀리: Ollama 도달 불가 또는 지연, 추론 서버 도달 불가(`instance_name`별), vLLM 또는 TGI 추론 큐, vLLM 첫 토큰까지의 시간, vLLM KV 캐시 포화, llama.cpp가 보류한 요청, LiteLLM 배포 다운, GPU 과열, GPU 포화, GPU 메모리 가득 참, GPU 결함, nvidia-smi 실패, GPU XID 오류.

## 바로 쓸 수 있는 대시보드

**대시보드 › 카탈로그**, **IA et GPU**(AI와 GPU) 패밀리: NVIDIA GPU, Ollama, vLLM, LiteLLM, Text Generation Inference, llama.cpp.
