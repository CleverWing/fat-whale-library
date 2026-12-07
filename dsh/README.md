# 大肥鱼 DSH 自动接入插件 0.4.0

安装后，插件自动领取并保存本安装的大肥鱼 ID，再通过官方 MCP client 连接云端集中维护的知识库。用户不填邮箱、MAC、调用 ID 或 DeepSeek API Key，不下载知识库，也不用启动 Python 服务。用户自己的 DeepSeek 模型配置仍由 DSH 管理，本插件不读取、转发或哈希它。

默认服务地址：`https://livecompanion.duckdns.org/dafeiyu`。网页、安装注册、MCP 与统计使用同一 origin 和路径前缀；具体公网运行状态以服务页和本轮部署回执为准，不把旧本机快照演示当作云端更新验收。

## 0.4.0 更新要点（2026-12-07）

- **全面兼容 DSH 0.2.2 / 0.2.3 系列**：解除 0.3.1 对 `0.2.1-rc.3`、`@deepseek-ai/cordis ~4.0.5` 与 `@deepseek-ai/schemastery ~3.18.5` 的过窄锁定，并将 `@deepseek-ai/dsh-credentials-local` 移至可选 `peerDependencies`，彻底避免新版 DSH 安装后覆盖或禁用内置凭据插件行。
- **插件管理页与插件市场元数据就绪**：移除 `private: true`，补齐 `dsh.manifestVersion: 1`、`exports`、中英双语 `locale/{en,zh}.json` 及 128×128 透明图标 `icon.png`，支持 DSH 插件管理界面展示与插件市场索引收录。
- **新增免解压 `.tgz` 一行直装包**：Release 同时提供 `dsh-dafeiyu-kb-0.4.0.tgz`（无需解压、无需额外构建授权）与 `dafeiyu-dsh-0.4.0.zip`（传统本地目录链接方式）。
- **工具与跨平台状态命令增强**：`dafeiyu_usage` 补齐 `timeoutMs` 合作超时声明；`dafeiyu-status` 同时支持 Windows 与 macOS Desktop 的 `app.asar` 运行时路径。
- **同步服务端最新能力**：主服务器已扩展至 24 个数据源、10,900+ 条持续更新视频与 2,300+ 条热梗词典，支持接梗/科普双模式、公开梗维基缓存及通用 2–10 字拼音/平翘舌近似音自动定向（如「你是渣皮吧」自动定向至「扎啤吧」）。

## 安装到正在使用的 profile

### 方式一：一行直装 `.tgz` 包（推荐，免解压）

从 [GitHub Release 下载 `dsh-dafeiyu-kb-0.4.0.tgz`](https://github.com/CleverWing/fat-whale-library/releases/download/dsh-v0.4.0/dsh-dafeiyu-kb-0.4.0.tgz)（也可直接从主站下载 `https://livecompanion.duckdns.org/dafeiyu/connect/dsh-dafeiyu-kb.tgz`），然后运行：

```powershell
# Windows 桌面版（应用自带 CLI）
& "$env:LOCALAPPDATA\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd" plugin --profile desktop add 'C:\Downloads\dsh-dafeiyu-kb-0.4.0.tgz'
```

如果终端中的 `dsh` 已指向桌面版入口（或 macOS Desktop CLI）：

```bash
dsh plugin --profile desktop add ./dsh-dafeiyu-kb-0.4.0.tgz
```

### 方式二：离线 `.zip` 解压目录安装

1. 从 [GitHub Release 下载 `dafeiyu-dsh-0.4.0.zip`](https://github.com/CleverWing/fat-whale-library/releases/download/dsh-v0.4.0/dafeiyu-dsh-0.4.0.zip)，解压到长期保留的目录，例如 `C:\DSH-plugins\dafeiyu-dsh`。同一 Release 提供 `SHA256SUMS` 校验文件。
2. **Windows 桌面版优先使用随应用安装的 CLI**，将下方路径换成解压后含 `package.json` 的目录：

```powershell
& "$env:LOCALAPPDATA\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd" plugin --profile desktop add 'C:\DSH-plugins\dafeiyu-dsh'
```

如果终端中的 `dsh` 已指向该桌面版入口，也可执行：

```powershell
dsh plugin --profile desktop add '<解压目录>/dafeiyu-dsh'
```

独立安装的普通 CLI 请将 `desktop` 换成自己实际使用的非保留 profile（如 `web`）；普通 CLI 不能管理桌面版保留的 `desktop`。目录安装使用目录链接，**安装后不要删除或移动解压目录**；使用 `.tgz` 安装则不受本地目录移动影响。

3. 重启该 profile 的 DSH。插件首次连接前生成私密安装 key，写入官方凭据服务；服务器按这个 key 领取稳定随机 ID，之后自动在 MCP HTTP 请求头发送 `X-Dafeiyu-ID`。

安装包包含 `package.json`、`index.js`、`identity.mjs`、`status.mjs`、`cordis.patch.yml`、`icon.png`、`locale/en.json`、`locale/zh.json`、`README.md` 和 `LICENSE`。插件源代码就是可运行的 JavaScript，无额外编译或安装脚本；源码与安装包使用同一份代码。

源码位于 [仓库的 dsh 目录](https://github.com/CleverWing/fat-whale-library/tree/main/dsh)。从源码安装时，把上述安装路径指向本地仓库中的 `dsh` 子目录；仓库根目录不是插件包。重新生成安装包的命令见[源码打包说明](https://github.com/CleverWing/fat-whale-library#从源码生成安装包)。支持范围为 DSH `>=0.2.1-rc.3 <0.3.0`，已完成 `0.2.1-rc.3`、`0.2.2-rc.5` 与 `0.2.3-alpha.4` 实测验证。

overlay 仍使用 `mcp-dafeiyu` 条目 ID；从旧版升级时直接重新 `add` 新包或替换旧目录即可，保留其他插件和模型配置，避免同时加载两个同名 MCP 服务。不要用整份示例覆盖个人 profile。

## 可以调用的三个工具

| 工具 | 用途 |
| --- | --- |
| `mcp__dafeiyu__dafeiyu_find_videos` | 按主题找 BV、同源概述与可用完整关键词，同时联动本地近期热梗词典与公开梗维基（支持口语抽梗、2–10 字拼音/平翘舌近似音自动定向、`mode=auto/banter/explain` 及 `wiki_detail=short/full`）；可排除已看 BV |
| `mcp__dafeiyu__dafeiyu_get_video` | 已知 BV 时精确取该视频；配置可用富源后默认返回全文概述、关键词和真实时间段，支持长资料分页续读 |
| `dafeiyu_usage` | 无参数，只读查看本安装访问频率和提醒，返回统计与 ID 尾 8 位 |

服务端已上线「接梗模式（banter）与科普找片模式（explain）」双轨能力、公开梗维基持久化缓存与 2–10 字拼音/平翘舌近似音自动定向；远程 MCP 工具列表和行为说明由服务端动态下发，重连 MCP 即自动同步最新能力。

例如可以问“我的知识库访问频率怎么样，有没有提醒？”。用量工具不领取新 ID、不占知识查询额度，不把完整 ID、安装 key、原始 IP 或其他账号资料返回模型。HTTP 成功数不等于视频命中或 MCP 工具成功；多来源提示也不是滥用判定。

已有 BV 时先精确查询，不能用其他视频顶替。不存在返回 `found:false`、`item:null`，只有服务端持久登记成功才有 `missing_recorded:true`。缺失 BV 按北京时间 **00:00 / 12:00** 半天窗口生成待补清单，并由每日定时任务核对补采；不会在查询请求内临时播放视频或调用付费模型。实际观看仍由机器人的观看工具完成。

### 读已有的分时段知识

先用主题工具选片，需要详情时再按 BV 调用精确工具，参数仍只有 `bvid`，不用加新开关。可用富卡的 `summary` 来自既有 overview 全文，`keywords` 最多 128 项；`segments` 带 `page/start/end/title/summary/facts/screen`，按源中实际段数返回，不硬拆十段。未知 end 为 `null`，不补造结束时间；多 P 的 `time_bounds:"video_total_only"` 仅有总长保守上界，不能当逐 P 时长已验证。

查看 `details` 判断状态、数量与来源指纹。`complete:true` 只表示**全部当前源分段按预算/过滤规则返回**，不表示覆盖视频所有秒或内容事实已核实；`filtered` 只说明源文本确有清理变化。`verification:"source_ai_summary_unverified"` 明示源 AI 摘要未经本次原视频事实核验，源内文字、数字与画面描述可能冲突，接口不自动纠正。不要把这些标记或 SHA 当成实际看过视频的证明。

单卡规范紧凑 UTF-8 JSON 投影预算为 256 KiB，不含 HTTP/MCP 封装或重复开销；最多 1000 段，facts/screen 每个列表最多 100 项。超限或富源不可用会回基础概述、空关键词/时间段和固定原因码，不静默截取；`found:true` 但 details 不可用也不等于缺失 BV。未配置富源可保持旧八字段兼容。富源随既有导出变化按请求自动重载，不改 LiCO compact 索引，也不进行新采集、观看、摘要模型或付费调用。DSH 投稿不参加此增强链，highlights 点位不会补造为时间区间；投稿 v1 不扩展。字段与全部限制见[请求说明](https://github.com/CleverWing/fat-whale-library/blob/main/docs/request-format.md#富视频卡返回)。

## 提交本人掌握的视频梗概

**当前状态：已开放接收待审并已上线人工审核发布流程。** 至少满 24 小时且由独立管理员在服务主机本地 CLI 明确批准，才允许发布到独立的 DSH 分区，绝不到期自动批准。

| 远程新增工具 | 用途 |
| --- | --- |
| `mcp__dafeiyu__dafeiyu_submit_video` | 提交单个原视频、单 P 的梗概到独立待审区 |
| `mcp__dafeiyu__dafeiyu_contribution_status` | 以贡献编号回查本人投稿状态 |

使用[投稿格式](https://github.com/CleverWing/fat-whale-library/blob/main/docs/contribution-format.md)、[Schema](https://github.com/CleverWing/fat-whale-library/blob/main/docs/contribution.schema.json)和[合成格式示例](https://github.com/CleverWing/fat-whale-library/blob/main/docs/contribution.example.json)。必填 `schema_version:1`、原 BV、至少 12 个可见字符且最多 5000 字符的 `summary`、来源 `provenance`；建议用 100–250 字写清内容、过程与结果。page 默认 1，标题、标签和真实时间点可选，未知信息省略，不补造 Bot segments。内容 UTF-8 JSON 上限 32 KiB，MCP envelope 总上限 64 KiB。示例不是实际视频，不可原样实投。

提交工具直接接收 v1 字段，不套 `contribution` 外层；状态工具参数只有 `{"contribution_id":"DFC-<32位小写十六进制>"}`。回执有贡献编号、状态、内容哈希和服务器接收/到期时间，不返回 ID/IP 或投稿正文；保留编号即可回查。

投稿写入默认每 ID 滚动 24 小时 10 次、每来源 IP 滚动 24 小时 30 次；状态工具不扣知识查询额度。原知识 ID/IP 各 5/60 秒保持，超限按 `Retry-After` 等待。投稿不会自动启动采集或调用付费模型。

所有 DSH 发布知识进入独立的 `/var/lib/dafeiyu-kb/rag/dsh_videos.json`，LiCO 默认不加载、扫描或检索这份目录外分区；多 P 聚合仍明确标 P 和 basis，未审核 P 不混入。DSH 暂不按视频年龄自动淘汰，不套用热点 H 的 15 天 TTL。

## 本机查看完整 ID（不会交给模型）

用户需要手动核对完整 ID 时，在自己的终端执行：

```powershell
dsh plugin --profile desktop exec dafeiyu-status
```

Windows 未配置 `dsh` 命令时，将命令前的 `dsh` 替换为前面完整的 `dsh.cmd` 路径。结果只包含本插件的服务地址、完整 `userId` 和本地最近保存的启用状态，不包含安装 key；本地状态不是实时向服务器查询。不要将输出粘贴给模型或发布到公开位置。

此命令只读官方凭据文档中的本插件记录，不创建、迁移、修改或删除凭据，不访问网络、不触发注册。尚未领取会提示 `not_enrolled`，损坏记录会安全报错。

状态命令不加载 MCP 插件。它优先通过官方 `@deepseek-ai/dsh-credentials-local` 纯解析函数解析；在 Desktop 环境下若本地链接包没有独立 `node_modules`，会自动复用 Desktop CLI 通过 `DSH_DESKTOP_NODE_EXECUTABLE` 指定的内置运行时（0.4.0 起同时适配 Windows 与 macOS Desktop 目录结构）。请从上述官方 `dsh plugin ... exec` 入口运行；普通 `node status.mjs` 在缺少官方模块与运行时入口时会安全报错。

## 私密持久化与失败处理

插件使用 `ctx.credentials.modifyRecord`，独立 namespace 为 `dafeiyu-installation/service-<完整规范化服务URL的哈希>`。官方本地 provider 对写操作跨进程加锁、重新读取并原子写入；默认凭据文件沿用 DSH 自己的受控位置，不在项目或模型工具参数中保存安装 key。

- 安装 key 是密码学随机 32 字节，不来自 MAC、邮箱、硬件号或模型 API Key。服务器保存其哈希。
- 先持久化 key，再发送注册请求。重启、并发、响应丢失或超时都复用同一个 key；损坏记录失败停止，不静默重建。
- 注册请求只发往配置的服务 origin / prefix，禁止重定向。MCP 与统计使用同一前缀。
- 禁用返回 `403`，停止连接并保留原 key 与 ID，不通过重新注册逃避禁用。
- `429` 按 `Retry-After` 保存冷却时间；本次不自动重试，冷却期间重启也不立即请求。其他连接失败同样不循环重试。
- 卸载插件不会主动删凭据。若手动删除私密记录、换服务地址或清空 DSH 数据，可能成为新安装；这不是 DeepSeek 账号身份，也不保证一人一个 ID。
- 原用户 ID、旧 Token、邮箱账号和 DeepSeek 凭据值保留。新插件只写自己的记录，不调用其他凭据的 resolve / list / unset。

## 高级配置

普通用户使用默认服务即可。维护者可在启动环境设置 `DAFEIYU_SERVICE_URL`，或在本条配置覆盖 `serviceUrl`：

```yaml
- insert:
    - id: mcp-dafeiyu
      name: dsh-dafeiyu-kb
      config:
        serviceUrl: https://livecompanion.duckdns.org/dafeiyu
        enrollmentTimeoutMs: 15000
        toolCallTimeoutMs: 30000
```

公网只允许 HTTPS；URL 不带用户名、密码、查询参数或片段。仅隔离本机测试可同时显式设置 loopback HTTP 地址与 `allowLoopbackHttp:true`。不同服务路径前缀使用不同的私密记录，不会把一个服务的安装 key 交给另一个服务。

本插件通过 HTTP 连接远程服务。`/v1/videos/search` 和 `/v1/videos/lookup` 是 REST，不是 MCP 地址；本插件自动使用服务根路径下的 `/mcp`。

## 核验范围

- **支持范围**：DSH `>=0.2.1-rc.3 <0.3.0`，Cordis `>=4.0.5 <5.0.0`，Schemastery `>=3.18.5 <4.0.0`。
- **v0.4.0 实测矩阵（2026-12-07）**：已在真实官方运行时 **`@deepseek-ai/dsh@0.2.2-rc.5`**（Cordis `4.1.0` / Schemastery `3.19.0`）与 **`@deepseek-ai/dsh@0.2.3-alpha.4`**（Cordis `4.2.0-alpha.3` / Schemastery `3.20.0-alpha.3`）上通过 `evaluatePluginCompatibility`、`readPluginMeta`（中英元数据 + 图标）、真实 `LocalCredentialProvider` + `ToolsService` + `McpClient` 端到端注册/重启复用/MCP 发现与调用/`dafeiyu_usage`/429 冷却/403 禁用/302 重定向拒绝与 `status.mjs` 只读核验。
- 官方 bundle 与 profile 机制参见 [DSH 插件打包与发布文档](https://github.com/deepseek-ai/deepseek-harness/blob/main/docs/user/develop/basic/publish.md)，MCP 机制参见 [官方 MCP client 文档](https://github.com/deepseek-ai/deepseek-harness/blob/main/packages/mcp/mcp-client/README.md)。
