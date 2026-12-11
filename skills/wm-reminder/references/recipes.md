# reminder.* 宿主菜谱（eval 直调）

产品 list/create 优先本技能 `skills/run`。下列用于自定义 XS / 生命周期。  
契约来源：`scripts/xs/tests/capability/reminder.xs`。Call 推送协议：[notify-protocol.md](notify-protocol.md)；速查 [lib.md](lib.md)。

Scopes：读 `user:reminder:read`；写 `user:reminder:write`；手动触发 `user:reminder:execute`。

## 1. 列表 + 配额

```xs
page := reminder.list({"page": 1, "page_size": 5})
# page: {items: ARR, total?, …}；item 含 sub_id / name / type
quota := reminder.quota()
# quota: {total|used|remain, …}
return {"n": COUNT(DEFAULT(page["items"], [])), "quota": quota}
```

## 2. 创建前 validate

```xs
script := "return {\"v\":1,\"notify\":false,\"title\":\"t\",\"body\":\"b\"}"
ok := reminder.validate({
  "type": "xs", "name": "daily-check",
  "xs": {"script_content": script},
})
# ok: {ok: bool, warnings, provenance, errors?}
# 伪造 owner_uid/app_id 会被拒：ok=false 且 errors 非空
return ok
```

## 3. create → update → cancel → enable → delete

```xs
rid := STRING(runtime.request_id())
script := "return {\"v\":1,\"notify\":false,\"title\":\"cap\",\"body\":\"t\"}"
c := reminder.create({
  "type": "xs", "name": "tmp_" + SUBSTR(rid, 0, 8),
  "xs": {"script_content": script},
  "reason": "eval recipe",
  "idempotency_key": "rem-c-" + rid,
})
# c: {sub_id, …}
sid := STRING(c["sub_id"])
# update patch 不要带 type/catalog/symbol（create 专用；宿主会剥掉 type 等，但仍勿整份 create spec 原样塞）
reminder.update(sid, {"name": "tmp_u", "reason": "u", "idempotency_key": "rem-u-" + rid})
reminder.cancel(sid, {"reason": "c", "idempotency_key": "rem-can-" + rid})
reminder.enable(sid, {"reason": "e", "idempotency_key": "rem-en-" + rid})
# 有 execute 时：reminder.trigger(sid) → {run_id, …}；再 reminder.runs / run / push_logs
del := reminder.delete(sid, {"reason": "cleanup", "idempotency_key": "rem-d-" + rid})
# 写操作返回常含 ok: true
return {"sub_id": sid, "deleted_ok": del["ok"]}
```

测试探针请用 **`notify: false`**，避免刷推送渠道。默认 **禁止** 代用户 `trigger`（须确认 + execute scope）。

## 4. apply dry_run（不落库）

```xs
preview := reminder.apply({
  "operations": [{
    "action": "create",
    "create": {"type": "xs", "name": "dry", "xs": {"script_content": "return {\"v\":1,\"notify\":false}"}},
  }],
  "dry_run": true,
  "reason": "preview",
  "idempotency_key": "rem-dry-" + STRING(runtime.request_id()),
})
return preview
```

## 5. targets（deep / winv2）

```xs
t := reminder.targets()
tref := {"kind": "REMINDER_TARGET_KIND_MARKET_RANK", "ref": "gainers"}
resolved := reminder.target_resolve(tref)
tv := reminder.target_validate(tref, "market_rank")
return {"valid": tv["valid"], "resolved": resolved}
```

## 6. 自选公告订阅

字段与产品默认一致，已有水位和渠道由技能保留。板块新帖提醒走 `wm-watchlist` 的 `board_enable`。

```xs
on := skhub.notice_enable()
off := skhub.notice_disable()
return {"on": on, "off": off}
```
