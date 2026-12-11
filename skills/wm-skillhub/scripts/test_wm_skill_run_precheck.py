#!/usr/bin/env python3
"""test_wm_skill_run_precheck.py — precheck_runnable 本地单测（纯离线，不接入 validate.sh；手动跑）。"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wm_skill_run import SKILL_RUN_REDIRECT, load_runtime_mode, precheck_runnable  # noqa: E402


class TestPrecheckRunnable(unittest.TestCase):
    def _pack_with_mode(self, root: Path, mode: str) -> Path:
        pack = root / "wm-demo"
        pack.mkdir()
        manifest: dict = {"id": "wm-demo"}
        if mode:
            manifest["runtime"] = {"mode": mode}
        (pack / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        return pack

    def test_l1_skill_run_passes(self):
        with tempfile.TemporaryDirectory() as td:
            precheck_runnable(self._pack_with_mode(Path(td), "skill_run"), "wm-demo")

    def test_xs_eval_blocked_exit2(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(SystemExit) as cm:
                precheck_runnable(self._pack_with_mode(Path(td), "xs_eval"), "wm-demo")
            self.assertEqual(cm.exception.code, 2)

    def test_missing_manifest_passes(self):
        # 无 shell 路径 B 安装没有 manifest.json → 预检尽力而为，保持旧行为
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / "wm-bare"
            pack.mkdir()
            precheck_runnable(pack, "wm-bare")

    def test_redirect_table_covers_mode_whitelist(self):
        # validate.sh runtime.mode 白名单（skill_run 放行不进表）
        for mode in ("hub", "router", "discover", "xs_eval", "xs_eval_overlay", "reference"):
            self.assertIn(mode, SKILL_RUN_REDIRECT, f"redirect missing for {mode}")

    def test_load_runtime_mode_tolerates_garbage(self):
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / "wm-bad"
            pack.mkdir()
            (pack / "manifest.json").write_text("{not json", encoding="utf-8")
            self.assertEqual(load_runtime_mode(pack), "")


if __name__ == "__main__":
    unittest.main()
