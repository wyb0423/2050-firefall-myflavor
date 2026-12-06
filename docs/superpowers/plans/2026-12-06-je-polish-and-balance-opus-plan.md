# FFPA 日志视觉与样式精修 — Opus 样式执行计划

日期：2026-12-06  
执行者：Opus（GUI 视觉排版、进度条风格对标 VC 图 4、横幅右上角图标精修、危机分区视觉层次与样式一致性）  
前置条件：Codex 已完成 [2026-12-06-je-polish-and-balance-codex-plan.md](2026-12-06-je-polish-and-balance-codex-plan.md) 并通过静态回归测试  
视觉基准：用户提供的 Victorian Century 截图（图 1 穆赫塔尔制度、图 4 崇高之门）及 [docs/agent-style-guide.md](../../agent-style-guide.md)

---

## 1. 角色边界与文件范围

- **Opus 负责**：`gui/` 布局与视觉细节、进度条条面与悬浮排版格式、`gui/ffpa_textformatting.gui` 样式协调、按钮冷却尾注与危机分区标题的视觉规范化，以及确保所有改动通过 `validate_localization.py` / `check_cmf_presentation.py` / `check_cmf_project_views.py` / `check_usa_journal_presentation.py`。
- **Opus 不做**：不修改游戏机制、触发条件、冷却数值或存档变量；不做全仓「复归」大规模正文文学改写（交由第 3 步 Gemini 统一审校）。

---

## 2. 视觉打磨清单（逐项对标图 1 与图 4）

### 2.1 顶部横幅右上角常驻/动态 Buff 区（对标图 1）
检查 Codex 在 `gui/ffpa_eastern_mediterranean_cmf.gui` 与 `gui/ffpa_usa_journal_presentation.gui` 中实现的全部 `custom_widget_container_je_icon` 横幅组件：
- **构图对齐**：与 CMF `com_gui_journal_entry.gui` L207–310 保持像素级一致：
  - 横幅尺寸 `560 × 120`、群组插画 `alpha = 0.65` + `top_illu_properties`；
  - 中央 `120 × 120` `round_frame_dec.dds` 内嵌 `100 × 100` `[JournalEntry.GetIcon]`；
  - 右侧 Buff 容器 `parentanchor = vcenter|right`，`margin = { 10 10 }`，`margin_right = 30`，图标 `35 × 35`、`spacing = 5`、`wrap_count = 4`、`using = tooltip_se`；
  - 底衬使用 `fade_left_simple`（`margin_right = 10`），并核对**当某条日志当前没有任何激活修正时，整个右侧 `flowcontainer` 及其 `fade_left_simple` 底框完全隐藏**，避免横幅右侧出现空黑影。
- **视觉清爽度**：核对所有原生 `modifiers_while_active` 与动态横幅日志，确认已不存在任何挂在横幅下方 `custom_widget_container_1` 的悬空图标行。

### 2.2 全仓进度条视觉对齐 VC 图 4（核心打磨项）
对照图 3（旧样式：整行下划线 + `0.00/3` + 暗沉平铺）与图 4（VC 样式：`宫廷不满度：27.59% (137.9/500)` / `高门权威：100.00% (500.0/500)`）：
1. **彻底消除条面整行下划线**：
   - 核查全仓进度条 `desc`（`ffpa_journal_forecasts_l_*.yml`、`ffpa_permanent_governance_l_*.yml`、`ffpa_eastern_mediterranean_cmf_l_*.yml`、`ffpa_north_american_*_l_*.yml`），禁止用 `#tooltippable` 包裹整条标题和数字；
   - 保留清晰、零下划线的条面阅读层级：
     - **常规百分比/数值条**（共同体、TUR 簿册、TUR 首都储备、BYZ 权门压力、USA 信用与风险、USA 市场/工业/政治/前身连续月数）：
       - 简中：`名称：#v [JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)|%]#!（[JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)|0]/上限）`（小数变化类如权门压力、簿册平衡、共同体加速轴用 `|1`，纯整数月数如 `42/180`、`6/12` 用 `|0`，严禁出现 `.00`）；
       - 英文：`Name: #v [JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)|%]#! ([JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)|0]/Max)`（小数类用 `|1`）。
     - **BYZ 7 条战区警告进度条**（`default_bad = yes`）：
       - 简中：`已过月数：#v [JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)|%]#!（[JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)|0]/180）`（各战区对应 `120 / 144 / 180`）；
       - 英文：`Elapsed: #v [JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)|%]#! ([JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)|0]/180)`。
     - **BYZ《罗马人的公共体》三支柱稳固度条**（`default_green = yes`，`0–100`）：
       - 按四态给出醒目且统一的色阶与短标签：
         - 完好：`公共权威：#p 完好#!（100%）`
         - 警告：`公共权威：#O 警告#!（稳固 X/12）`（法统在紫袍路线下为 `/15`）
         - 破裂：`公共权威：#n 破裂#!（0%）`
         - 修复中：`公共权威：#v 修复中#!（X/6 月）`
       - 英文对称使用 `#p Intact#!` / `#O Warning#!` / `#n Broken#!` / `#v Repairing#!`。
2. **打磨悬浮提示可读性**：
   - 核对条身原生 `GetPeriodicProgressBreakdown` 与 `> 推进条件` 折叠区中的因子标签，确保无重复数字、无乱码、`#P`/`#N`/`#grey` 语义一致，且在常态下不再让人困惑于“当前无进度”却看不到原因。

### 2.3 危机计时独立分区（`custom_widget_container_4`）视觉规范
针对 5 条常驻日志新增的 `custom_widget_container_4` 条件危机区：
- **常态零占位**：未触发危机时，`visible` 必须挂在最外层容器上，不产生额外 `margin` / `spacing` 空行。
- **触发态醒目且克制**：
  - 顶部 `icon` 分割线（`gfx/interface/dividers/divider_clean.dds`，宽度 `504`）；
  - 分区标题使用深色色板警示风格（如 `#N` 粗体或 `#ffpa_section_header` 配合警示语义，保持与全仓 `gui/ffpa_textformatting.gui` 统一，严禁使用已停用的 `#ffpa_ink_*`）；
  - 每条危机条复用原生 `bad_progressbar_horizontal`（`size = { 504 30 }`，`margin_left = 10`），条面采用与 VC 图 4 一致的格式：`危机名：#v 百分比#!（当前/上限 月）`（整数 `|0`）；
  - 多条危机同时触发时，条间 `spacing = 4`，避免像旧图 3 那样紧贴成一团。

### 2.4 按钮与提示视觉一致性复核
- 核对所有被 Codex 调整过冷却的按钮 `_desc` 与 tooltip，维持 [docs/agent-style-guide.md](../../agent-style-guide.md) §2.2 的视觉密度（1–2 句 `#lore` + 必要时极短一行 `#ffpa_sub_note` 或换行尾注），不把原生效力表抄回按钮描述。
- 核对全仓本地化 `#ffpa_ink_*` 引用仍保持为 `0`，所有新增/改动富文本标签严格闭合。

---

## 3. 验收标准
- `python3 tests/validate_localization.py` PASS；
- `python3 tests/check_cmf_presentation.py`、`python3 tests/check_cmf_project_views.py`、`python3 tests/check_usa_journal_presentation.py`、`python3 tests/check_visible_variable_conditions.py` 全部 PASS；
- `git diff --check` 无空白错误；
- 交付简短视觉变更清单（标出任何需要 Gemini 在文本阶段配合润色的标题或提示键）。
