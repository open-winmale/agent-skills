---
name: wm-reminder
display_name: "WinMale 提醒"
version: 0.3.1
description: 创建与管理投研提醒：价格/涨跌幅提醒、公告与订阅提醒等，到点推送。需要赢麻了开放平台凭证（登录态能力）。Use when: 「跌破某价提醒我」「出公告提醒」「管理我的提醒」。
---

# 到时候提醒我

## 何时使用

- 「我有哪些提醒」
- 「跌幅到 5% 提醒我」「财报前看茅台」
- 「用一段 XS 自定义提醒条件」
- 「打开 / 关闭自选上的公告提醒」
- 「订阅可转债 / 套利股 / 抄作业 / 两地折价」
- 「打开茅台怎么挣钱的新帖提醒」

## 何时不要用 (When NOT to use)

- **仅整理/查看自选股票分组、改买卖点价格和备注** → 使用 `wm-watchlist`
- **员工到点阅读钟** → 使用 `wm-cron`
- **消息关心档次（马上 / 攒着 / 不接）** → 使用 `wm-channel`
- **实时现价或行情触发查询** → 使用 `wm-company-card`（公司卡片）

## 库主人

- Host：`reminder.*`（本技能最熟练）
- 速查：[references/lib.md](references/lib.md)
- **eval 菜谱**：[references/recipes.md](references/recipes.md)
- Call 推送协议：[references/notify-protocol.md](references/notify-protocol.md)

## Action

| action | scope | 说明 |
|--------|-------|------|
| `list` | read | 列表 + quota；每条带 `product_kind`；回执含 **`deeplinks`** |
| `products` | read | 产品订阅目录 |
| `product_enable` / `product_disable` / `product_status` | write/read | `kind` 见下表 |
| `notice_enable` / `notice_disable` | write | 自选上的公告提醒，等同 `kind=notice` |
| `alert_enable` / `alert_disable` | write | 自选分组买卖点，要 `group_id`。与 `wm-watchlist` 同一套 |
| `board_enable` / `board_disable` / `board_status` | write/read | 深解三块新帖。`symbol` + `module` |
| `create` | write | 个股、选股、榜单、自定义 XS |
| `get` / `update` / `enable` / `cancel` | read/write | 管理已有提醒 |
| `trigger` | — | **默认禁止**（须用户确认后走宿主） |

## 产品 kind

| kind | 提醒 |
|------|------|
| `notice` | 公告。盯已有自选，随公告入库 |
| `cbond` | 可转债。每个交易日 19:00 |
| `workout` | 套利股。每个交易日 19:00 |
| `holdings` | 抄作业。`people` 默认全部 |
| `ah` | 两地折价。`symbols` 为 6 位 A 股代码 |
| `pr_ladder` | 市赚率阶梯。成交脚本在该应用里生成；已有的用 `list` / `cancel` |
| `bank_pb` | 银行 PB 阶梯。同上 |
| `graham` | 格雷厄姆选股。同上 |
| `exdiv` | 除权前一日。要 `symbol`，可带 `name`、`exdate` |
| `watchlist_alert` | 自选分组买卖点。要 `group_id` |

深解三块用 `board_enable`：`module` 为 `money`（怎么挣钱的）、`competition`（竞争优劣势）、`negative`（负面清单）。`wm-watchlist` 上留有公告、板块和买卖点的同一入口。

## 创建 `type`

| type | 用途 |
|------|------|
| `pr_stock` | 个股追踪 |
| `strategy_screening` | 选股策略 |
| `pr_rank` / `market_rank` | 市赚率/行情榜 |
| `xs` | **任意 XS**；执行 call 模式，用 `return` 的 `notify` 控推送 |

自定义逻辑优先 `type=xs` + [notify-protocol](references/notify-protocol.md)。  
调度仍是 `push_control.push_time` / 事件。财报窗口写在 `push_time` 或 XS 的 `return` 里。

## 公告提醒

对**已经在自选里的股票**打开或关闭一条公告订阅。字段与产品默认一致：名称「公告」，catalog `notice-daily`，脚本 `web_echo/notice_daily/watch.xs`，`scope=watchlist`，重要类型，`push_time=notice_live`。已有水位 `seen` 和已绑推送渠道保留。

```json
{ "args": { "action": "notice_enable" } }
```

```json
{ "args": { "action": "notice_disable" } }
```

```json
{ "args": { "action": "product_enable", "kind": "cbond" } }
```

```json
{ "args": { "action": "board_enable", "symbol": "600519", "module": "money" } }
```

```json
{ "args": { "action": "alert_enable", "group_id": "<分组 id>" } }
```

## SCOPE_DENIED

返回体含 **`grant_url`**（`console?appId=&action=scopes&scope=`）。对人只贴链接 +「授权后重新换 token」；禁止长篇手操。

## Deeplink（硬）

- 列表 / 创建 / get 回执含 **`deeplinks`**（id=`reminder` → `https://app.winmale.com/profile/subscriptions`）
- 对人**原样贴** `deeplinks[].markdown`（已盖 `wmToken`）
- **禁止**手搓 `/subscription`、`/reminders` 或旧路径；正确落地为 **`/profile/subscriptions`**（打开订阅管理抽屉）

## 调用

**优先**用统一门面 `wm.sh run`（**禁止**手搓 `curl` / 自行拼鉴权 HTTP）：

```bash
bash .cursor/skills/wm-skillhub/scripts/wm.sh run wm-reminder \
  '{"action":"list"}' --result
```

创建示例（args 进包装第二参）：

```json
{ "args": { "action": "list", "limit": 20 } }
```

```json
{"args": {"action": "create", "create": {"name": "PCB 跌 5%", "type": "xs", "script_content": "return MAP{\"v\":1,\"notify\":true,\"title\":\"跌幅触发\",\"body\":\"…\"}"}}}
```

## 禁止

- 默认 `trigger`
- 代配 push_channel 密钥
- 缺权限时口述控制台路径（用 `grant_url`）
- 索引缺口改走第三方选股
- 手搓提醒落地 URL（用返回的 `deeplinks`）
