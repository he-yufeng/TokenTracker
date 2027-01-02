<div align="center">

<img src="docs/banner.png" alt="TokenTracker — 看清你的 LLM 账单" width="100%">

每次 API 调用自动记录。每分钱清晰可查。零配置。

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![CI](https://github.com/he-yufeng/TokenTracker/actions/workflows/ci.yml/badge.svg)](https://github.com/he-yufeng/TokenTracker/actions)

**[English](README.md) · [中文](README_CN.md)** &nbsp;·&nbsp; [快速上手](#快速上手) · [用法](#用法)

</div>

<p align="center"><img src="docs/demo.png" alt="tokentracker dashboard" width="620"></p>

---

## 痛点

你在用 LLM 做开发，但不知道到底花了多少钱。月底 OpenAI 账单到了，比预期贵了 3 倍。你完全不知道是哪个功能、哪个模型、还是哪段 prompt 在烧钱。

现有方案要么是重量级平台（AgentOps、LangSmith），需要大改代码接入 SDK；要么只支持特定框架（LangChain、CrewAI）。

**TokenTracker** 的思路不一样：改一行 import，所有 API 调用自动追踪。不需要学新 SDK，不需要注册账号，不绑定任何框架。

## 快速上手

### 1. 安装

```bash
pip install tokentracker
```

### 2. 改一行 import

```diff
- from openai import OpenAI
+ from tokentracker import OpenAI
```

搞定。代码行为完全不变，但每次调用都会自动记录到本地 SQLite。
请求默认使用 120 秒超时，避免卡住的端点让进程无限等待；需要修改时向 `OpenAI` 传入 `timeout=`。模型返回的越界或负数 token 计数会在写入前收敛，避免存储失败。

### 3. 看账单

```bash
tokentracker dashboard
```

```
╭──────────── TokenTracker — 最近 30 天 ──────────────╮
│ 总花费: $12.4832                                    
│ API 调用: 1,847 次                                  
│ Token: 2,391,205 (输入 1,843,901 / 输出 547,304)    
│ 平均延迟: 1,203ms                                    
│ 使用模型: 4 个                                       
╰────────────────────────────────────────────────────╯

         各模型开销
┌─────────────────┬───────┬───────────┬──────────┬─────────┐
│ 模型             │ 调用  │    Token  │   花费    │ 延迟     │
├─────────────────┼───────┼───────────┼──────────┼─────────┤
│ gpt-4o          │   312 │   892,104 │  $8.4210 │ 2,103ms │
│ claude-sonnet-4 │   201 │   634,882 │  $3.2015 │ 1,544ms │
│ gpt-4o-mini     │ 1,102 │   798,442 │  $0.7193 │   412ms │
│ deepseek-chat   │   232 │    65,777 │  $0.1414 │   891ms │
└─────────────────┴───────┴───────────┴──────────┴─────────┘
```

如果想看钱到底花在 chat、embeddings 还是其他 API endpoint 上：

```bash
tokentracker endpoints
```

## 为什么用 TokenTracker？

| 特性 | TokenTracker | AgentOps | LangSmith | 手动打 log |
|------|:---:|:---:|:---:|:---:|
| 一行代码接入 | 是 | 否 | 否 | 否 |
| 不需要注册 | 是 | 否 | 否 | 是 |
| 数据留在本地 | 是 | 否 | 否 | 是 |
| 任何框架都能用 | 是 | 部分 | 否 | 是 |
| 自动算费用 | 是 | 是 | 是 | 否 |
| 终端仪表盘 | 是 | 否 | 否 | 否 |
| 永远免费 | 是 | 有限 | 有限 | 是 |

**TokenTracker 适合那些只想知道 LLM 花了多少钱、但不想接入一个平台的开发者。** 如果你需要团队协作、企业仪表盘，用 AgentOps 或 LangSmith。如果你只想看自己的钱花在哪了，用 TokenTracker。

## 用法

### Drop-in 客户端（同步 & 异步）

```python
# 同步
from tokentracker import OpenAI
client = OpenAI()
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "你好"}]
)
# 自动记录: 模型、token 数、费用、延迟

# 异步
from tokentracker import AsyncOpenAI
client = AsyncOpenAI()
response = await client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "你好"}]
)
```

### 兼容 OpenRouter、Azure、Ollama — 任何 OpenAI 兼容接口

```python
from tokentracker import OpenAI

# OpenRouter（一个 key 用所有模型）
client = OpenAI(api_key="<OPENROUTER_API_KEY>", base_url="https://openrouter.ai/api/v1")

# Azure OpenAI
client = OpenAI(api_key="...", base_url="https://your-resource.openai.azure.com/")

# Ollama（本地模型）
client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")
```

### CLI 命令

```bash
# 仪表盘
tokentracker dashboard
tokentracker dashboard --days 7

# 最近的调用
tokentracker recent
tokentracker recent -n 50

# 导出数据（含 endpoint 和 tag 列，便于在表格/BI 里按维度切分）
tokentracker export --format json > usage.json
tokentracker export --format csv > usage.csv

# 最近 7 天超过 $20 时让 CI 失败
tokentracker budget --days 7 --limit 20

# 脚本里用 JSON 输出
tokentracker budget --limit 100 --json

# 命名预算的 CI 门禁：超支即败，加 --fail-on warn 提前到逼近上限就败
tokentracker budgets check --fail-on warn

# 单独限制昂贵模型或某类 API endpoint
tokentracker budget --days 7 --limit 10 --model gpt-4o
tokentracker budget --days 7 --limit 2 --endpoint embeddings --json

# 把最近 7 天的日均花费投影到未来 30 天
tokentracker forecast --days 7 --forecast-days 30
tokentracker forecast --model gpt-4o --endpoint chat.completions --json

# 找出花费异常、费用集中、以及可以换便宜模型的地方
tokentracker insights
tokentracker insights --days 14 --json

# 把你实际的 token 用量拿到别的模型和厂商上重新算一遍价
tokentracker compare
tokentracker compare --endpoint chat.completions -c gpt-4o-mini -c claude-sonnet-4-6 --json

# 生成一份独立的 HTML 报告（浏览器打开、发邮件、或当 CI 产物存档）
tokentracker report
tokentracker report --days 7 --output usage.html
```

作用域预算和预测按模型名与 endpoint 精确匹配，可以单独观察异常工作负载，而不是让它被总账单掩盖。预测采用简单的日均 run-rate 投影，不冒充统计预测模型。

`insights` 读的是同一份数据，只把值得动手的地方挑出来：花费明显高于近期基线的日子（用修正 z-score 标记，对尖峰本身不敏感）、是否有某个模型或 endpoint 吃掉了大部分账单、以及哪个贵模型在干一份你日志里已有的便宜模型就能干的活。换便宜模型的建议会拿这些小调用按你实际在用的最便宜模型重新计价，所以省下来的钱是基于你自己的定价算出来的，不是拍脑袋。

`compare` 看的是整体：它把作用域内调用的输入/输出 token 加起来，再用定价表里每个模型给这同一份工作量重新算一遍价，从便宜到贵排好，并附上和你实际花费的差额。`insights` 只在你已经用着的模型里挪小调用，`compare` 回答的是更大的问题——“这批流量整个换到另一家厂商会是多少钱？”。chat 和 embedding 的 token 是合在一起算的，所以两类负载不该混算时记得加 `--endpoint`，想只比几个模型就用 `-c/--candidate`。

`report` 把 `dashboard` 在终端里打印的同一份内容——总览、按模型花费、每日花费、按 endpoint 花费——写成一个独立的 HTML 文件。它自带 CSS、用纯 `<div>` 条形图画图，不引入任何脚本、字体或图片，所以这个文件完全离线就能打开，发邮件或当 CI 产物存档都没问题。数字全部用你自己的定价表在本地算出。

### Python 查询接口

```python
from tokentracker import cost_by_day, cost_by_model, insights, recent, spend_forecast, summary

# 总览
s = summary(days=30)
print(f"总花费: ${s['total_cost_usd']:.2f}")
print(f"总调用: {s['total_calls']}")

# 可执行的发现（异常、费用集中、省钱建议）
for sg in insights(days=30)["suggestions"]:
    print(sg["message"])

# 按模型拆分
for m in cost_by_model(days=7):
    print(f"  {m['model']}: ${m['total_cost']:.4f} ({m['calls']} 次)")

# 按天拆分
for d in cost_by_day(days=7):
    print(f"  {d['date']}: ${d['cost']:.4f}")
```

## 工作原理

TokenTracker 包装了 `openai.OpenAI` 客户端类。当你调用 `client.chat.completions.create()` 时，它：

1. 把调用原样传给真正的 OpenAI 客户端（不做任何修改）
2. 拿到响应后，从 `response.usage` 里提取 token 数量
3. 根据模型的单价表计算出费用（美元）
4. 把所有信息写入本地 SQLite（`~/.tokentracker/usage.db`）
5. 原样返回响应

没有代理，没有中间件，没有网络开销。就是一层薄薄的包装记录发生了什么。

## 支持的模型

TokenTracker 内置了 30+ 主流模型的定价，覆盖 OpenAI、Anthropic、Google、DeepSeek、Meta 等。查询价格前会归一化常见 provider 前缀、OpenRouter 路由前缀、日期后缀和 variant 后缀，所以 `openrouter/openai/gpt-4o-2024-08-06` 仍会按 `gpt-4o` 计价。如果你用的模型不在表里，调用仍然会被记录——只是费用栏会显示 "—" 而不是金额。

完整定价表见 [`tokentracker/pricing.py`](tokentracker/pricing.py)。欢迎提 PR 添加新模型。

## 配置

| 环境变量 | 默认值 | 说明 |
|---|---|---|
| `TOKENTRACKER_DB` | `~/.tokentracker/usage.db` | SQLite 数据库路径 |

就这一个配置项。其他全自动。

## 数据存储

所有数据存在本地 SQLite，不会发送到任何外部服务。你可以直接用 SQLite 工具查询：

```bash
sqlite3 ~/.tokentracker/usage.db "SELECT model, SUM(cost_usd) FROM calls GROUP BY model"
```

## 常见问题

**会拖慢 API 调用吗？**
不会。每次调用额外增加约 0.1ms（写一行 SQLite），而实际 API 调用本身需要 500-5000ms，追踪开销可以忽略不计。

**支持流式响应吗？**
token 数量从最终响应对象中提取。流式响应的自动追踪支持在 roadmap 中。

**能用在生产环境吗？**
可以。TokenTracker 使用线程安全的 SQLite 写入，开销极小。

**我的模型不在定价表里怎么办？**
调用仍然会完整记录（token 数、延迟等），只是费用字段为空。你可以在 `tokentracker/pricing.py` 里加上你的模型定价。

**可以追踪多个应用的费用吗？**
可以。默认所有应用写同一个数据库。需要分开的话，用 `TOKENTRACKER_DB` 环境变量给每个应用指定不同的数据库路径。

## 路线图

**已完成**：流式响应追踪（从流式分块里统计 token）、CLI 预算检查（日/月花费阈值）、Embeddings API 追踪、智能路由建议（标出可以用更便宜模型的请求）、独立 HTML 报告（`tokentracker report`）。

**规划中**：

- **费用告警**：当花费越过预算阈值时发桌面 / 邮件 / Slack 通知，让超支当场提醒你，而不是等下个月看报告才发现。
- **图片 / 音频 API 追踪**：把同样的逐次调用计费扩展到图片和音频端点，这是当前定价表还没覆盖的部分。
- **OpenTelemetry 导出**：把用量作为 OTel span 发出，让 token 成本和其余链路追踪落到同一套看板里。

## 贡献

欢迎贡献，特别是：
- 添加新模型定价
- 支持更多 API 端点（embeddings、images、audio）
- 改进 CLI 仪表盘

## 相关项目

TokenTracker 是我做的 LLM-ops 工具之一，下面几个跟它搭着用很顺：

- **[CoreCoder](https://github.com/he-yufeng/CoreCoder)** — 想搞懂一个 coding agent 到底怎么运作？把整套约 1000 行引擎从头读到尾，而不是当黑箱。
- **[RepoWiki](https://github.com/he-yufeng/RepoWiki)** — 被丢进一个陌生代码库？它给你一份带「从哪读起」路径的 wiki，一个可自托管的 DeepWiki 替代。
- **[BatchLLM](https://github.com/he-yufeng/BatchLLM)** — 把 LLM 跑在成千上万行数据上而不丢进度：异步、可断点续跑。
- **[FlightBox](https://github.com/he-yufeng/FlightBox)** — 让不确定的 LLM 调用变得可复现：录一次，在测试里回放和比对。

## 许可证

[MIT](LICENSE)

---

<div align="center">

**如果 TokenTracker 帮你看清了 LLM 账单，给个 star！**

[报告问题](https://github.com/he-yufeng/TokenTracker/issues) · [功能建议](https://github.com/he-yufeng/TokenTracker/issues)

</div>
