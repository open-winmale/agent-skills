---
name: wm-company-card
display_name: "WinMale 公司一页纸"
version: 1.6.2
description: 公司一页纸画像：行情、估值（含历史分位口径见 wm-data 指标）、成长、质量、股东结构，可按模块裁剪，也支持批量多票对比。数据来自赢麻了开放平台（公开数据整理，页面和 API 同一套数）。Use when: 「帮我摸底/概览某家公司」「对比这几只股票」「只要行情和估值模块」。
---

# 公司卡片

公司摸底的 **L1 一站式入口**（行情 + 基本面一页纸）。  
深度研读 / 生意全貌备忘 / 行业格局 → **不要停在本卡**，见下方「下一步」。

## 何时使用

- **一站式全景摸底 (One-Shot Insight Pack)**：「这家公司怎么样 / 一页纸 / 摸底 / 简单看下 / 初印象 / 靠不靠谱 / 概况」→ **省略 include / 空 / `default`**（= 一站式全模块，含行情+K线+身份+估值+成长+质量+股东）
  - ⚠️ **强硬约束**：遇到全景摸底意图，**必须**一次性获取全模块，**禁止**拆分成“先调行情，再调估值，再调财务”的多轮 HTTP 请求！
- 「现在多少钱 / 今天涨跌」→ `include=quote` 或 `quote,kline`
- 「看看走势 / 过往交易 / K线」→ 贴返回的 `company.kline` markdown；或只 `POST /v1/deeplinks/resolve`（不必跑全卡）
- 只要部分模块 → 显式传 csv（如 `valuation,growth`）；`full`/`all` 与 default 相同
- **这家公司挂了哪些海关商品 / 期货 / 宏观专栏 / 转债** → `include=links`（可与 `quote` 并列：`quote,links`）。默认全景包不含。只对返回里 role=primary 的项再取数：海关序列 `wm-data` `action=customs`，宏观与期货行情 `action=macro`，转债条款 `wm-cbond` `mode=stock`。转债这里只有代码和名称
- **多只一起看**：`args.symbols`（≤50）—— **严格禁止循环单跑**，多票必须一次 `symbols` 批量下发。
  - **跨市场批量**（CN+HK+US 混装）：`skills/run` **自动按市场分 ExprEngine 再合并 `items`**（抹平 AT 跨市场行情/市值错乱）。响应可带 `markets_partitioned` / `cross_market_merged`。
  - 仍建议同市场一批更省 EC；其它未列入宿主分市场清单的技能若混市场异常，请**分市场各调一次**。

## 何时不要用 (When NOT to use)

- **全市场条件选股 / 筛选** → 使用 `wm-screen-index`（不要用本卡拉多票手工过滤）
- **深挖主营结构与基础事实** → `wm-operating-segments` / `wm-statements`
- **行业全成分 / 同行比价** → `wm-industry-members`
- **平台分析脚本树** → `wm-script（action=find）`

## 返回要点（给助手）

**寻址（HTTP 根，双读）：**
- 推荐：`data.card.*` / `data.freshness` / `data.deeplinks`（信封扁平后业务键在 `data`）
- 兼容：`data.result.card.*`（旧路径仍可用）

默认 / 全量路径字段在 **`card`** 内：

| 字段 | HTTP 路径（推荐） | 用途 |
|------|-------------------|------|
| `industry_l1` / `l2` / `l3` | `data.card.industry_l3` | 申万行业键，如 `industry.S340501` |
| `industry` | `data.card.industry` | 兼容字段（可能同 l3） |
| `total_shares` / `total_shares_yi` | `data.card.total_shares` | 总股本（股 / 亿股）；回购占比、注销比例直接用 |
| `total_shares_basis` | `data.card.total_shares_basis` | `ordinary` 普通股 / `ads` 美股 ADS / 空=无源 |
| `ads_ratio` | `data.card.ads_ratio` | 1 ADS = N 股普通股；仅 ADS 标的有值 |
| `ordinary_shares` / `ordinary_shares_yi` | `data.card.ordinary_shares` | 折算后的普通股数（ADS 标的 = total_shares × ads_ratio） |
| `pe_ttm` 等 | `data.card.pe_ttm` | 估值/行情 |

**单位口径（必须照此写）：**
- `total_shares`：**股**；`total_shares_yi`：**亿股**。港股 `total_shares` 与 `mv/close` 一致。
- **ADR/ADS**：`total_shares_basis=ads` 时，`total_shares` 是 **ADS 数**，是 `mv` 与每 ADS 指标（EPS/PE 等）的分母；`ads_ratio` 是 1 ADS 对应的普通股数，`ordinary_shares = total_shares × ads_ratio`。例：BABA `ads_ratio=8`，`total_shares≈24.88 亿 ADS`，`ordinary_shares≈199.02 亿普通股`。**不要把 `ordinary_shares` 直接当每 ADS 指标的分母**，也不要把 `total_shares` 当普通股数。
- `AAPL` 这类没有 ADS 的美股：`total_shares_basis=ordinary`，`ads_ratio=null`，`ordinary_shares=total_shares`。
- `mv_free`：港股/美股可能为 `0` 或 `null`（无自由流通口径）；不要拿它反推流通股本。
- `percent`：当日涨跌幅的**小数比率**，`-0.020145` = **-2.01%**，不是 -0.02%。
- `chg_5d` / `chg_20d` / `chg_90d`：区间涨跌幅的小数比率，`0.0652` = 6.52%。
- `pct_pe_3y` / `pct_pb_3y`：0–1 分位，`0.663` = 66.3%。
- `amount` / `mv`：元（港股为港元）；不要自行改成亿元而不写换算。

**股本历史**：公司卡只给当前 `total_shares`。需要逐次股本变动（期权行权、回购注销、送转）用 `wm-shareholder-structure` `include=capital` + `capital_history=N`（1..1000）；`capital.series[]` 每项含 `end_date` / `total_shares_yi` / `float_shares_yi` / `change_reason`。

**比同行 / 拉竞争名单时**：取 `data.card.industry_l3`（或最细一层）→ 传给 `wm-industry-members.industry_code`。

## 下一步（必读，勿只停本卡）

| 用户意图 | 下一步 |
|----------|--------|
| 生意全貌 / 靠什么赚钱 | `wm-company-card` / `wm-operating-segments` / **个股核对专家** |
| 读财务分析 / 进一步研读 / 值不值得继续看 | **公司深读专家**（`wm-script（action=find）`→`wm-script（action=run）`） |
| 竞争对象 / 同业名单与估值中枢 | `industry_l3` → `wm-industry-members` |
| 行业阶段 / 天花板 / 竞争格局叙事 | **金融分析师**（配件 members + nav `theme=peer`）；**禁止外搜新闻当证据**；系统无 TAM 数据则如实说 |

对用户关键数字：标注来源技能 + **原样**贴返回的 `deeplinks[].markdown`（单票含 `company.card` + **`company.kline`（交易/K线）** + `analysis`；批量含 `company.compare`，逐票链在 `deeplinks_by_symbol` 或改调 `POST /v1/deeplinks/resolve`）；指标首次写中文+英文+代号（见管家 `output-hygiene`）。禁止手搓 `panel=` / `vs=`。

纯看 K 线 / 过往交易、不要全卡数据时：`POST /v1/deeplinks/resolve`，`items: [{ "id": "company.kline", "params": { "code": "600519" } }, …]`。

## 何时不要用

- 深挖主营结构与基础事实 → `wm-operating-segments` / `wm-statements`
- 行业全成分 → `wm-industry-members`
- 平台分析脚本树 → `wm-script（action=find）`

## 调用

```bash
bash .cursor/skills/wm-skillhub/scripts/wm.sh run wm-company-card \
  '{"include":"default"}' --symbol 600519 --result
```

轻量行情：`--symbol` + `'{"include":["quote"]}'`。

**禁止** Agent 手搓 `curl` / 裸 `POST`；等价 HTTP 合同由包装脚本发出，业务在 `args`。

```bash
# 多票轻量行情（一次 symbols，勿循环单跑）
bash .cursor/skills/wm-skillhub/scripts/wm.sh run wm-company-card \
  '{"symbols":["600519","000858"],"include":"quote,kline"}' --result
```

| include | 含义 |
|---------|------|
| 省略 / `""` / `default` / `full` / `all` | **全模块**（quote+kline+identity+valuation+growth+quality+shareholder），不含 links |
| `links` | 海关商品、期货、宏观专栏、转债代码与名称。序列和条款另走 wm-data / wm-cbond |
| `quote` | 现价量额市值 |
| `quote,kline` | 再加均线与区间涨跌 |
| `valuation,growth` 等 csv | 显式裁剪 |

模块：`quote` `kline` `identity` `valuation` `growth` `quality` `shareholder` `links`。`links` 不进默认全景。

## 数据有效时间（`freshness`）

返回顶层与 `card.freshness`（同形）。HTTP：`data.freshness` 与 `data.card.freshness`（兼容 `data.result.*`）。

| 字段 | 含义 |
|------|------|
| `quote_date` / `quote_sas` | 现价·PE 等价格侧锚定的交易日（`$KLINE_DATE_LAST`） |
| `report_sas` | 成长/质量/估值报表侧最新期（`$SAS_LAST`） |

`quote_date` 在有行情/估值时**始终**返回（不要求 `include` 含 kline）。`kline_date` 与 `quote_date` 同值（兼容旧字段）。

`include` 含 `shareholder` 时另有域内日期（与 `report_sas` 不同期）：`free_holder_date`、`executive_hold_date`、`inst_report_date`、`northbound_asof_date` 等；`control_asof`=`MAX_DATE`（数据截至），`tags_synced_at`=equity-tags 平台同步时刻。停牌时可选 `suspend_start_date`。

## 估值缺数

`pe_ttm` / `pb_ttm` / `ps_ttm` 在分母缺失时返回 **null**，并带 `valuation_status`（`ok` / `missing_income` / `missing_shares` / `missing_revenue` 及其组合）与 `valuation_missing`。看到 null 就说「缺数」并指出缺哪张表，**不要**说成 PE=0。

## 禁止

- 新接入再装 `wm-quote-snapshot`（请用本技能）
- 多票循环 run；应一次 `symbols`
- 用本卡冒充实业「研读备忘」或「行业格局」长文（须交 Role / members）
- **把指数当股票**：勿传 `399001`/`399006`/`000300`/`000688.INDEX`/`上证指数`/`index.hs300` 等；指数 → `wm-index-members`。**注意**：裸码 `000001` 在本卡是**平安银行**（个股），不是上证指数；要上证请用「上证」/ `shzs` + `wm-index-members`
