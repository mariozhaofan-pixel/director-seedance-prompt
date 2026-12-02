"""v41: rules that used to pull in two directions now say one thing.

Guards against the old wording coming back: a listener's mouth both required and forbidden;
a close-up allowed one change in one place and three in another; the entry and a module
disagreeing on audio evidence, clip length, clarifying rounds or the segment title; a style
pack overriding the shared music, timecode or frame-breathing rules.
"""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
K = "knowledge/"


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8-sig")


class V41ConsistencyTests(unittest.TestCase):
    def check(self, path: str, present: tuple[str, ...], absent: tuple[str, ...] = ()) -> None:
        body = read(path)
        for phrase in present:
            self.assertIn(phrase, body, f"{path}: {phrase}")
        for phrase in absent:
            self.assertNotIn(phrase, body, f"{path}: {phrase}")

    def test_entry_agrees_with_its_modules(self) -> None:
        self.check("SKILL.md",
                   ("音频确实听取并核对后才下结论，转写只作辅助", "切为不超过30秒的片段",
                    "05B列出的硬冲突才追加第二轮，最多两问"),
                   ("听取或转写后才下结论", "默认不超过30秒"))
        self.check("capabilities/cover-performance/references/director-output.md",
                   ("第01段｜建议30秒｜场景功能",), ("第01段｜30秒｜场景功能",))
        self.check("capabilities/reference-rule-extraction/REFERENCE_RULE_EXTRACTION.md",
                   ("记在证据账本和交付说明里，不写进规则正文",))

    def test_assets_and_scene_images(self) -> None:
        self.check(K + "00_CORE_CARD.md",
                   ("判定为文字可稳的（短暂场景、不可辨群像、不跨段复用的道具）除外", "按 02A 判定为文字可稳的除外"))
        self.check("capabilities/asset-preproduction/ASSET_PREPRODUCTION.md",
                   ("资产有两张时也不同时绑定两张",), ("不一律绑定两张",))

    def test_performance_rules_share_one_unit(self) -> None:
        self.check(K + "05_ACTION_PERFORMANCE_BODY_MECHANICS.md",
                   ("嘴只写状态（闭口，或写明嘴为什么在动", "不给听者写说话口型",
                    "只留眼睛加一个变化", "一个变化指一次情绪或状态的转变", "两到三个同时发生的面部线索",
                    "眨眼只在状态需要时选", "r开头的字常读近y，句尾常延长或上挑"),
                   ("不添加额外口型说明", "呼吸、眨眼、重心微移", "句尾常下沉或上挑"))
        self.check(K + "03_VISUAL_GRAMMAR_AND_SCENE_ROUTER.md",
                   ("确有误入风险时（场景标注图、座位图、多素材冲突或既往生成错误）", "其余不提"))
        self.check(K + "06_TIMELINE_EDITING_SOUND.md", ("“常用手法”一栏也只是可选项",))

    def test_effect_count_and_burst_capacity(self) -> None:
        self.check(K + "05C_COMBAT_CHOREOGRAPHY.md", ("每个 beat 只保留一个主特效事件",))
        self.check(K + "05D_ACTION_SCENE_PHYSICS.md",
                   ("主要特效事件按05C每个 beat 只保留一个", "降到每段只保一个"), ("脆弱生成",))
        self.check(K + "08_MODEL_QC_REPAIR.md",
                   ("每个 beat 是否只有一个主要特效事件",), ("每个 CUT 是否只有一个主要特效事件",))
        self.check(K + "05F_MARTIAL_STYLES.md",
                   ("这里的秒数是节奏观感", "0.5–1 秒只放一次接触"))

    def test_style_packs_follow_shared_rules(self) -> None:
        self.check(K + "styles/STYLE_ROUTER.md",
                   ("指摄影机没有主路径", "画幅呼吸感基线照常写进【基础风格】", "按 04 的“关闭的情况”处理"))
        self.check(K + "04_CAMERA_LIGHT_COLOR_STYLE.md", ("所选风格包写明 `locked-off camera` 或背景不漂移的镜头",))
        self.check(K + "styles/commercial-reversal/commercial-reversal.md",
                   ("配乐只在用户指定时写", "用户没有指定配乐时不新增音乐"), ("配乐依剧情选择", "无需新增音乐"))
        self.check(K + "styles/phone-vlog/phone-vlog.md",
                   ("显示时码时优先用连续的整数秒区间", "项目明确要求分秒、帧级或卡点时按"))


if __name__ == "__main__":
    unittest.main()
