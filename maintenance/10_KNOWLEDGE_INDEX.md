# Runtime Knowledge Index

维护索引，不默认加载。字符数为Unicode文本长度，不代表token数。

| 模块 | 字符数 |
| --- | ---: |
| [00_CORE_CARD](../knowledge/00_CORE_CARD.md) | 4105 |
| [02J_SHOT_CARD](../knowledge/02J_SHOT_CARD.md) | 2040 |
| [02K_PROJECT_SLOT](../knowledge/02K_PROJECT_SLOT.md) | 1782 |
| [02L_PLATFORM_PROFILES](../knowledge/02L_PLATFORM_PROFILES.md) | 1507 |
| [01_CORE_EXECUTION_CONTRACT](../knowledge/01_CORE_EXECUTION_CONTRACT.md) | 14535 |
| [01A_SCREENWRITER_HANDOFF](../knowledge/01A_SCREENWRITER_HANDOFF.md) | 3398 |
| [01B_PICTURE_WRITING](../knowledge/01B_PICTURE_WRITING.md) | 4663 |
| [02_REFERENCE_ROUTER_AND_LOCKS](../knowledge/02_REFERENCE_ROUTER_AND_LOCKS.md) | 9188 |
| [02A_PROJECT_WORKFLOW](../knowledge/02A_PROJECT_WORKFLOW.md) | 7411 |
| [02B_CHARACTER_BOARD](../knowledge/02B_CHARACTER_BOARD.md) | 1638 |
| [02C_CONTINUATION_REFERENCES](../knowledge/02C_CONTINUATION_REFERENCES.md) | 5079 |
| [02D_AUDIO_REFERENCES](../knowledge/02D_AUDIO_REFERENCES.md) | 1317 |
| [02E_MEDIA_EVIDENCE](../knowledge/02E_MEDIA_EVIDENCE.md) | 2883 |
| [02F_HIGGSFIELD_ASSET_PREPRODUCTION](../knowledge/02F_HIGGSFIELD_ASSET_PREPRODUCTION.md) | 1575 |
| [02G_IMAGE_CAPABILITY_FALLBACK](../knowledge/02G_IMAGE_CAPABILITY_FALLBACK.md) | 1890 |
| [02H_FEISHU_ASSET_WORKSPACE](../knowledge/02H_FEISHU_ASSET_WORKSPACE.md) | 4028 |
| [02M_CANVAS_EXECUTION](../knowledge/02M_CANVAS_EXECUTION.md) | 4366 |
| [03_VISUAL_GRAMMAR_AND_SCENE_ROUTER](../knowledge/03_VISUAL_GRAMMAR_AND_SCENE_ROUTER.md) | 15332 |
| [04_CAMERA_LIGHT_COLOR_STYLE](../knowledge/04_CAMERA_LIGHT_COLOR_STYLE.md) | 25565 |
| [04A_LIVE_ACTION_TEXTURE](../knowledge/04A_LIVE_ACTION_TEXTURE.md) | 2212 |
| [05_ACTION_PERFORMANCE_BODY_MECHANICS](../knowledge/05_ACTION_PERFORMANCE_BODY_MECHANICS.md) | 15913 |
| [05A_COMBAT_EXCHANGE_VARIANTS](../knowledge/05A_COMBAT_EXCHANGE_VARIANTS.md) | 8513 |
| [05B_COMBAT_BRIEF](../knowledge/05B_COMBAT_BRIEF.md) | 1687 |
| [05C_COMBAT_CHOREOGRAPHY](../knowledge/05C_COMBAT_CHOREOGRAPHY.md) | 19116 |
| [05D_ACTION_SCENE_PHYSICS](../knowledge/05D_ACTION_SCENE_PHYSICS.md) | 7732 |
| [05E_EXPRESSION_CUES](../knowledge/05E_EXPRESSION_CUES.md) | 3388 |
| [05F_MARTIAL_STYLES](../knowledge/05F_MARTIAL_STYLES.md) | 12205 |
| [05G_VEHICLE_CINEMA](../knowledge/05G_VEHICLE_CINEMA.md) | 8207 |
| [05H_CHILD_PET_PERFORMANCE](../knowledge/05H_CHILD_PET_PERFORMANCE.md) | 2366 |
| [05I_REGIONAL_ACCENTS](../knowledge/05I_REGIONAL_ACCENTS.md) | 5244 |
| [06_TIMELINE_EDITING_SOUND](../knowledge/06_TIMELINE_EDITING_SOUND.md) | 31835 |
| [06A_COMBAT_TIMING](../knowledge/06A_COMBAT_TIMING.md) | 4299 |
| [06B_TRANSITIONS_SOUND](../knowledge/06B_TRANSITIONS_SOUND.md) | 5327 |
| [07_STYLE_GENRE_FAMOUS_SCENE_COMPILER](../knowledge/07_STYLE_GENRE_FAMOUS_SCENE_COMPILER.md) | 8797 |
| [07A_PAINTING_HOMAGE_ROUTER](../knowledge/07A_PAINTING_HOMAGE_ROUTER.md) | 5266 |
| [08_FAST_PREFLIGHT](../knowledge/08_FAST_PREFLIGHT.md) | 7313 |
| [08_MODEL_QC_REPAIR](../knowledge/08_MODEL_QC_REPAIR.md) | 43609 |
| [STYLE_ROUTER](../knowledge/styles/STYLE_ROUTER.md) | 3621 |
| [bright-ensemble](../knowledge/styles/bright-ensemble/bright-ensemble.md) | 9989 |
| [campus-relationship](../knowledge/styles/campus-relationship/campus-relationship.md) | 8667 |
| [commercial-reversal](../knowledge/styles/commercial-reversal/commercial-reversal.md) | 9686 |
| [phone-vlog](../knowledge/styles/phone-vlog/phone-vlog.md) | 4874 |
| [folk-fantasy-realism](../knowledge/styles/folk-fantasy-realism/folk-fantasy-realism.md) | 19661 |
| [restrained-realism](../knowledge/styles/restrained-realism/restrained-realism.md) | 7317 |

## 内置功能资源

按02F、STYLE_ROUTER或02I触发加载；协议与脚本随Skill提供，角色板细则只有一份。

| 功能 | 文件 |
| --- | --- |
| 静态资产预制及模型路由 | [ASSET_PREPRODUCTION](../capabilities/asset-preproduction/ASSET_PREPRODUCTION.md) |
| 光影运镜表演规则反推 | [REFERENCE_RULE_EXTRACTION](../capabilities/reference-rule-extraction/REFERENCE_RULE_EXTRACTION.md) |
| 完整视频与音频取证 | [VIDEO_EVIDENCE_PROTOCOL](../capabilities/reference-rule-extraction/VIDEO_EVIDENCE_PROTOCOL.md) |
| 媒体脚本运行环境 | [RUNTIME](../capabilities/reference-rule-extraction/RUNTIME.md) |
| 演唱翻唱 | [COVER_PERFORMANCE](../capabilities/cover-performance/COVER_PERFORMANCE.md) |

## 可选飞书工作区资源

只在选择飞书协作时经02H按需读取；本地模式不加载或部署飞书环境。工作模式与规则来源的首轮合并询问由根入口维护。CLI、第三方飞书Skills与凭据独立安装，不随本包分发。

| 资源 | 字符数 | 读取条件 |
| --- | ---: | --- |
| [FEISHU_WORKSPACE_SETUP](../references/FEISHU_WORKSPACE_SETUP.md) | 7063 | 连接器/CLI发现、独立部署、配置授权、密码分享与验证 |
| [FEISHU_BASE_LAYOUT](../references/FEISHU_BASE_LAYOUT.md) | 6311 | 建表映射、修订、关联、视图及专用附件上传下载 |
| [FEISHU_SCREENPLAY_SYNC](../references/FEISHU_SCREENPLAY_SYNC.md) | 2824 | 编剧定稿与采用改稿、当前多批版本、共同工作区恢复及导演交接 |
| [feishu-base-blueprint](../assets/feishu-base-blueprint.json) | 8774 | 创建或增补四表结构时转换为实际请求 |
| [plan_feishu_sync](../scripts/plan_feishu_sync.py) | 16572 | 本地同步计划；计划本身不证明云端已执行 |

## 演唱翻唱

- [02I翻唱接口](../knowledge/02I_COVER_PERFORMANCE.md)：纯演唱与剧情内唱词的条件路由；翻唱能力随包内置并只在本仓库维护，背景配乐不触发；默认采用导演统一五栏。
