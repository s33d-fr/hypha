---
id: ci-forges
path: /tr/docs/ci-forges-and-business-apps/
title: "CI, forge'lar, registry'ler ve iş uygulamaları: Jenkins, GitHub, Zot, Odoo"
nav: CI, forge'lar ve iş uygulamaları
section: Entegrasyonlar
order: 29
updated: 2026-11-21
description: "Jenkins (JSON API), GitHub ve GitHub Enterprise Cloud (salt okunur bağlayıcı), Zot OCI registry'si (metrik uzantısı) ve Odoo (sağlık, sürüm, worker'lar) için HYPHA ajanı entegrasyonları: ayarlar, izinler, metrikler, kontroller, izleyici şablonları."
lead: Başarısız build'ler, büyüyen kuyruklar, kırmızı iş akışları, registry ve ERP; ajan tarafından salt okunur olarak okunur.
---
## İlke

Bu entegrasyonlar diğerlerinin kurallarını izler ([Uygulamalar ve hizmetler](/tr/docs/applications-and-services/)): `auto` modunda, yazılımı olağan adresinde yanıt veren bir prob kendiliğinden açılır; yapılandırmada verilen bir adres veya hesap niyeti belirtir ve hatalar ilk çalıştırmadan itibaren bildirilir. Yazılım bir kez görüldükten sonra, yanıt vermeyi bırakırsa `<name>.can_connect` kontrolü kritik olur. Birden fazla hedef `instances` ile tanımlanır ([Yapılandırma](/tr/docs/configuration/)). Hiçbir zaman bir şey yazılmaz: build başlatılmaz, iş akışı yeniden çalıştırılmaz, imaj gönderilmez, Odoo veritabanı açılmaz.

Her entegrasyonun kendi [izleyici şablonları](/tr/docs/monitors/) (“CI et forges”, “Dépôts et registres”, “Applications métier” aileleri) ve hazır panosu vardır (**Panolar › Katalog**).

## Jenkins

Ajan, Jenkins JSON API'sini her 60 saniyede bir okur: `/api/json` (işler ve son build'leri, klasörler ve üç düzeye kadar multibranch projeleri), `/queue/api/json` (build kuyruğu), `/computer/api/json` (executor'lar ve düğümler) ve Metrics eklentisi kuruluysa onun sağlık kontrolleri. `auto` modunda prob, `127.0.0.1:8080` adresinde bir Jenkins yanıt verdiğinde açılır (`X-Jenkins` başlığı).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Hesap izinleri (matris stratejisi): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. İsteğe bağlı: sağlık kontrolleri için **Metrics/HealthCheck** (Metrics eklentisi); Jenkins yalnızca bu izinle gösterdiği için düğümlerin boş alanı ve yanıt süresi için **Agent/Connect**. Agent/Connect ayrıca bir build ajanı bağlamaya da izin verir: yalnızca düğüm disk alanı sizin için bu riskten daha önemliyse verin.

| Metrik | Anlamı |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | izlenen işler, son build'i başarısız, kararsız, devre dışı, çalışan |
| `jenkins.job.health` (`job`) | işin sağlığı (0 ila 100, Jenkins hava durumu) |
| `jenkins.job.last_build.duration` (`job`) | tamamlanan son build'in süresi, saniye cinsinden |
| `jenkins.job.last_success.age` (`job`) | son başarılı build'den bu yana geçen süre |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | build kuyruğu: bekleyen, engellenen, hazır, “stuck” işaretli, en eskisinin beklemesi |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | executor'lar, meşgul, boşta, meşgul oran (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | düğümler ve çevrimdışı düğümler |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | düğümün boş alanı ve yanıt süresi (Agent/Connect izni) |
| `jenkins.health_check` (`check`) | Metrics eklentisi kontrolleri (1 sağlıklı, 0 başarısız) |
| `jenkins.quieting_down` | bir kapatma hazırlanırken 1 |

Kontroller: `jenkins.can_connect`; iş başına `jenkins.job.status` (son build başarısızsa CRIT, kararsız veya iptal edilmişse WARN; hiç build edilmemiş veya devre dışı bir iş değerlendirilmez); düğüm başına `jenkins.node.status` (çevrimdışıysa CRIT, bir yönetici tarafından çevrimdışı yapılmışsa WARN); `jenkins.queue` (Jenkins build'leri “stuck” olarak işaretlediğinde WARN, nedeniyle birlikte: “etiketli düğüm yok…”); `jenkins.health` (bir Metrics eklentisi kontrolü başarısız olduğunda CRIT, hazırlanan bir kapatma sırasında WARN).

Şablonlar: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Hazır pano: **Jenkins**.

Jenkins 2.580.2 LTS üzerinde (`jenkins/jenkins:lts-jdk21` imajı, Folders ve Metrics eklentileri), yukarıdaki izinlere sahip bir hesapla test edildi: başarılı, başarısız, kararsız ve iç içe işler, etiketli düğüm bulunmadığı için takılan bir build, hiç bağlanmamış bir düğüm (CRIT), durdurulan Jenkins (CRIT, ardından yeniden yeşil).

## GitHub

**github.com** veya **GitHub Enterprise Cloud** (`*.ghe.com`) için salt okunur bağlayıcı; [bulut bağlayıcıları](/tr/docs/cloud/) gibi kurulmuştur: tek bir ajan onu sorgular ve metrikleri o ajanın adını taşır. Her `interval` süresinde (varsayılan 5 dakika), adı verilen her depo için:

- varsayılan dal (6 saatte bir yeniden okunur);
- son 100 GitHub Actions çalıştırması: her iş akışının varsayılan daldaki son tamamlanan çalıştırması (pull request'ler ve etiketler hariç), kuyruktaki ve çalışan çalıştırmalar;
- izin veren bir belirteçle: açık Dependabot, code scanning ve secret scanning uyarıları (türe göre en çok 100);
- API kotası (`/rate_limit`, kotaya sayılmaz).

```yaml
integrations:
  github:
    repositories: [my-org/site, my-org/api]
    token: github_pat_…           # optional for a public repository
    # endpoint: https://api.my-company.ghe.com   # GitHub Enterprise Cloud (data residency)
    interval: 5m
    security: auto                # alerts read when the token allows it; false to skip them
    tags: {forge: github}
```

Belirteç olmadan yalnızca herkese açık depolar okunabilir ve GitHub makinenin genel adresine **saatte 60 istek** tanır (depo ve sorgulama başına iki): aralık bu durumda en az 5 dakikadır ve adı verilen depolar bu kotayı aşacaksa ajan uyarır. Belirteçle (saatte 5.000 istek) en az bir dakika. Önerilen belirteç: izlenen depolarla sınırlı, salt okunur bir **fine-grained token**: **Actions**, **Metadata** ve uyarılar için **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Belirtecin okuyamadığı bir uyarı türü atlanır ve `github.can_connect` iletisinde adı geçer.

| Metrik | Anlamı |
|---|---|
| `github.workflows.failing` (`repo`) | varsayılan daldaki son çalıştırması başarısız olan iş akışları |
| `github.workflow.run.duration` (`repo`, `workflow`) | tamamlanan son çalıştırmanın süresi |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | kuyruktaki çalıştırmalar, çalışan çalıştırmalar, kuyruktaki en eski çalıştırmanın beklemesi (saniye) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | önem derecesine göre açık uyarılar (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | açığa çıkan sırlar, açık uyarılar |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | API kotası |

Kontroller: `github.can_connect`; iş akışı başına `github.workflow.status` (başarısız veya zaman aşımına uğradıysa CRIT, iptal edildiyse veya bir eylem bekliyorsa WARN); depo başına `github.security` (kritik bir uyarı veya açığa çıkmış bir sır açıksa CRIT, yüksek önemli bir uyarı için WARN); `github.rate_limit` (kotanın %10'unun altında WARN, tükenince CRIT). GitHub'ın kendi iş akışları (Dependabot, bağımlılık grafiği) yoluyla adlandırılır (`dependabot/update-graph`).

Şablonlar: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Hazır pano: **GitHub**.

Herkese açık github.com API'sinde, belirteçsiz, herkese açık bir depoyla test edildi (başarılı iş akışları, dinamik Dependabot iş akışı). Belirteç, güvenlik uyarıları ve GitHub Enterprise Cloud, GitHub REST API belgelerini (2022-11-28 sürümü) ve ajan testlerinde yeniden üretilen yanıt biçimlerini izler; henüz gerçek bir hesapta okunmadılar.

## Zot

[Zot](https://zotregistry.dev) OCI registry'si, metriklerini `metrics` uzantısıyla Prometheus biçiminde yayımlar (tam imaj; “minimal” imajda yoktur). Zot'un `config.json` dosyasında:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Ardından [OpenMetrics okuyucusunun](/tr/docs/prometheus-software/) `zot` profili:

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrik | Anlamı |
|---|---|
| `zot.http.requests` (`code`, `method`) | saniye başına istekler |
| `zot.http.latency` (`method`) | gecikme (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | saniye başına imaj indirmeleri ve yüklemeleri |
| `zot.repo.storage` (`repo`) | depo başına kullanılan alan, bayt cinsinden |
| `zot.storage.lock_latency` (`locktype`) | depolama kilidi beklemesi (histogram) |
| `zot.gc.duration` | depolama garbage collection'ı (summary) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | arka plan görevleri: kuyruk, meşgul veya boşta çalışanlar |

Şablonlar: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Hazır pano: **Zot**.

Zot v2.1.23 üzerinde (`zot-linux-amd64` imajı, bir kapsayıcıda) test edildi: bir imaj gönderilip ardından çekildi, registry durduruldu (`openmetrics.can_connect` CRIT, ardından yeniden yeşil).

## Odoo

Ajan, Odoo'yu (17 ve sonrası) her 30 saniyede bir, hesap olmadan okur:

- `/web/health`; Odoo 18'den beri `?db_server_status=1` ayrıca PostgreSQL sunucusunun yanıt verdiğini kontrol eder: başarısızlığı “fail” döndürür;
- sürüm, XML-RPC ile (`/xmlrpc/2/common`, `version` yöntemi); XML-RPC devre dışıysa veya kaldırılmışsa `/web/webclient/version_info` kullanılır;
- her birinin yanıt süresi;
- url makinenin kendisini gösteriyorsa: `/proc` içindeki Odoo süreçleri (ana veya iş parçacıklı sunucu, worker'lar, canlı bildirimler için gevent süreci) ve resident bellekleri. `setproctitle` kuruluysa HTTP ve cron worker'ları ayırt edilir; kurulu değilse (resmî imaj) hepsi “worker” olur.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrik | Anlamı |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` veya `version_info`) | yanıt süresi, milisaniye cinsinden |
| `odoo.database.reachable` | Odoo'nun PostgreSQL sunucusu yanıt verdiğinde 1 (Odoo 18 ve sonrası) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | rol başına süreçler ve resident bellek |
| `odoo.workers` | çalışan worker'lar (çok süreçli mod, `workers` > 0) |

Kontroller: `odoo.can_connect` (sürümle birlikte) ve `odoo.health` (`/web/health` “fail” döndürdüğünde CRIT). PostgreSQL'in kendisi [PostgreSQL entegrasyonuyla](/tr/docs/databases/) izlenir.

Şablonlar: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Hazır pano: **Odoo**.

Odoo 19.0 üzerinde (resmî `odoo:19` imajı, iki HTTP worker'ı ve bir cron ile çok süreçli mod, PostgreSQL 17) test edildi: sürüm XML-RPC ile okundu, beş süreç görüldü (ana süreç, üç worker, gevent), veritabanı bağlantıları yasaklandı (`odoo.health` CRIT, ardından yeniden yeşil), Odoo durduruldu (CRIT).
