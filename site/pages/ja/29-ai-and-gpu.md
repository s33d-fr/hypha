---
id: ai-gpu
path: /ja/docs/ai-and-gpu/
title: "AI と GPU：Ollama、vLLM、LiteLLM、TGI、llama.cpp、NVIDIA GPU"
nav: AI と GPU
section: インテグレーション
order: 29
updated: 2026-11-20
description: "HYPHA で AI サーバーを監視します。Ollama、vLLM、LiteLLM、Text Generation Inference、llama.cpp、そして nvidia-smi または DCGM エクスポーター経由の NVIDIA GPU を扱います。"
lead: 推論のキュー、レイテンシー、トークン、KV キャッシュ、ロード済みのモデル、GPU の状態を、エージェントが読み取り専用で収集します。エージェントが生成を開始することはありません。
---
## 一覧

| ソフトウェア | 収集方法 | 有効化 | 名前空間 |
|---|---|---|---|
| Ollama | ローカル API（`/api/version`、`/api/tags`、`/api/ps`） | `127.0.0.1:11434` で自動 | `ollama.*` |
| vLLM | OpenMetrics リーダー、`vllm` プロファイル（ポート 8000） | 宣言が必要 | `vllm.*` |
| LiteLLM | OpenMetrics リーダー、`litellm` プロファイル（ポート 4000） | 宣言が必要 | `litellm.*` |
| Text Generation Inference | OpenMetrics リーダー、`tgi` プロファイル（ポート 8080） | 宣言が必要 | `tgi.*` |
| llama.cpp（`llama-server`） | OpenMetrics リーダー、`llamacpp` プロファイル（ポート 8080） | 宣言が必要 | `llamacpp.*` |
| NVIDIA GPU | `nvidia-smi` | 既定では無効 | `gpu.*` |
| NVIDIA GPU（DCGM） | OpenMetrics リーダー、`dcgm` プロファイル（ポート 9400） | 宣言が必要 | `gpu.*` |

これらのインテグレーションは、生成リクエストを一切送りません。エージェントが読み取るのは一覧とメトリクスだけで、モデルをロードすることも、費用が発生することもありません。

## Ollama

エージェントは 1 分に 1 回、3 つの API ルートを読み取ります。バージョン、インストール済みのモデル（この一覧の所要時間がレスポンスタイムになります）、メモリにロードされているモデルです。

```yaml
integrations:
  ollama:
    url: http://127.0.0.1:11434     # default; any other address turns the integration on
    instances:                      # other Ollama servers, read from this agent
      - {name: gpu-2, url: http://192.0.2.12:11434}
```

| メトリクス | 意味 |
|---|---|
| `ollama.models.installed`、`ollama.models.size` | インストール済みのモデル、ディスク使用量の合計 |
| `ollama.model.size` | 各モデルのサイズ（タグは `ollama_model`、`ollama_family`、`ollama_parameters`、`ollama_quantization`） |
| `ollama.models.loaded`、`ollama.loaded.size`、`ollama.loaded.vram` | ロード済みのモデルと使用中のメモリ |
| `ollama.model.loaded.size`、`.vram`、`.vram_pct` | ロード済みモデルごと。100 % 未満の場合、モデルの一部は CPU で動いています |
| `ollama.model.loaded.expires_in` | アンロードまでの秒数（`keep_alive: -1` のときは存在しません） |
| `ollama.model.loaded.context_length` | ロード済みモデルのコンテキスト長 |
| `ollama.response_time` | モデル一覧の所要時間（秒） |

チェック `ollama.can_connect`：バージョン、インストール済みのモデル、ロード済みのモデル。

## OpenMetrics リーダー経由の推論サーバー

vLLM、LiteLLM、TGI、llama.cpp は、Prometheus 形式でメトリクスを公開します。組み込みのプロファイルが、ポート、残すファミリー、HYPHA での名前、残すラベルを定めています。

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

各ターゲットは `openmetrics.can_connect` チェックを公開し、`instance_name` タグ（`name` を設定しない限りプロファイル名）が付きます。リーダーの動作（レート、ヒストグラム、系列の上限）は[設定](/ja/docs/configuration/)で説明しています。

### vLLM

- `vllm.requests.running`、`vllm.requests.waiting`：実行中と待機中のリクエスト。
- `vllm.kv_cache.usage`：KV キャッシュの使用量。割合で表します（1 = 満杯）。
- `vllm.tokens.prompt`、`vllm.tokens.generation`：毎秒のトークン数。`vllm.preemptions`、`vllm.requests.success`（タグ `finished_reason`）。
- レイテンシー（秒）。`.avg`、`.p50`、`.p95`、`.p99` が付きます：`vllm.time_to_first_token`、`vllm.inter_token_latency`、`vllm.request.latency`、`vllm.request.queue_time`、`vllm.request.prefill_time`、`vllm.request.decode_time`。

残すラベル：`model_name`、`engine`、`finished_reason`。以前のバージョンの vLLM の名前（`gpu_cache_usage_perc`、`time_per_output_token_seconds`）も、同じ HYPHA の名前で読み取られます。

### LiteLLM

Prometheus メトリクスは、LiteLLM のオープンソース版に含まれています。設定でコールバックを有効にします。

```yaml
litellm_settings:
  callbacks: ["prometheus"]
```

バージョン 1.85 以降、`/metrics` にはキーが必要です。`bearer_token_file`（エージェントだけが読み取れるファイル）でエージェントにキーを渡すか、メトリクスを別のポートで公開してください。

- `litellm.requests`、`litellm.requests.failed`：ゲートウェイのリクエストと失敗（毎秒）。
- `litellm.request.latency`、`litellm.llm_api.latency`、`litellm.time_to_first_token`（秒）と `litellm.overhead.latency`（ミリ秒）、およびそのパーセンタイル。
- `litellm.tokens.input`、`.output`、`.total`、`litellm.spend`（LiteLLM が見積もった支出、毎秒）。
- `litellm.deployment.state`（0 は正常、1 は部分的な障害、2 は障害）、`litellm.deployment.requests`、`.success`、`.failures`、`.cooled_down`。
- `litellm.requests.in_flight`、`litellm.remaining.requests`、`litellm.remaining.tokens`、`litellm.cache.hits`、`.misses`。

残すラベル：リクエストされたモデル、モデル、モデルグループ、プロバイダー、レスポンスコード、エラークラス。ユーザー、そのメールアドレス、IP アドレス、キーのハッシュは保持されません。

### Text Generation Inference

- `tgi.queue.size`、`tgi.batch.size`、`tgi.batch.max_tokens`：キューと現在のバッチ。
- `tgi.requests`、`tgi.requests.success`、`tgi.requests.failure`（タグ `err`）。
- 所要時間（秒）とパーセンタイル：`tgi.request.duration`、`.queue_duration`、`.inference_duration`、`.time_per_token`。`tgi.request.generated_tokens`、`tgi.request.input_length`。

プロファイルは TGI のドキュメントの名前に従っています。Docker イメージはコンテナ内でポート 80 を待ち受けます。公開したポートの `url` を設定してください。

### llama.cpp

`llama-server` を `--metrics` 付きで起動します。

- `llamacpp.requests.processing`、`llamacpp.requests.deferred`（空きスロットを待っているリクエスト）。
- `llamacpp.tokens.prompt`、`.prompt_cached`、`.predicted`：毎秒のトークン数。
- `llamacpp.prompt.throughput`、`llamacpp.predicted.throughput`：毎秒のトークン数で表す平均スループット。
- `llamacpp.decode.calls`、`llamacpp.decode.busy_slots`。

## NVIDIA GPU

### nvidia-smi 経由

エクスポーターがない場合、エージェントは 30 秒ごとに `nvidia-smi` を読み取ります。このインテグレーションは既定では無効です。

```yaml
integrations:
  nvidia_gpu:
    enabled: auto          # on when nvidia-smi is present; true to force it
    # path: /usr/bin/nvidia-smi
    # processes: false     # without the list of compute processes
```

| メトリクス | 意味 |
|---|---|
| `gpu.count` | GPU の数 |
| `gpu.utilization`、`gpu.memory.utilization` | GPU とメモリコントローラーの使用率（%） |
| `gpu.memory.total`、`.used`、`.free`（バイト）、`gpu.memory.usage`（%） | GPU メモリ |
| `gpu.temperature`、`gpu.memory.temperature` | 温度（°C） |
| `gpu.power.draw`、`gpu.power.limit`（W）、`gpu.power.usage`（%） | 電力 |
| `gpu.clock.sm`、`gpu.clock.mem`、`gpu.clock.sm.max` | クロック（MHz） |
| `gpu.fan.speed`、`gpu.pstate` | ファン（%）、パフォーマンスステート（0 = P0） |
| `gpu.ecc.corrected`、`gpu.ecc.uncorrected` | ドライバーのロード以降の ECC エラー |
| `gpu.throttle.thermal` | 熱のためにクロックが下がっているときは 1 |
| `gpu.processes`、`gpu.process.memory` | コンピュートプロセスと、プログラムごとのメモリ（`process_name`） |

タグ：`gpu`（インデックス）、`gpu_uuid`、`gpu_name`。チェック：`gpu.can_query`（nvidia-smi が応答し、ドライバーがロードされ、ライブラリと一致している）と、GPU ごとの `gpu.health`（重大：訂正不能な ECC エラー、警告：熱によるスローダウン）。

GPU が提供しない値（`[N/A]`、Grace と DGX Spark マシンのユニファイドメモリ、ファンなし）は送信されません。ドライバーが知らないフィールドはクエリから外され、読み取りが再開されます。

### DCGM エクスポーター経由

`dcgm-exporter`（Kubernetes、コンピュートクラスター）を使う場合は、`dcgm` プロファイルを宣言します。

```yaml
integrations:
  openmetrics:
    - profile: dcgm        # http://127.0.0.1:9400/metrics
```

メトリクスは、単位が同じ場合には nvidia-smi のものと同じ名前になります（`gpu.utilization`、`gpu.temperature`、`gpu.power.draw`、`gpu.clock.sm`、dcgm-exporter 4.9 以降ではバイト単位の `gpu.memory.used`）。それ以外は独自の名前のままです：`gpu.fb.used_mib`、`gpu.fb.free_mib`（MiB、4.8 まで）、`gpu.utilization_ratio`（割合、4.9）、`gpu.xid_error`、`gpu.pcie.replays`、`gpu.remapped_rows.*`、`gpu.engine.active`、`gpu.tensor.active`、`gpu.dram.active`。タグ：`gpu`、`uuid`、`modelname`、Kubernetes では `pod`、`namespace`、`container` も付きます。メモリ温度は保持されません。センサーのない GPU では、DCGM が番兵値を返すためです。

1 台のマシンでは、nvidia-smi と DCGM のどちらか一方を選んでください。両方は使いません。

## モニターテンプレート

カタログの **IA et GPU**（AI と GPU）ファミリー：Ollama への到達不能または遅延、推論サーバーへの到達不能（`instance_name` ごと）、vLLM または TGI の推論キュー、vLLM の最初のトークンまでの時間、vLLM の KV キャッシュの飽和、llama.cpp による保留リクエスト、LiteLLM デプロイメントのダウン、GPU の高温、GPU の飽和、GPU メモリの満杯、GPU の故障、nvidia-smi の失敗、GPU の XID エラー。

## すぐに使えるダッシュボード

**ダッシュボード › カタログ**、**IA et GPU**（AI と GPU）ファミリー：NVIDIA GPU、Ollama、vLLM、LiteLLM、Text Generation Inference、llama.cpp。
