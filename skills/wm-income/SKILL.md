---
name: wm-income
display_name: "收息佬 Dividend Income"
version: 1.0.2
description: 收息流投研闭环（A股）：全市场股息排行（四维评分+档位+股息分排序，行业/档位/息率过滤）、单票收息诊断（评分逐项解释+静态收益下限双腿复原+10年分红史+逐笔分红方案）、分红日历（按日期窗查全市场分红事件：公告/登记/除息/到账）、N年持有收益拆解（总收益=价格贡献+股息贡献，后复权差值口径）。执行依赖 WinMale 开放平台凭证（open.winmale.com 免费注册），须先安装 wm-skillhub 管家技能。Use when the user asks: 哪些股票适合收息、高股息排行、股息可持续性诊断、分红除息日历、持有多年总收益中股息贡献拆解。
---

# 收息佬（收息流闭环）

**一个场景**：以「收息」为目标的发现 → 研判 → 跟踪 → 验证。
**不是**单票分红质量快照：`wm-dividend-quality`。**不是**红利指数/定投：`wm-index`。

## 何时使用

- 「现在**哪些股票适合收息** / 高股息**排行** / 帮我筛一批能拿息的」→ `action=rating`
- 「这只票**股息可持续吗** / 分红历史 / 为什么评这个档」→ `action=diagnose`
- 「最近/下个月**谁分红** / 除息日历」→ `action=calendar`
- 「拿这只票 **10 年总收益**多少 / 股息贡献 vs 价格贡献」→ `action=decomp`

## 何时不要用

- 单票股息率/分红质量快照、symbols 批量体检 → `wm-dividend-quality`
- 红利**指数**估值/定投回测 → `wm-index`
- 自定义条件选股（股息+估值组合条件）→ `wm-screen-index`
- 港股/美股收息面 → 如实告知 v1 仅 A 股（排行/诊断/日历/拆解四 action 全部 CN-only）

## 调用

```bash
RUN="bash .cursor/skills/wm-skillhub/scripts/wm.sh run"

$RUN wm-income '{"action":"rating"}' --result
$RUN wm-income '{"action":"rating","grade":"strong","top_n":30}' --result
$RUN wm-income '{"action":"rating","industry":"银行"}' --result
$RUN wm-income '{"action":"diagnose"}' --symbol 600519 --result
$RUN wm-income '{"action":"calendar","cal_from":"2026-11-01","cal_to":"2026-11-30"}' --result
$RUN wm-income '{"action":"decomp","years":10}' --symbol 600900 --result
$RUN wm-income '{"action":"decomp","symbols":["600900","601088"]}' --result
$RUN wm-income '{"action":"help"}' --result
```

| 参数 | 说明 |
|------|------|
| `action` | `help` / `rating`（默认）/ `diagnose` / `calendar` / `decomp` |
| `top_n` | rating 返回条数，默认 20，上限 100（全市场 ~2.5k 行不会整表下发） |
| `grade` | `strong`/`good`/`watch`/`avoid` 档位过滤 |
| `industry` | 申万一级行业名或 `industry.SXX`；facets_industries 可先看全集（宿主会归一此参数名，被改写时门面自动回读原始值） |
| `industry_code` | industry 别名（不经宿主归一，推荐批量场景用） |
| `min_yield` | TTM 股息率下限（小数 0.04=4%） |
| `gates` | 资格门开关（默认 true）；false 连未过门行一起看 |
| `cal_from`/`cal_to`/`cal_codes` | 日历窗口（缺省当月）与可选代码过滤 |
| `years` | decomp 持有年限 3/5/10（默认 10） |

## 单位红线（回答前必读）

- 全部率值**小数**：`yield_ttm` 0.068=6.8%；`payout` 0.7=70%；`bond_yield_10y` 同口径
- `mv` 亿元、`amount` 元、分红方案金额元
- 档位：≥75 强收息 / 60~75 可收息 / 45~60 观察 / <45 回避；排序 = **股息分**（0.6×TTM + 0.4×近3年最低）降序，过资格门块在前、未过门块沉底（**沉底块内也按股息分降序**，与前端榜单同口径）；`gate_pass=false` 的行如实提示未过哪条门槛
- `score.flags` 硬修正**必须透传**：`payout_danger`（支付率>100% 档位封顶观察）/ `decaying_high_yield`（衰退式高息降一档）/ `verify_data`（TTM>12% 数据复核）/ `floor_blind`（静态下限双缺=数据盲区），不得静默改述
- `floor_explain.residual` |值|>0.002 = 复原走了非周期/通用档，与实际 $FLOOR_YIELD 有残差，如实标注
- 评级只给证据与口径，**不构成买卖建议**；带「先懂公司」前提

## 数据新鲜度

- `rating`：cron 每交易日 16:50 物化（bonus 索引 16:10 EOD 后）、19:40 补跑、周六全量；`COLD_CACHE` = 未就绪，**如实告知稍后重试，勿自行重算全市场榜单**
- `missing_slices` 非空 = 当日部分分片未就绪，行数可能偏少，如实说明
- `calendar`：airflow `pipeline.cn.dividend_calendar` 每日清洗；预告行（无确定除息日）不入库
- `decomp`：单票或 ≤10 票批量实时算（月 K 双序列），次新股覆盖不足返回 `ok:false` 勿编数

## 禁止

- 把 `dividend_score` 说成股息率（它是 0.6×TTM+0.4×3年最低 的复合排序分）
- 在 `COLD_CACHE` 时现场硬算全市场排行
- 与 `wm-dividend-quality` 混淆（那边是单票快照，这边是收息场景闭环）
- 吞掉 `flags` 硬修正只报档位
