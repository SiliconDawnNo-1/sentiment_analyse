<div align="center">

# 尚舆 · 受控式多-Agent 舆情研判系统

**私域 × 公域双源证据 → 五维同构章节 → 事件驱动 Host 交叉研判 → 可溯源综合报告**

`Python 3.11–3.12` · `FastAPI` · `LangGraph` · `Pydantic v2` · `MySQL` · `Milvus + BGE-M3` · `OpenAI 兼容 LLM`

</div>

---

## 项目价值

> 不追求"让大模型自主规划一切"，而是用**受控**换**可信**：让舆情研判的每一步都可复现、可审计、可交叉验证。

| 行业痛点 | 常见做法的问题 | 尚舆的做法 |
|---|---|---|
| LLM 一次性生成舆情报告 | 幻觉、结论无出处，政企审计复核不通过 | **证据先行**：每个章节必须引用 `[证据 n]`，Prompt 明文禁止编造 |
| 自主式多-Agent（AutoGPT / CrewAI） | 运行时动态规划，两次跑结果不同，流程不可复现 | **预定义 LangGraph DAG** + 固定五维章节 + 固定工具边界 |
| 单一信源以偏概全 | 只看公域或只看私域，结论片面 | **双源交叉**：私域 UGC（抖音/微博 MySQL + Milvus）与公域 PGC（网页搜索）同维度对齐后由 Host 裁决 |
| 多 Agent 黑盒协作 | 中间态难追溯，出问题无法定位 | **全链路落盘** + 分角色日志 + 结构化 `judgements.json` |

**四个关键设计取舍：**

1. **受控而非自主** —— 流程写死在 DAG 里，LLM 只在节点内做归纳、路由与裁判，不能增删/重排章节。
2. **角色权限隔离** —— Insight 只碰私域库与向量库；Media 只碰公网搜索；Host 不检索、只消费双方章节并裁决。
3. **维度级流式研判** —— 同一 `(task, section_key)` 的公私域章节齐备即触发 Host，不等五维全部完成，显著压缩端到端时延。
4. **通知与产物分离** —— 内存事件总线只做轻量通知，正文走 `var/{task_id}/{role}/` 磁盘产物，便于复盘与人工复核。

### 受控多-Agent vs 自主多-Agent

| 维度 | 受控多-Agent（尚舆） | 自主多-Agent（CrewAI / AutoGPT） |
|---|---|---|
| 流程编排 | 预定义 DAG，节点与边写死 | LLM 运行时决定下一步 |
| Agent 权限 | 角色隔离，各持所需工具 | 工具全开放 |
| 输出契约 | 五维固定章节，不得增删改序 | 自由文本 |
| 证据规则 | 逐章引用 `[证据 n]`，证据先行 | 弱约束，易幻觉 |
| 通信方式 | 事件总线（通知）+ 磁盘产物 | Agent 间自然语言对话 |
| 可审计性 | 全链路落盘 + 分角色日志 + 结构化裁决 | 中间态难复现 |

### 五维业务契约

两名研究员必须逐维度产出，缺证据也要写明缺口说明，保证 Host 能"同维度公私域对比"：

| # | section_key | 章节 |
|---|---|---|
| 1 | `background_overview` | 事件背景与概览 |
| 2 | `heat_and_spread` | 舆情热度与传播 |
| 3 | `sentiment_and_opinion` | 公众情感与观点 |
| 4 | `platform_and_group_diff` | 平台与群体差异 |
| 5 | `deep_causes_and_impact` | 深层原因与影响 |

---

## 系统架构

```
[浏览器 front/ Vue 3 + Vite]
        │ HTTP / SSE
[Web 接入层 app/]  FastAPI 薄路由 + Service + 依赖注入 + 全局异常
        │
[核心引擎层 engines/]
  contracts/    契约：章节定义 / 证据对象 / 裁决 / 配置 Settings / 角色枚举
  common/       公共底座：事件总线 / LLM 客户端 / 重试 / 日志 / 落盘
  orchestration/ 异步调度与切面（ResearchAgentOrchestrator）
  insight_agent/ 私域研究员（7 节点 LangGraph：召回 → 重排 → 路由 → 准备 → 逐章写作 → 汇总）
  media_agent/   公域研究员（5 节点 LangGraph：检索规划 → 章内并发搜索 → 合并去重 → 逐章写作）
  host_agent/    主持人裁判（事件监听 + 章节配对 + 4 节点裁决图 + 讨论事件）
  report_engine/ 报告引擎（整合三份落盘产物 → Markdown + HTML）
  prompts/       全部 Prompt 模板
        │
[数据层] MySQL（抖音/微博四表） · Milvus（BGE-M3 dense+sparse） · 网页搜索 API · 进程内事件总线
[产物层] var/{task_id}/{insight,media,host,report}/ + var/logs/{insight,media}.log
```

| 角色 | 职责 | 数据边界 |
|---|---|---|
| **insight** 私域研究员 | 关键词召回（jieba 扩词）+ Milvus 混合召回 → 合并重排 → 证据按维路由 → 逐章生成五维 | 只读 MySQL / Milvus，不访问公网 |
| **media** 公域研究员 | 按维度规划搜索策略 → 章内并发搜索 → 去重合并 → 逐章生成五维 | 只调公网搜索，不读私域库 |
| **host** 主持人裁判 | 监听 `SECTION_READY`、同维度配对、结构化裁决、发讨论消息 | 不检索、不写章节 |
| **report** 报告引擎 | 读 `insight/report.md` + `media/report.md` + `host/judgements.json` 整合成文 | 不是 Agent，不二次推理改结论 |

---

## 当前进度

| 模块 | 状态 |
|---|---|
| 标准 Web 层（FastAPI 装配、全局异常映射 400/404/409/500、`Depends` 单例） | ✅ 已落地 |
| 配置管理接口（白名单查询、`.env` 热更新、密钥脱敏、缓存重载） | ✅ 已落地 |
| Settings 全局配置模型 / loguru 分角色日志 | ✅ 已落地 |
| 本地 Milvus 独立 docker-compose 栈 + `.env.example` 模板 | ✅ 已落地 |
| 公共底座：`LLMClient`（文本 / 结构化输出）、`@with_retry` 指数退避、`save_report` 落盘、任务管理器 | ✅ 已落地 |
| 契约层：角色元数据 `ROLE_INFOS` / 证据契约 `EvidenceDocument` / 五维章节契约 `SECTION_DEFINITIONS` | ✅ 已落地 |
| 图运行时底座：`ResearchGraphState` 泛型状态、`ResearchNode` / `ResearchRunContext`、章节游标条件路由 | ✅ 已落地 |
| 研究任务链路：`POST/GET /api/research` → 后台异步调度双 Agent | ✅ 骨架已落地 |
| insight 私域检索数据层：四表关键词召回、Milvus dense+sparse 混合检索、BGE-M3 编码、离线全量同步 | ✅ 数据层已落地 |
| insight 检索服务：MySQL 多词召回 + Milvus 向量召回合并为 `EvidenceRecord` | ✅ 已落地 |
| InsightAgent 七节点 LangGraph 图接线 + 章节摘要 Prompt（`engines/prompts/insight.py`） | ✅ 骨架已落地 |
| insight 七节点业务实现：召回 / 去重合并重排 / 语义或规则路由 / 章节准备 / 逐章摘要 / 报告汇总 / 落盘 | ✅ 已落地 |
| media 五节点业务实现：LLM 检索规划 → 三策略搜索 → 章内并发合并去重 → 逐章摘要 → 报告汇总落盘（`MediaRetrievalService` 转换） | ✅ 已落地 |
| Prompt 模板：`prompts/insight.py`、`media.py`、`shared.py`、`host.py`、`report.py`；路由小模型 `embedder_small` | ✅ 已落地 |
| 事件总线：`EventType` 五类事件、同步 Pub/Sub、回调异常隔离 | ✅ 已落地 |
| HostAgent 裁判：`SECTION_READY` 监听 → `SectionPairStore` 同维配对 → 四节点裁决 → `judgements.json` 落盘 → 讨论消息流 | ✅ 已落地 |
| 生命周期管理：FastAPI lifespan 启停 Host 订阅/监听器/讨论 buffer；`GET /api/host/discussion` 讨论区接口 | ✅ 已落地 |
| report_engine 综合报告生成与 HTML 渲染（`report_router`、`/api/report/*`） | 🚧 规划中 |
| SSE 进度推送（`/api/events/stream`）/ 前端 / 爬虫数据接入 | 🚧 规划中 |

---

## 快速开始

```bash
# 1. 安装依赖（uv）
uv sync

# 2. 准备环境变量
cp .env.example .env      # 填写各引擎 API Key 等

# 3. 启动本地 Milvus 栈（etcd + MinIO + Milvus + Attu）
docker compose up -d      # Attu: http://localhost:8000，Milvus: localhost:19530

# 4. 启动服务
uv run uvicorn app.app:app --reload --port 5000
# OpenAPI 文档: http://localhost:5000/docs

# 5. （可选）离线全量同步：MySQL 四表 → BGE-M3 向量化 → Milvus
uv run python -m engines.insight_agent.repositories.sync.synchronizer
```

> 向量检索默认关闭（`INSIGHT_VECTOR_ENABLED=False`），需先完成第 5 步全量同步再开启。

> 本地环境注意：LLM 统一走 OpenAI 兼容网关（默认 opencode Go），chat 请求需带 `x-opencode-session` 请求头；详见 `.env.example` 注释。

### 已上线接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/config` | 读取白名单配置，`*_API_KEY` 仅返回 `****` + 末 4 位 |
| POST | `/api/config` | 白名单内 key 写入 `.env` 并重载内存配置；非法 key 直接拒绝 |
| POST | `/api/research` | 提交研究主题 `{"query": "..."}`，创建任务并立即返回 `task_id`，后台异步调度 insight/media |
| GET | `/api/research?task_id=...` | 读取该任务 `var/{task_id}/{insight,media}/report.md` 产物 |
| GET | `/api/host/discussion?task_id=...` | 读取该任务讨论区发言记录（来自内存 `DiscussionBuffer`，进程重启丢失） |

> insight / media 双研究员与 Host 裁判链路均已落地；报告引擎（综合报告生成 / HTML 渲染）与 SSE 进度推送仍在规划中。

### 规划接口

`GET /api/events/stream` (SSE) · `GET /api/report/status` · `POST /api/report/generate` · `GET /api/report/result/{generation_id}` · `GET /api/report/download/{generation_id}/{file_type}`

---

## 目录结构

```
sentiment_analyse/
├── app/                    # Web 接入层
│   ├── app.py              # FastAPI 装配入口 + lifespan
│   ├── dependencies.py     # 依赖注入单例
│   ├── exceptions/         # 全局异常处理器
│   ├── routers/rest/       # REST 路由（config_router、research_router、host_router）
│   ├── schemas/            # Pydantic 出入参契约
│   └── services/           # 业务服务（config_service、research_service、lifecycle/）
├── engines/                # 核心引擎层
│   ├── contracts/          # Settings、角色元数据、证据契约、五维章节契约、图状态、裁决模型 judgement
│   ├── common/             # LLM 客户端、重试、日志、事件总线 events、落盘、任务管理器、图运行时与公共报告节点
│   ├── prompts/            # Prompt 模板（insight / media / shared / host / report）
│   ├── orchestration/      # 异步调度与切面（agent_orchestrator）
│   ├── insight_agent/      # 私域研究员
│   │   ├── agent.py        # Agent 入口：构建图并执行
│   │   ├── graph.py        # 七节点 LangGraph 图（召回→重排→路由→准备→摘要循环→汇总→落盘）
│   │   ├── state.py        # InsightState 状态定义
│   │   ├── nodes/          # 七节点业务实现
│   │   ├── repositories/   # MySQL 关键词召回、Milvus 向量检索、离线同步（sync/）
│   │   └── tools/          # 连接管理、SQL、行映射、证据容器、向量编码（BGE-M3 / embedder_small）、检索服务
│   ├── media_agent/        # 公域研究员
│   │   ├── graph.py / state.py / agent.py
│   │   ├── nodes/          # SearchPlanningNode → SearchNode → SectionSummaryNode
│   │   ├── search_plan_schema.py
│   │   └── web_search/     # base / factory / Anspire client / retrieval_service / search_results
│   ├── host_agent/         # 主持人裁判
│   │   ├── section_ready_listener.py   # SECTION_READY 监听与队列消费
│   │   ├── section_pair_store.py       # 同维公私域配对
│   │   ├── section_judge.py / nodes.py / graph.py / state.py / models.py
│   │   ├── discussion_events.py        # 讨论事件构造
│   │   └── discuss_buffer.py / host_service.py
│   └── report_engine/      # 报告引擎（规划）
├── front/                  # 前端（Vue 3 + Vite，规划）
├── docs/                   # 接口文档 / Spec / 架构决策记录
├── var/                    # 运行时产物与日志（gitignored）
├── docker-compose.yml      # 本地 Milvus 独立栈
├── pyproject.toml          # 依赖与工具配置
└── .env.example            # 环境变量模板
```

---

## 工程门禁（AI Coding Gates）

本项目以 [ai-coding-gates](https://github.com/SiliconDawnNo-1/home_repo/tree/master/workflow/ai-coding-gates)（Python 后端 AI Coding 门禁 kit）作为工程规范，仅引用链接、不复制 kit 文件。其三条不变量：

1. **规则只存项目 `pyproject.toml`**（真源 `rules.snippet.toml`）
2. **验证只有一个入口 `verify.sh`**——各 harness 的 Stop hook、git pre-commit、CI 调同一个入口
3. **每条门禁都被 `selftest.sh` 用「故意违规」测过**，没被测过的规则不算存在

门禁覆盖：banned-api、import-linter 分层契约、pyright、ruff lint/format、pytest-socket 禁网、请求契约测试。接入方式见 kit README（三步）；当前项目尚未接入。

---

## 文档

- [配置模块接口实现](docs/Interface/配置模块接口实现.md) —— 配置读写接口需求、约束与 Schema 说明
- 系统流转图谱（外部 HTML）—— 六层架构、N0→N9 任务时间轴、Host 事件消费与评审细节

## 技术亮点速览

- **模型接入**：`LLMClient.from_role` 按角色读独立模型配置；结构化输出走 `function_calling`，Kimi/Moonshot 自动关闭 thinking；`@with_retry` 指数退避，4xx（除 429）不重试
- **混合检索**：MySQL 四表 `UNION ALL` 关键词召回 × Milvus BGE-M3 dense + sparse 召回，RRF 融合；按 `doc_id` 去重合并后重排 `0.6×(0.5·db + 0.5·vector) + 0.4×归一化热度`
- **证据路由**：`INSIGHT_SEMANTIC_ROUTING_ENABLED` 开启时按小节语义相似度 argmax 路由，否则按关键词规则兜底；每章按重排分排序截取前 20 条证据
- **证据契约**：`EvidenceDocument`（不变本体）与 `RetrievalMeta`（可变召回元信息）分离，`doc_id = platform:table:pk`
- **Host 判定机制**：维度级配对（同 `(task, section_key)` 公域+私域齐备即触发，不等五维跑完）；结构化 `SectionJudgement`（aligned_points / conflicts / evidence_review / host_judgement）；`section_key` 强制覆盖、`mark_judged` 只在合法裁决后更新；全部裁决落盘 `judgements.json`
- **公域检索**：LLM 规划三策略 `SearchTool`（comprehensive / source / realtime），Anspire 适配；章内多 query 并发 + `zip_longest` 平衡合并 + `doc_id` 去重；网页正文哈希生成稳定 `mysql_primary_key`
- **通知-拉取模式**：事件总线只传轻量事件并做异常隔离，正文走磁盘产物；讨论区由内存 buffer 支撑、重启丢失
- **工程底座**：薄路由 + Service + `Annotated` 依赖注入、全局异常语义化映射、配置白名单与密钥脱敏、loguru 按角色分流日志
