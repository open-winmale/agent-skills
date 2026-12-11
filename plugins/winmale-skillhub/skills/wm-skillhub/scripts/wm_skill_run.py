#!/usr/bin/env python3
"""wm_skill_run.py — L1 skill run via hub wrapper (auth internal)."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _wm_runtime import (  # noqa: E402
    api_base,
    emit_skill_upgrade_notice,
    expand_xs_refs,
    post_json_authed,
    print_result_or_full,
    read_pack_version,
    resolve_skills_root,
)


def load_args(spec: str, *, skills_root: Path, cwd: Path) -> tuple[dict, str, str]:
    """Return (args_body, optional_symbol_from_file, optional_market_from_file)."""
    if spec.startswith("@"):
        raw = Path(spec[1:]).expanduser()
        if not raw.is_absolute():
            raw = cwd / raw
        text = raw.read_text(encoding="utf-8")
    else:
        text = spec
    d = json.loads(text)
    if not isinstance(d, dict):
        raise SystemExit("args must be a JSON object")
    symbol = ""
    market = ""
    if "args" in d and isinstance(d["args"], dict):
        body = d["args"]
        symbol = str(d.get("symbol") or "").strip()
        market = str(d.get("market") or "").strip()
    else:
        body = d
    if not market:
        market = str(body.get("market") or "").strip()
    try:
        body = expand_xs_refs(body, cwd=cwd, skills_root=skills_root)
    except (OSError, ValueError) as e:
        raise SystemExit(f"xs ref expand failed: {e}") from e
    return body, symbol, market


# 非 L1 pack 的本地重定向表：与 manifest runtime.mode 白名单（validate.sh）一一对应。
# 服务端对这类 pack 会回 SKILL_NOT_RUNNABLE（details.runtime 给执行面）；本地预检
# 让 agent 不烧一次远程失败就能拿到正确入口。
SKILL_RUN_REDIRECT = {
    "discover": "bash wm.sh discover '{\"q\":\"...\",\"domains\":[\"symbol\"]}'   # POST /v1/analysis/xs/discover",
    "xs_eval": "bash wm.sh xs-eval @script.xs 600519 --result   # POST /v1/analysis/xs/eval (mode=call)",
    "xs_eval_overlay": "bash wm.sh xs-eval @script.xs 600519 --result   # POST /v1/analysis/xs/eval (overlay)",
    "hub": "open https://open.winmale.com/install/skillhub.md   # 首装合同；本 Pack 只管安装/升级",
    "router": "先读该 Pack SKILL.md 的路由表（编排型 Pack，不直接执行）",
    "reference": "先读该 Pack SKILL.md（参考/指导型 Pack，不直接执行）",
}


def load_runtime_mode(pack: Path) -> str:
    """Installed pack manifest 的 runtime.mode；manifest 缺失/不可读时返回空串（预检尽力而为，不阻塞）。"""
    man = pack / "manifest.json"
    try:
        data = json.loads(man.read_text(encoding="utf-8-sig"))
    except Exception:
        return ""
    rt = data.get("runtime") if isinstance(data, dict) else None
    if isinstance(rt, dict):
        return str(rt.get("mode") or "").strip()
    return ""


def precheck_runnable(pack: Path, skill_id: str) -> None:
    """本地预检：runtime.mode 存在且 ≠ skill_run 时直接失败并给出正确入口（exit 2）。"""
    mode = load_runtime_mode(pack)
    if not mode or mode == "skill_run":
        return
    redirect = SKILL_RUN_REDIRECT.get(mode, "先读该 Pack SKILL.md 确认执行面")
    print(
        f"SKILL_NOT_RUNNABLE: {skill_id} 是 runtime.mode={mode} 的引导/查询型 Pack，"
        f"不开放 skills/run。改用其执行面：\n  {redirect}",
        file=sys.stderr,
    )
    raise SystemExit(2)


def main() -> None:
    p = argparse.ArgumentParser(description="Run wm-* skill via Open API")
    p.add_argument("skill_id")
    p.add_argument("args", help="'json' or @file.json")
    p.add_argument("--symbol", default="", help="company ticker; omit for market-level actions")
    p.add_argument("--market", default="", help="cn|hk|us; prefer this over dummy --symbol for macro/nav")
    p.add_argument("--skill-version", default="", help="override local Pack semver (default: read installed pack)")
    p.add_argument("--result", action="store_true")
    args = p.parse_args()
    if not re.fullmatch(r"wm-[a-z0-9-]+", args.skill_id):
        raise SystemExit(f"skill_id must look like wm-* (got: {args.skill_id})")
    scripts_dir = Path(__file__).resolve().parent
    skill_dir = scripts_dir.parent
    skills_root = resolve_skills_root(scripts_dir)
    precheck_runnable(skills_root / args.skill_id, args.skill_id)
    cwd = Path.cwd()
    body_args, file_symbol, file_market = load_args(args.args, skills_root=skills_root, cwd=cwd)
    payload: dict = {"args": body_args}
    symbol = args.symbol or file_symbol
    if symbol:
        payload["symbol"] = symbol
    market = (args.market or file_market or "").strip()
    if market and not str(body_args.get("market") or "").strip():
        body_args["market"] = market
    skill_ver = (args.skill_version or "").strip() or read_pack_version(skills_root / args.skill_id)
    if skill_ver:
        payload["skill_version"] = skill_ver
    url = f"{api_base()}/v1/skills/{args.skill_id}/run"
    _status, raw = post_json_authed(url, payload, skill_dir=skill_dir)
    emit_skill_upgrade_notice(raw)
    print_result_or_full(raw, "result" if args.result else "full")


if __name__ == "__main__":
    main()
