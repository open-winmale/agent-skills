#!/usr/bin/env python3
"""Offline tests for pack reference acceptance."""

from __future__ import annotations

import unittest

import pack_acceptance as pa


ROUTER_ROW = (
    "| **“这个行业怎么研究 / TAM 怎么估”** | `wm-research-methods` | "
    "读 `references/index.md` 选横切卡（如 `m-industry-map`）。不要 `wm.sh run` |\n"
)
OWN_TICK = "完整版见 `references/mental-model.md`。\n"
OWN_LINK = "先读 [references/index.md](references/index.md)。\n"
OTHER_AND_OWN = (
    "打开 `references/cards/<id>.md`，取数仍走 `wm-finance-router`。\n"
    "先读 [references/index.md](references/index.md)。\n"
)


class NeedsLocalRefsTests(unittest.TestCase):
    def test_cross_skill_backtick_is_not_local(self) -> None:
        self.assertFalse(pa.needs_local_refs(ROUTER_ROW))

    def test_own_backtick_requires_local_dir(self) -> None:
        self.assertTrue(pa.needs_local_refs(OWN_TICK))

    def test_markdown_link_requires_local_dir(self) -> None:
        self.assertTrue(pa.needs_local_refs(OWN_LINK))

    def test_markdown_link_wins_when_another_skill_is_named(self) -> None:
        self.assertTrue(pa.needs_local_refs(OTHER_AND_OWN))


if __name__ == "__main__":
    unittest.main()
