"""v38 supplements: platform troubleshooting notes and craft rules from an outside-material audit.

Guards against: a spoken line being quoted a second time to time a reaction (burned-in subtitles);
character references numbered out of appearance order; co-framed listeners left without a mouth
state; emotion written as an eye effect; reference files the platform decoder rejects or that
exceed the output resolution; and the repair ladder, crowd-voice, prop-reference and asset rules
of this version silently disappearing.
"""
from __future__ import annotations

import contextlib
import io
import struct
import tempfile
import unittest
from pathlib import Path

import check_assets
from validate_prompt import lint_warnings, parse_sections

ROOT = Path(__file__).resolve().parents[1]
NL = chr(10)
NEW_CODES = {"M38", "M39", "M40", "M41", "M42", "M43"}
TWO_PEOPLE = "林岚：32岁成年女性，齐肩黑发。" + NL + "周远：35岁成年男性，短黑发。"


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8-sig")


def prompt(lock: str = "角色A：成年女性。", timeline: str = "CUT 1" + NL + "测试。",
           limits: str = "无字幕、无水印。") -> str:
    return NL.join(("### 第01段｜建议8秒｜测试", "【角色/场景/素材锁定】", lock, "【基础风格】", "35mm。",
                    "【运镜与时间轴】", timeline, "【声音设计】", "无背景音乐。", "【画面限制】", limits))


def lint_ids(text: str) -> set[str]:
    return {w.split()[1] for w in lint_warnings(text, parse_sections(text, [])) if w.startswith("lint M")}


def cuts(*bodies: str) -> str:
    return NL.join(f"CUT {index}{NL}{body}" for index, body in enumerate(bodies, 1))


def png_bytes(width: int, height: int) -> bytes:
    return (bytes([0x89]) + b"PNG" + bytes([13, 10, 26, 10]) + struct.pack(">I", 13) + b"IHDR"
            + struct.pack(">II", width, height) + bytes(5))


def jpeg_bytes(width: int, height: int, sampling: tuple[int, int, int]) -> bytes:
    components = bytes(value for index, factor in enumerate(sampling) for value in (index + 1, factor, 0))
    return (bytes([0xFF, 0xD8, 0xFF, 0xC0]) + struct.pack(">HBHHB", 17, 8, height, width, 3) + components
            + bytes(16))


class V38DialogueTests(unittest.TestCase):
    def assert_lint(self, code: str, text: str, expected: bool) -> None:
        self.assertEqual(code in lint_ids(text), expected, lint_ids(text))

    def test_requoted_words_rule_and_examples(self) -> None:
        text = read("knowledge/06_TIMELINE_EDITING_SOUND.md")
        section = text.split("### 台词编译保真（补充）", 1)[1].split(NL + "## ", 1)[0]
        for phrase in ("台词原字在一段里只写一次", "容易被烧成字幕", "位置指代", "拆成两句", "M38"):
            self.assertIn(phrase, section)
        # The examples in that file must not model the pattern the rule warns about.
        self.assertNotIn("角色A说到“签的字”时", text)
        self.assertNotIn("说到[语义节点]时", text)
        row = next(line for line in read("knowledge/08_MODEL_QC_REPAIR.md").splitlines()
                   if line.startswith("| 台词烧成字幕"))
        for phrase in ("重抄", "位置指代", "参考视频换成不带字幕的版本", "02C_CONTINUATION_REFERENCES.md"):
            self.assertIn(phrase, row)
        self.assertIn("本身不能带字幕", read("knowledge/02C_CONTINUATION_REFERENCES.md"))

    def test_m38_flags_words_quoted_a_second_time(self) -> None:
        line = "角色A说：“少的那一笔，是你签的字。”"
        self.assert_lint("M38", prompt(timeline=cuts(line + "角色A说到“签的字”时，角色B握力收紧。")), True)
        self.assert_lint("M38", prompt(timeline=cuts(line + "“签的字”三个字咬得很重。")), True)
        self.assert_lint("M38", prompt(timeline=cuts(line + "这句话说到最后三个字时，角色B握力收紧。")), False)
        self.assert_lint("M38", prompt(timeline=cuts(line + "墙上贴着“停业”。")), False)

    def test_silent_partner_rule(self) -> None:
        text = read("knowledge/06_TIMELINE_EDITING_SOUND.md")
        for phrase in ("说话者以外的人同在画面里时", "不说话时闭口", "嘴要动的状态", "M40",
                       "同框不说话者的嘴部状态"):
            self.assertIn(phrase, text)
        self.assertIn("同框不说话的人写了嘴部状态", read("knowledge/08_FAST_PREFLIGHT.md"))
        self.assertIn("| 同框不说话的人嘴在动", read("knowledge/08_MODEL_QC_REPAIR.md"))

    def test_m40_wants_a_mouth_state_for_the_listener(self) -> None:
        said = "林岚站在画左，周远站在画右。周远说：“进来坐一会儿吧。”"
        self.assert_lint("M40", prompt(lock=TWO_PEOPLE, timeline=cuts(said)), True)
        self.assert_lint("M40", prompt(lock=TWO_PEOPLE, timeline=cuts(said + "林岚闭口听着。")), False)
        ruled = "对白规则：仅周远说一句；不说话时闭口。" + NL + cuts(said)
        self.assert_lint("M40", prompt(lock=TWO_PEOPLE, timeline=ruled), False)
        self.assert_lint("M40", prompt(lock=TWO_PEOPLE, timeline=cuts("周远说：“进来坐一会儿吧。”")), False)

    def test_crowd_voice_and_music_escalation(self) -> None:
        hygiene = read("knowledge/06B_TRANSITIONS_SOUND.md").split("### 声音卫生补充", 1)[1].split(NL + "## ", 1)[0]
        for phrase in ("听不清具体字句", "最多两三句", "由剧本或用户给出或确认", "首稿不加",
                       "音乐、背景音乐、BGM、配乐、器乐、旋律、合成器音效、氛围铺底音",
                       "第一句和最后一句各写一遍", "冒水泡声、回音或轻微啸叫"):
            self.assertIn(phrase, hygiene)
        # The default stays the short form; the long list is an escalation only.
        self.assertIn("默认在 `【声音设计】` 开头写“无背景音乐”", read("knowledge/06_TIMELINE_EDITING_SOUND.md"))


class V38ReferenceTests(unittest.TestCase):
    def assert_lint(self, code: str, text: str, expected: bool) -> None:
        self.assertEqual(code in lint_ids(text), expected, lint_ids(text))

    def test_reference_order_rule_is_stated_where_it_is_used(self) -> None:
        router = read("knowledge/02_REFERENCE_ROUTER_AND_LOCKS.md")
        for phrase in ("按人物在本段首次出场的先后上传和编号", "只管人物之间的相对顺序", "M39",
                       "两种状态图", "不挂它的完整展示图", "拆成单个字母", "做成图片当参考素材"):
            self.assertIn(phrase, router)
        self.assertIn("人物图按本段首次出场的先后编号", read("knowledge/02J_SHOT_CARD.md"))
        self.assertIn("人物图按本段首次出场的先后排", read("knowledge/02M_CANVAS_EXECUTION.md"))
        self.assertIn("人物图按本段首次出场的先后编号", read("knowledge/08_FAST_PREFLIGHT.md"))

    def test_m39_compares_numbering_with_first_appearance(self) -> None:
        timeline = cuts("林岚推门进来。", "周远抬头。")
        wrong = "@图片1｜周远：35岁成年男性，短黑发。" + NL + "@图片2｜林岚：32岁成年女性，齐肩黑发。"
        right = "@图片1｜林岚：32岁成年女性，齐肩黑发。" + NL + "@图片2｜周远：35岁成年男性，短黑发。"
        scene = NL + "@图片3｜玄关：窄长住宅玄关，木柜靠墙，周远常站在柜边。"
        self.assert_lint("M39", prompt(lock=wrong, timeline=timeline), True)
        self.assert_lint("M39", prompt(lock=right, timeline=timeline), False)
        self.assert_lint("M39", prompt(lock=right + scene, timeline=cuts("玄关里林岚推门进来。", "周远抬头。")), False)

    def test_platform_profile_records_the_new_facts(self) -> None:
        profile = read("knowledge/02L_PLATFORM_PROFILES.md")
        for phrase in ("长边不超过输出视频的长边", "--output 720p", "yuvj420p", "图片解码失败",
                       "以图片 1 至图片 N 的顺序作为关键帧", "不会逐格对齐", "锁定输出画幅",
                       "向前延长、向后延长、延续、续写", "能选输出格式时，输出选 MOV", "输入的原视频也用 MOV"):
            self.assertIn(phrase, profile)

    def test_check_assets_reports_decoder_and_resolution_issues(self) -> None:
        self.assertTrue(check_assets.nonstandard_jpeg_sampling([(2, 2), (1, 1), (2, 1)]))
        for standard in ([(1, 1), (1, 1), (1, 1)], [(2, 1), (1, 1), (1, 1)], [(2, 2), (1, 1), (1, 1)]):
            self.assertFalse(check_assets.nonstandard_jpeg_sampling(standard))
        self.assertFalse(check_assets.nonstandard_jpeg_sampling([(1, 1)]))  # greyscale
        limits = check_assets.PLATFORMS["seedance-2.5"]
        with tempfile.TemporaryDirectory() as folder:
            odd = Path(folder) / "odd.jpg"
            odd.write_bytes(jpeg_bytes(1200, 800, (0x22, 0x11, 0x21)))
            fine = Path(folder) / "fine.jpg"
            fine.write_bytes(jpeg_bytes(1200, 800, (0x22, 0x11, 0x11)))
            large = Path(folder) / "large.png"
            large.write_bytes(png_bytes(2048, 1152))
            self.assertTrue(any("chroma sampling" in p for p in check_assets.check_file(odd, limits)["problems"]))
            self.assertEqual(check_assets.check_file(fine, limits)["problems"], [])
            self.assertEqual(check_assets.check_file(large, limits)["advice"], [])
            self.assertTrue(check_assets.check_file(large, limits, "720p")["advice"])
            self.assertTrue(check_assets.check_file(large, limits, "1080p")["advice"])
            self.assertEqual(check_assets.check_file(fine, limits, "720p")["advice"], [])
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(check_assets.main([str(large), "--output", "720p"]), 0)  # advice does not fail
                self.assertIn("advice", err.getvalue())
                self.assertEqual(check_assets.main([str(odd)]), 1)


class V38PerformanceTests(unittest.TestCase):
    def assert_lint(self, code: str, text: str, expected: bool) -> None:
        self.assertEqual(code in lint_ids(text), expected, lint_ids(text))

    def test_eye_effect_rule_and_lint(self) -> None:
        body = read("knowledge/05_ACTION_PERFORMANCE_BODY_MECHANICS.md")
        for phrase in ("情绪不写成眼睛的特效", "眼睛不发光", "只写在脸的轮廓上", "M43",
                       "景别越紧，同一镜里的新变化越少", "只留眼睛加一个变化", "嘴合上，嘴角收住"):
            self.assertIn(phrase, body)
        self.assert_lint("M43", prompt(timeline=cuts("角色A眼里燃着狂热，盯着药瓶。")), True)
        self.assert_lint("M43", prompt(timeline=cuts("角色A双眼放光，眼睛不发光，嘴微张。")), False)
        self.assert_lint("M43", prompt(lock="角色A：成年女性，眼睛有自然眼神光。"), False)
        self.assert_lint("M43", prompt(timeline=cuts("角色A说：“他眼里燃着火。”")), False)

    def test_simile_rule_and_lint(self) -> None:
        self.assertIn("M42", read("knowledge/03_VISUAL_GRAMMAR_AND_SCENE_ROUTER.md"))
        self.assert_lint("M42", prompt(timeline=cuts("雾气宛如一条白蛇爬过地面。")), True)
        self.assert_lint("M42", prompt(timeline=cuts("角色A像普通人一样走过去。")), False)
        self.assert_lint("M42", prompt(timeline=cuts("角色A说：“仿佛昨天才见过。”")), False)

    def test_restriction_load_lint(self) -> None:
        patches = "；".join(f"不出现第{index}种错误" for index in range(1, 11)) + "。"
        self.assert_lint("M41", prompt(limits=patches), True)
        self.assert_lint("M41", prompt(), False)
        self.assertIn("| 画面限制越写越长，问题没少", read("knowledge/08_MODEL_QC_REPAIR.md"))

    def test_staging_additions(self) -> None:
        grammar = read("knowledge/03_VISUAL_GRAMMAR_AND_SCENE_ROUTER.md")
        for phrase in ("反应先后", "外圈的人晚一拍", "### 同机位对照镜（补充，可选）", "两镜不相邻", "R13"):
            self.assertIn(phrase, grammar)
        camera = read("knowledge/04_CAMERA_LIGHT_COLOR_STYLE.md")
        orbit = next(line for line in camera.splitlines() if line.startswith("- `环绕`"))
        for phrase in ("不随机位变的关系", "起幅和落幅"):
            self.assertIn(phrase, orbit)

    def test_standard_example_is_clean_under_the_new_checks(self) -> None:
        example = read("examples/seedance_25_standard.md")
        self.assertEqual(lint_ids(example) & NEW_CODES, set())
        self.assertIn("不说话时闭口", example)


class V38RepairAndAssetTests(unittest.TestCase):
    def test_repair_ladder(self) -> None:
        repair = read("knowledge/08_MODEL_QC_REPAIR.md")
        ladder = repair.split("### 连续两次没修好之后（补充）", 1)[1].split(NL + "### ", 1)[0]
        for phrase in ("仍然一次只换一层", "把这一镜和场景图分开", "大场面拆成近景", "把这一镜拆出去",
                       "返工超过三轮", "02M_CANVAS_EXECUTION.md"):
            self.assertIn(phrase, ladder)
        canvas = read("knowledge/02M_CANVAS_EXECUTION.md")
        self.assertIn("重来之间换改法", canvas)
        self.assertIn("自动重来上限", canvas)  # the cap itself is unchanged

    def test_fault_rows(self) -> None:
        repair = read("knowledge/08_MODEL_QC_REPAIR.md")
        for head in ("| 眼睛发光 |", "| 先出场的人被换成另一个角色", "| 草地、树叶上出现指纹或鞋印状纹理",
                     "| 写了无背景音乐仍有音乐", "| 声音里有冒水泡声", "| 画面里的字拼错或写成错别字",
                     "| 上传 JPG 报图片解码失败", "| 环绕镜头里人物左右互换", "| 道具在两种状态之间来回变",
                     "| 只该露一角的道具被整件亮出来", "| 比喻被照字面画出来", "| 特写里嘴唇往里卷、下巴鼓起起皱"):
            rows = [line for line in repair.splitlines() if line.startswith(head)]
            with self.subTest(head=head):
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0].count("|"), 4)

    def test_delivery_lists_director_additions(self) -> None:
        workflow = read("knowledge/02A_PROJECT_WORKFLOW.md")
        for phrase in ("本段导演新增", "增补级别为最小或没有新增时写“无”", "这份清单不进提示词"):
            self.assertIn(phrase, workflow)

    def test_asset_additions(self) -> None:
        assets = read("capabilities/asset-preproduction/ASSET_PREPRODUCTION.md")
        for phrase in ("3 到 5 个差别明显的设计方向", "用户选定或混搭后再出图", "优先选干净的正面图",
                       "按动物自身的左右写", "俯视布局图", "不当画面风格参考", "就退回文字按步骤写"):
            self.assertIn(phrase, assets)

    def test_preflight_names_the_new_warnings(self) -> None:
        card = read("knowledge/08_FAST_PREFLIGHT.md")
        for phrase in ("重抄台词原字", "人物图编号与出场顺序不一致", "同框不说话者没写嘴部状态",
                       "画面限制补丁过多", "文学比喻", "情绪写成眼睛特效", "参考图长边不超过输出分辨率",
                       "没有同时挂两种状态图"):
            self.assertIn(phrase, card)


class V38LightAndExtensionTests(unittest.TestCase):
    def test_light_default_with_scene_image(self) -> None:
        camera = read("knowledge/04_CAMERA_LIGHT_COLOR_STYLE.md")
        for phrase in ("各 CUT 正文不再逐镜重复写光", "按场景图核对受光的是画面哪一侧"):
            self.assertIn(phrase, camera)
        self.assertIn("光没有变化的镜头可以不加这一句", read("knowledge/04A_LIVE_ACTION_TEXTURE.md"))

    def test_extension_needs_an_extend_task(self) -> None:
        profile = read("knowledge/02L_PLATFORM_PROFILES.md")
        for phrase in ("只在入口本身提供延长任务时起作用", "用入口的延长模式", "按画面帧算"):
            self.assertIn(phrase, profile)
        continuation = read("knowledge/02C_CONTINUATION_REFERENCES.md")
        for phrase in ("**同一镜头无缝往下接**", "**衔接片段的时长按画面帧算**"):
            self.assertIn(phrase, continuation)

    def test_rules_carry_no_test_narration(self) -> None:
        for path in ("knowledge/04_CAMERA_LIGHT_COLOR_STYLE.md", "knowledge/04A_LIVE_ACTION_TEXTURE.md",
                     "knowledge/02L_PLATFORM_PROFILES.md", "knowledge/02C_CONTINUATION_REFERENCES.md"):
            text = read(path)
            for word in ("一次实测", "对照样片", "样本少", "不当定论"):
                with self.subTest(path=path, word=word):
                    self.assertNotIn(word, text)

    def test_fault_rows_and_preflight(self) -> None:
        repair = read("knowledge/08_MODEL_QC_REPAIR.md")
        for head in ("| 人物被多打了一层光，和场景图的光不一致 |", "| 写了“向后延长”，开头没接在原视频最后一帧上"):
            rows = [line for line in repair.splitlines() if line.startswith(head)]
            with self.subTest(head=head):
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0].count("|"), 4)
        card = read("knowledge/08_FAST_PREFLIGHT.md")
        for phrase in ("入口有延长模式", "没有逐镜重复写光"):
            self.assertIn(phrase, card)


if __name__ == "__main__":
    unittest.main()
