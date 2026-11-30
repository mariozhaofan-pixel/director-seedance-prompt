"""v37 supplements: optional canvas execution (02M).

Guards against: the canvas module becoming unreachable; the first-turn canvas question
leaking into prompt-only or repair work; platform-specific commands creeping into the
skill (the owner keeps them in each CLI's own skill and the project layer); the director
spending credits without a budget or retrying without a cap; and the ledger losing the
fields that let a new session resume without re-creating nodes.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"\]\(([^)#\s]+\.md)")
MODULE = "knowledge/02M_CANVAS_EXECUTION.md"


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8-sig")


def section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


class V37CanvasExecutionTests(unittest.TestCase):
    def test_module_is_routed(self) -> None:
        skill = read("SKILL.md")
        self.assertIn(MODULE, skill)
        self.assertIn("knowledge/02M_CANVAS_EXECUTION.md", section(skill, "## Runtime Loading"))
        for source in (
            "knowledge/README.md",
            "knowledge/00_CORE_CARD.md",
            "knowledge/02A_PROJECT_WORKFLOW.md",
            "knowledge/02C_CONTINUATION_REFERENCES.md",
            "knowledge/08_FAST_PREFLIGHT.md",
            "knowledge/08_MODEL_QC_REPAIR.md",
        ):
            with self.subTest(source=source):
                targets = {Path(path).name for path in LINK_RE.findall(read(source))}
                self.assertIn("02M_CANVAS_EXECUTION.md", targets)

    def test_module_sections_and_links(self) -> None:
        module = read(MODULE)
        self.assertTrue(module.startswith("# 02M Canvas Execution"))
        for heading in ("## 一、首轮询问与接入", "## 二、按批上画布", "## 三、运行、预算和上限",
                        "## 四、取回、质检与验收", "## 五、画布台账", "## 六、降级"):
            self.assertIn(heading, module)
        for target in LINK_RE.findall(module):
            with self.subTest(target=target):
                self.assertTrue((ROOT / "knowledge" / target).is_file(), target)

    def test_first_turn_question_is_scoped(self) -> None:
        entry = section(read("SKILL.md"), "## 工作模式入口")
        self.assertIn("新的制作项目", entry)
        self.assertIn("canvas_mode", entry)
        self.assertIn("默认`none`", entry)
        asked = section(read(MODULE), "## 一、首轮询问与接入")
        for not_asked in ("只要提示词", "修改已验收稿", "项目已经答过", "第一句已经说明接或不接"):
            self.assertIn(not_asked, asked)

    def test_no_platform_commands_in_skill(self) -> None:
        module = read(MODULE).casefold()
        for term in ("pippit", "xyq", "dreamina", "libtv", "jimeng", "create_biz_node",
                     "query-result", "node run", "node-asset", "{{node:", "{{res:"):
            with self.subTest(term=term):
                self.assertNotIn(term, module)
        self.assertIn("项目层", read(MODULE))

    def test_credentials_stay_with_the_user(self) -> None:
        module = read(MODULE)
        for phrase in ("不读、不打印、不保存凭据", "不替用户登录", "不绕过 CLI"):
            self.assertIn(phrase, module)

    def test_spending_needs_budget_and_cap(self) -> None:
        rules = section(read(MODULE), "## 三、运行、预算和上限")
        for phrase in ("`canvas_budget` 为 0 时，视频节点只建不运行", "超出预算", "默认最多 2 次",
                       "跨会话累计", "明确追加次数才继续", "不算追加", "不重新提交",
                       "没给数时，按预算 0 处理", "另建版本节点"):
            self.assertIn(phrase, rules)
        self.assertIn("canvas_budget", read("knowledge/08_FAST_PREFLIGHT.md"))

    def test_ledger_supports_resume(self) -> None:
        ledger = section(read(MODULE), "## 五、画布台账")
        for field in ('"node_id"', '"version"', '"refs"', '"readback"', '"status"', '"task_ids"',
                      '"retries"', '"prompt_path"', '"return_reason"', '"retry_cap"', '"budget"'):
            with self.subTest(field=field):
                self.assertIn(field, ledger)
        self.assertIn("画布台账.md", ledger)
        self.assertIn("以回读为准", ledger)
        self.assertIn("不重复建节点", ledger)


class V37TakeEvidenceFrameRateTests(unittest.TestCase):
    """Guards against: a generated clip tagged at a nominal 60 fps but averaging ~24 fps making
    take_evidence convert frame indexes with 60 and suggest a tail clip from the wrong seconds."""

    @classmethod
    def setUpClass(cls) -> None:
        import sys
        sys.path.insert(0, str(ROOT / "scripts"))
        import take_evidence
        cls.te = take_evidence

    def test_average_rate_wins_over_nominal(self) -> None:
        fps = self.te.stream_fps({"r_frame_rate": "60/1", "avg_frame_rate": "5820/241"})
        self.assertAlmostEqual(fps, 24.149, places=2)

    def test_falls_back_when_average_missing(self) -> None:
        self.assertEqual(self.te.stream_fps({"r_frame_rate": "25/1", "avg_frame_rate": "0/0"}), 25.0)
        self.assertEqual(self.te.stream_fps({}), 24.0)

    def test_tail_is_the_last_two_seconds(self) -> None:
        info = {"duration": 4.064, "frames": 97,
                "fps": round(self.te.stream_fps({"r_frame_rate": "60/1", "avg_frame_rate": "5820/241"}), 3)}
        tail = self.te.tail_range(info, int(round(2 * info["fps"])))
        self.assertEqual(tail["end_frame"], 97)
        self.assertGreater(tail["start_seconds"], 1.9)
        self.assertAlmostEqual(tail["end_seconds"], 4.0, delta=0.1)


if __name__ == "__main__":
    unittest.main()
