"""v36 supplements: regional accent module (accented Mandarin vs dialect dialogue, city entries, repair)."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"\]\(([^)#\s]+\.md)")
MODULE = "knowledge/05I_REGIONAL_ACCENTS.md"


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8-sig")


def section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


class V36RegionalAccentTests(unittest.TestCase):
    def test_module_is_routed(self) -> None:
        self.assertIn(MODULE, read("SKILL.md"))
        for source in (
            "knowledge/05_ACTION_PERFORMANCE_BODY_MECHANICS.md",
            "knowledge/README.md",
            "knowledge/08_FAST_PREFLIGHT.md",
            "knowledge/08_MODEL_QC_REPAIR.md",
        ):
            with self.subTest(source=source):
                targets = {Path(path).name for path in LINK_RE.findall(read(source))}
                self.assertIn("05I_REGIONAL_ACCENTS.md", targets)

    def test_module_sections_and_links(self) -> None:
        module = read(MODULE)
        self.assertTrue(module.startswith("# 05I Regional Accents and Dialect Dialogue"))
        for heading in ("## 一、先分清是哪种需求", "## 二、写进角色声音身份", "## 三、共用原则",
                        "## 四、城市条目", "## 五、表里没有的城市", "## 六、成片口音不对时"):
            self.assertIn(heading, module)
        for target in LINK_RE.findall(module):
            with self.subTest(target=target):
                self.assertTrue((ROOT / "knowledge" / target).is_file(), target)

    def test_city_table_has_one_row_per_city(self) -> None:
        rows = [line for line in section(read(MODULE), "## 四、城市条目").splitlines()
                if line.startswith("| ") and not line.startswith(("| 城市", "| ---"))]
        cities = [row.split("|")[1].strip() for row in rows]
        self.assertEqual(len(cities), 34)
        self.assertEqual(len(set(cities)), 34)
        for row in rows:
            with self.subTest(row=row[:12]):
                self.assertEqual(row.count("|"), 6, "five filled columns")

    def test_lines_stay_unchanged(self) -> None:
        module = read(MODULE)
        for phrase in ("地方普通话（默认）", "台词原文一字不改", "不把普通话原句自行改写成方言",
                       "不往台词里加方言词", "挑1–2条", "不按年龄、职业或长相加码", "不模仿民族语言"):
            self.assertIn(phrase, module)
        for source in ("knowledge/05_ACTION_PERFORMANCE_BODY_MECHANICS.md", "knowledge/02D_AUDIO_REFERENCES.md"):
            with self.subTest(source=source):
                self.assertNotIn("东北语气词", read(source))
        self.assertIn("口音不改台词", read("knowledge/05_ACTION_PERFORMANCE_BODY_MECHANICS.md"))


if __name__ == "__main__":
    unittest.main()
