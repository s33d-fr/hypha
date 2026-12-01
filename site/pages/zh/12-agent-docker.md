---
id: agent-docker
path: /zh/docs/agent-docker/
title: 在 Docker 容器中运行 Agent
nav: Docker
section: 安装 Agent
order: 12
updated: 2026-11-19
description: 在 Docker 容器中运行 hypha-agent，监控宿主机及其容器；卷、权限与日志文件。
lead: Agent 镜像监控运行它的宿主机、宿主机的进程、网络和容器。
---
## 运行

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

**设置 › 安装 Agent** 的 **Docker** 标签页给出带有当前已发布版本的命令。

| 选项 | 原因 |
|---|---|
| `--network host`、`--pid host` | 看到的是宿主机的网络和进程，而不是容器的 |
| `--cap-add SYS_PTRACE`、`apparmor=unconfined` | 把每个连接关联到对应进程 |
| `/proc`、`/sys`、`/` 只读 | 宿主机系统和磁盘指标 |
| `docker.sock` 只读 | 容器列表和指标 |
| `hypha-agent` 卷 | Agent 身份和发送缓冲区，重启后仍然保留 |

## 跟踪日志文件

该镜像不读取宿主机的 systemd 日志：如需读取，请在宿主机上安装 Agent（[Linux](/zh/docs/agent-linux/)）。要跟踪文件，先挂载这些文件，再挂载声明它们的配置：

```bash
-v /var/log/nginx:/host/log/nginx:ro \
-v /etc/hypha/hypha.yaml:/etc/hypha/hypha.yaml:ro
```

```yaml
logs:
  enabled: true
  journald: false
  files:
    - {path: /host/log/nginx/*.log, service: nginx, source: nginx}
```

用 `-e` 传入的 `HYPHA_API_KEY` 和 `HYPHA_URL` 优先于文件。

## 容器中有哪些不同

- 更新随镜像而来（对新版本执行 `docker pull`），绝不由 Agent 自身完成。
- 无法对宿主机的服务执行远程操作：镜像中没有 `systemctl`。
- 私有拨测、SNMP、清单和集成的工作方式与在主机上相同；它们的设置挂载在 `/etc/hypha/conf.d/` 中。

## OpenTelemetry 与 StatsD 中继

使用 `--network host` 时，宿主机上的应用可通过 `127.0.0.1:4318` 访问 Agent 的 OTLP 中继，通过 `127.0.0.1:8125/udp` 访问 StatsD。请在挂载的配置中启用 `otlp.enabled: true`。参见[链路追踪](/zh/docs/traces/)。
