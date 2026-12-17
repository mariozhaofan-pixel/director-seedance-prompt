"""v44: picture writing, body-attached camera, gunfire and effect rules, planning-term lint."""

from __future__ import annotations

import unittest
from decimal import Decimal
from pathlib import Path

from validate_prompt import lint_warnings, parse_sections, validate_prompt

ROOT = Path(__file__).resolve().parents[1]


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8-sig")


def warnings_for(text: str) -> list[str]:
    return lint_warnings(text, parse_sections(text, []))


def example_with(old: str, new: str) -> str:
    text = read("examples/seedance_25_standard.md")
    assert old in text, old
    return text.replace(old, new, 1)


class V44RuleTests(unittest.TestCase):
    def test_picture_writing_is_routed_from_entry_card_and_core_step(self) -> None:
        self.assertIn("knowledge/01B_PICTURE_WRITING.md", read("SKILL.md"))
        self.assertIn("01B_PICTURE_WRITING.md", read("knowledge/README.md"))
        card = read("knowledge/00_CORE_CARD.md")
        self.assertIn("| R15 |", card)
        self.assertIn("要害写在最前面", card)
        module = read("knowledge/01B_PICTURE_WRITING.md")
        for heading in ("## 一、推算留在卡里，正文只写画面", "## 二、画面底子：整部作品一段，一字不改", "## 三、构图默认",
                        "## 四、逐镜写法", "## 五、切在动作中间", "## 六、镜头数", "## 七、要害写在最前面", "## 八、光落在哪"):
            self.assertIn(heading, module)

    def test_rules_that_contradicted_it_were_changed(self) -> None:
        self.assertNotIn("每个CUT的用户可见句都必须可找到五个动态控制点", read("knowledge/01_CORE_EXECUTION_CONTRACT.md"))
        self.assertNotIn("新编默认多用CU/MCU", read("knowledge/04_CAMERA_LIGHT_COLOR_STYLE.md"))
        timeline = read("knowledge/06_TIMELINE_EDITING_SOUND.md")
        self.assertNotIn("| 爆发 | 8–14 | 密 | 碎切 |", timeline)
        self.assertNotIn("开场画框：[camera position", timeline)
        self.assertNotIn("不另起“注意事项”", read("knowledge/02J_SHOT_CARD.md"))

    def test_long_lens_rule_is_kept(self) -> None:
        camera = read("knowledge/04_CAMERA_LIGHT_COLOR_STYLE.md")
        self.assertIn("### 200mm 及以上：超大光圈、极浅景深（默认强制）", camera)
        self.assertIn("200mm 及以上", read("knowledge/01B_PICTURE_WRITING.md") + camera)

    def test_action_and_reference_supplements_exist(self) -> None:
        for path, heading in (
            ("knowledge/04_CAMERA_LIGHT_COLOR_STYLE.md", "### 贴身跟拍（补充）"),
            ("knowledge/04_CAMERA_LIGHT_COLOR_STYLE.md", "### 一镜到底怎么走（补充）"),
            ("knowledge/05D_ACTION_SCENE_PHYSICS.md", "### 枪战里的人（补充）"),
            ("knowledge/05D_ACTION_SCENE_PHYSICS.md", "### 一个效果写五件事（补充）"),
            ("knowledge/05C_COMBAT_CHOREOGRAPHY.md", "#### 赢得有道理（补充）"),
            ("knowledge/02_REFERENCE_ROUTER_AND_LOCKS.md", "### 脸、身高与分栏板（补充）"),
            ("knowledge/07_STYLE_GENRE_FAMOUS_SCENE_COMPILER.md", "### 喜剧与轻喜剧手法（补充）"),
            ("capabilities/asset-preproduction/ASSET_PREPRODUCTION.md", "### 特效参考图（补充）"),
        ):
            with self.subTest(heading=heading):
                self.assertIn(heading, read(path))


class V44ExampleTests(unittest.TestCase):
    def test_both_examples_pass_without_warnings(self) -> None:
        for path, seconds in (("examples/seedance_25_standard.md", "24"), ("examples/seedance_25_action.md", "22")):
            with self.subTest(path=path):
                report = validate_prompt(read(path), version="2.5", profile="general", timeline="timed",
                                         duration=Decimal(seconds), speech_lang="zh")
                self.assertEqual(report["verdict"], "PASS", report["errors"])
                self.assertEqual(report["warnings"], [])

    def test_action_example_passes_combat_profile(self) -> None:
        report = validate_prompt(read("examples/seedance_25_action.md"), version="2.5", profile="combat",
                                 timeline="timed", duration=Decimal("22"))
        self.assertEqual(report["verdict"], "PASS", report["errors"])


class V44LintTests(unittest.TestCase):
    def test_planning_terms_in_timeline_warn(self) -> None:
        for phrase in ("OUT为钥匙归周远右手，切。", "保持在行动轴同侧，切。", "由焦点交给下一镜，切。"):
            with self.subTest(phrase=phrase):
                found = warnings_for(example_with("收到一半，切。", "收到一半，" + phrase))
                self.assertTrue(any("lint M44" in item for item in found), found)

    def test_planning_term_check_ignores_words_and_dialogue(self) -> None:
        text = example_with("收到一半，切。", "收到一半，门外有人喊：“Get OUT！”灯牌写着 INN，切。")
        self.assertFalse(any("lint M44" in item for item in warnings_for(text)))

    def test_undeclared_reference_warns(self) -> None:
        text = example_with("接着那两只手。", "接着@图片3里那两只手。")
        self.assertTrue(any("lint M45" in item and "@图片3" in item for item in warnings_for(text)))

    def test_step_list_inside_a_shot_warns(self) -> None:
        for phrase in ("林岚随后松开圆环，然后收回手，紧接着转身，切。", "第7秒松开圆环，第9秒收回手，切。"):
            with self.subTest(phrase=phrase):
                found = warnings_for(example_with("林岚的手空着往回收，收到一半，切。", phrase))
                self.assertTrue(any("lint M46" in item and "CUT 2" in item for item in found), found)

    def test_one_exact_beat_does_not_warn(self) -> None:
        text = example_with("收到一半，切。", "第9秒收到一半，切。")
        self.assertFalse(any("lint M46" in item for item in warnings_for(text)))

    def test_rule_asks_for_simultaneous_moments(self) -> None:
        module = read("knowledge/01B_PICTURE_WRITING.md")
        self.assertIn("### 同一刻的事写在一起", module)
        self.assertNotIn("大约一秒一个", module)
        self.assertIn("镜头开始时已经做到一半", module)
        self.assertIn("有因果才分先后", read("SKILL.md"))


if __name__ == "__main__":
    unittest.main()
