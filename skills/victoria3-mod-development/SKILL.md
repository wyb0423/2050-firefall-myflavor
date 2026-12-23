---
name: victoria3-mod-development
description: 开发、审查和排查 Victoria 3（维多利亚 3）Mod，处理 Paradox Script、版本适配、Mod 冲突和游戏内异常。起草、润色或审校事件、日志条目、选项、按钮和提示的中文或英文文案。设计或审查界面、窗口和富文本样式时，主动查阅视觉校准资料与实机截图。纯玩法讨论无需使用。
---

# Victoria 3 Mod 开发

以用户指定的版本和 Mod 组合为准。涉及版本差异或实装且未指定版本时，查安装目录下 `launcher/launcher-settings.json` 的 `rawVersion`。下文示例按 **1.15.3** 核对。

项目约定和测试入口看目标仓库的 `AGENTS.md`、`README.md`。原版字段和用法从 `game/common/` 对应目录的 `.md` 和同类脚本查起。只查与问题有关的部分。

写作、润色或审校先看[事件与日志写作](references/event-and-journal-writing.md)。草案依据已知设定起稿，已有内容对照脚本分支与双语原文。项目的世界观、术语和样式约定优先。

涉及界面设计、排版或显示异常时，先按[视觉校准](references/visual-calibration.md)定位样本，打开对应实机原图，结合控件源码判断。日志与事件先对照原版和 Victorian Century 的相近实例，查看操作前后的变化，再用实验室样本核查控件细节。只改触发条件或数值时可跳过。

| 遇到的问题 | 从哪里查 |
| --- | --- |
| 升级后改了什么、谁覆盖谁、旧档是否受影响 | [版本与兼容性](references/research-and-compatibility.md) |
| 触发器和效果支持哪些作用域、文本为什么报错 | [脚本文档与本地化](references/paradox-script-patterns.md) |
| 事件何时触发、日志条目（JE）如何结束、AI 如何选目标 | [事件、进度条、修正与 AI](references/modifiers-events-and-ai.md) |
| 建筑可选哪些生产方式、切换会改变什么 | [建筑与生产方式](references/production-method-management.md) |
| 改动没生效、报错来自哪里、生成结果是否可信 | [诊断与验证](references/diagnostics-and-validation.md) |
| 找不到 macOS 的游戏、创意工坊或日志目录 | [macOS 路径](references/macos-development.md) |
| 需要 Community Mod Framework 的组件或脚本 | [CMF 技能](../victoria3-cmf/SKILL.md) |

默认用静态检查和已有日志验证。只有用户明确要求或同意时才启动游戏。说明证据能确认什么、哪些表现仍待实机验证。
