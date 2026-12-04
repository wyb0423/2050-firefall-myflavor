# FFPA 全仓日志表现、进度条、条件封装与事件窗口整治计划（Codex-Executor 后端与 GUI 结构落地篇）

> **日期**：2026-12-05  
> **执行分工（严格边界）**：
> - **`codex-executor`（本计划）**：负责全部**后端脚本逻辑、GUI 布局骨架、原生进度条切换、危机进度条、效果图标容器、原生 `outcome` 绑定、全仓裸变量封装、事件 `gui_window` 收口及自动化测试**。新增或变动的本地化键只需填入结构准确、事实无误的清晰基线文本，确保全部检查通过；
> - **Opus（[配套视觉与文本篇](2026-12-05-je-ui-and-event-window-cleanup-opus-plan.md)）**：负责全部**文案美学、按钮 `_desc` 精简润色、全仓 `#ffpa_ink_*` 回收为深色视觉重点标识、富文本层次与风格统一**。
> - **编写原则**：本计划中**涉及视觉布局与 GUI 承载结构的实现方式已对照本地 CMF 源码与 Victorian Century（`3219394272`）源码核实写明**，防止实现跑偏；纯后端触发器/状态机/测试组织细节交由模型自主择优实现。  
> **工程红线**：全程遵守 [AGENTS.md](../../../AGENTS.md)（严格 `country_definition` 排他门控、旧档兼容、不手改生成器产物、UTF-8 BOM、双语键 100% 同步、本机不启动游戏）。

---

## 0. 全局视觉总则与全仓排查范围

本次整改源自 BYZ 实机截图反馈，但相同问题普遍存在于**东地中海（BYZ / TUR / 15 项地区建设）与北美（15 前身 / USA）**全部同类日志、按钮、决议与事件中。执行时必须做**全仓系统排查与统一落地**，绝不只修单一截图对应的日志。

### 目标日志面板的纵向视觉结构（对齐 V3 原版 & Victorian Century）

```text
┌──────────────────────────────────────────────────────────────────────┐
│ [返回]             日志标题 / 日志组副标题         [当前效果图标(35x35)] [X] │ ← 顶栏右上角：仅放紧凑图标，悬浮看明细
├──────────────────────────────────────────────────────────────────────┤
│  简明状态栏（status_desc，1–2 句）                                      │
├──────────────────────────────────────────────────────────────────────┤
│  [按钮 1]              [按钮 2]                                       │ ← 按钮区（悬浮 _desc 精简，下方由原生
│  [按钮 3]              [按钮 4]                                       │    效果区自动展示 buff 与时长）
├──────────────────────────────────────────────────────────────────────┤
│  多阶段进度格（仅多阶段日志）+ 清晰指向与当前阶段门槛指引                  │ ← 方向准确，悬浮阶段格可看各阶段门槛
├──────────────────────────────────────────────────────────────────────┤
│  主进度条（原生绿条 / 红条 / 双边平衡条）                                │ ← 脱离坏掉的 ffpa_cmf_progress_bars.gui
│  危机进度条（原生红条，替代原“危机计时”文字块）                           │    走 V3 原生渲染，悬浮显示逐行因子与合计
├──────────────────────────────────────────────────────────────────────┤
│  叙事正文（GetReason：纯粹的历史叙事区）                                 │ ← 彻底清零当前效果墙、失败两案全文、
│                                                                      │    阈值说明书与完成后奖励剧透表
├──────────────────────────────────────────────────────────────────────┤
│  完成条件 / 失败条件（原生 outcome 触发区，零裸变量、零外部键劫持）         │ ← 全部 has_variable / var: 已封装
│  完成结果 / 失败结果（原生 outcome 效果区，悬浮事件名查看详细奖惩）         │ ← 详细后果回归原生事件/结果悬浮
└──────────────────────────────────────────────────────────────────────┘
```

---

## 1. 视觉结构 A：进度条彻底切换回 V3 原生渲染（含绿/红配色与逐行悬浮）

### 已实锤的底层根因（已核对 CMF `com_gui_journal_entry.gui:496–600` 与 VC `joi_tur_scripted_progress_bars.txt`）
1. **为什么之前悬浮窗出现 `公民包容 /60`（缺值）+ 中间大片空白 + `预计每月变化：` 后为空？**
   - 此前各 JE 挂载了 `widget = { gui = "gui/ffpa_cmf_progress_bars.gui" ... container = "com_custom_widget_container_scripted_progress_bars" }`，覆盖并**禁用了 V3 原生进度条渲染器**；
   - 该自定义 GUI 把 `tooltip` 绑到了 `[ScriptedProgressBar.GetDesc]`，而 `ScriptedProgressBar.GetDesc` 在引擎本地化阶段**无 `JournalEntry` GUI 上下文**，导致 `[JournalEntry.GetCurrentBarValue(...)]` 与 `[JournalEntry.GetCountry.GetCustom(...)]` 全部解析为空字符串，撑出大片空白。
2. **为什么之前权门压力条本应是红色却显示成蓝色？**
   - `gui/ffpa_cmf_progress_bars.gui` 将 `blockoverride "progresstexture"` 写在了外层 `flowcontainer`，未能穿透 `item = { ffpa_cmf_bar = { com_progressbar_base = {} } }`，全部退回了蓝色默认贴图。
3. **Victorian Century 奥斯曼“高门权威”日志的实际实现机制（源码实证）**：
   - **不覆盖 `com_custom_widget_container_scripted_progress_bars`**，直接由 V3 / CMF 原生容器渲染：
     - `default_green = yes` → 自动渲染原生 `green_progressbar_horizontal`（**绿色条**）；
     - `default_bad = yes` → 自动渲染原生 `bad_progressbar_horizontal`（**红色条**）；
     - `double_sided_gold = yes` / `double_sided_bad = yes` → 原生双边平衡条；
   - 原生模板中：**条面文字**用 `textbox { text = "[ScriptedProgressBar.GetDesc]" }`（以及绿条右侧的 `GetSecondDesc`），此处处于 GUI 上下文，可安全显示 `名称：#v 百分比#!（当前值/上限）`；
   - 原生模板中：**鼠标悬浮提示**绑定 `tooltip = "[ScriptedProgressBar.GetPeriodicProgressBreakdown]"`，直接由脚本中 `scripted_progress_bar` 的 **`monthly_progress = { ... }`** 块原生渲染绿/红逐行因子清单与每月合计！

### 明确落地实现方案
1. **移除破损的进度条 GUI 覆写**：
   - 从全部东地中海共同体与常驻治理 JE 中移除 `widget = { gui = "gui/ffpa_cmf_progress_bars.gui" ... container = "com_custom_widget_container_scripted_progress_bars" }`（同步核查北美/USA 进度条，确保全部采用原生有效渲染，无空值与空行）。
2. **明确配色分类**：
   - **绿色条（`default_green = yes`）**：BYZ/TUR 共同体三轴、TUR 首都粮仓储备、正向累积类进度条；
   - **红色条（`default_bad = yes`）**：BYZ 权门压力条、公共体支柱异常/受损条、**以及全部新增的危机倒计时进度条**；
   - **平衡条（`double_sided_gold = yes` 或清晰分段原生条）**：TUR 帝国簿册 0–100 平衡条（须明确标示 35–65 平衡区）。
3. **补全全部 `monthly_progress` 逐行因子 + 核验“未生效显示 `+0`”**：
   - 在每条 `scripted_progress_bar` 定义中写出完整的逐行影响因素（每个影响因素独立一条，砍掉原来的一大坨段落文字说明）：
     - 生效的有利因子以绿色正/负数字呈现，不利因子以红色数字呈现；
     - **关于“未生效显示 `+0`”要求**：请核实 V3 1.15 原生 `monthly_progress` 对 `value = 0` 条目的行为——若原生支持显示 `0`，则直接写 `else = { add = { desc = "..." value = 0 } }`；若引擎自动隐藏 `value = 0` 行，可在原生 `GetPeriodicProgressBreakdown` 外通过安全的 GUI `tooltipwidget` / `tooltip` 拼接（使用原生有效作用域，**严禁再在 `ScriptedProgressBar.GetDesc` 中写 `[JournalEntry...]`**）实现“每项因素一行，未生效显示 `+0`，生效按红/绿显示，底部给合计”的精确视觉效果，并在测试与交接报告中说明最终采用的引擎机制。
4. **危机倒计时升级为原生红色危机进度条**：
   - 删除所有日志中的“危机计时·最近结算”文字标题行及 `*_cmf_crisis` 文本块（`custom_widget_container_4`）；
   - 将原纯文本危机计数改为 `default_bad = yes` 的原生红色 `scripted_progress_bar`（由月度逻辑同步计数并配 `monthly_progress` 展示触发条件）：
     - BYZ《军役户与权门》：`压力达到100 (0/6)`、`压力至少90 (0/18)` 两条红色危机条；
     - BYZ《罗马人的公共体》：`三柱皆破 (0/6)`、`两破一警 (0/12)` 两条红色危机条；
     - TUR《帝国簿册》与《面包与首都》：对应极端/断粮/饥荒危机倒计时同步改造为红色危机条；
     - 同步排查 USA《联邦的承诺》的危机计时表现，保持全仓视觉一致。

---

## 2. 视觉结构 B：当前效果上移至日志右上角图标 + 悬浮显示明细

### 明确落地实现方案（对照 `com_gui_journal_entry.gui:263–309`）
- **彻底清空** `custom_widget_container_2` 中所有居中大段文字效果块（`ffpa_byz_pressure_cmf_summary`、`ffpa_byz_public_cmf_summary`、`ffpa_tur_register_cmf_summary`、`ffpa_tur_capital_cmf_summary` 以及北美同类 `ffpa_usa_ui_governance_effects` 等纯文字效果墙），并清除 `custom_widget_container_5` 中的“工程期间加成”纯文字块。
- **改为原版/VC 风格“日志右上角 `35×35` 效果图标 + 鼠标悬浮查看详情”**：
  1. **静态/绑定 JE 生命周期的修正**：优先直接使用 V3 原生 `modifiers_while_active = { ... }`，引擎会自动在日志顶栏右上角显示 `35×35` 图标并自带原生悬浮提示。
  2. **随档位/状态动态切换的国家或州修正**（如权门 5 档、公共体 3 支柱完好、TUR 簿册/粮仓档位、东色雷斯施工加成、USA 信用/风险档位）：
     - 首先核对 V3 1.15 原生 `scope:journal_entry = { add_modifier / remove_modifier }` 是否既自动显示在 JE 顶栏右上角 `JournalEntry.GetTimedModifiers` 又正确作用于国家且不破坏既有旧档 modifier 检查；
     - 若需保持原有 country-scoped / state-scoped modifier 以确保旧档与数值完全兼容，则提供一个**极简无文字的紧凑图标栏（`hbox`，`35×35` 图标，右对齐贴近顶栏或状态栏右上，零纯文字数值段落）**，每个图标直接复用原版修正图标贴图并绑定 `tooltip = "[TimedModifier.GetTooltip]"`（或对应静态修正的原生格式悬浮 tooltip），视觉上与原版/VC 右上角效果图标保持高度一致。

---

## 3. 视觉结构 C：完成与失败详细结果移出正文，收归原生 `outcome` 悬浮

### 明确落地实现方案
- **彻底删除**挂在 `custom_widget_container_4 / 5` 的所有剧透式结果文字墙：
  - 四项常驻治理里的“若治理失败·两案择一 / 权门协约 / 没收权门特权”等整屏失败文字；
  - 《重建新罗马》《两洲之门》《重建安纳托利亚》、共同体、TUR 三路线与三项工程、8 条边疆前线、7 场 BYZ 复归战役等全部 `*_cmf_outcomes` 奖励剧透文字块。
- **全部回归 V3 原生 `outcome` 机制**：
  - 在各 JE 的成功/失败 `outcome` 块中，保持原生 `effect = { trigger_event = { id = ... } }`，并配置清晰简洁的原生 **`event_outcome_desc`**（或规范的 `show_as_tooltip` / `custom_tooltip` 指向事件效果预览），让日志底部完成/失败区干净显示“将触发事件：《XXX》”，**玩家鼠标悬浮至事件名或结果行上即可展开查看全部选项与具体奖惩**（与原版 V3 和 Victorian Century 完全一致）。
- （15 项地区建设与北美《州界之间》的**逐州建筑进度定位清单**对操作有实用价值，保留逐州进度定位，但把其中冗长的静态奖励文字表同样精简或收归完成结果悬浮。）

---

## 4. 视觉结构 D：多阶段进度格与前进指引修正

### 明确落地实现方案
- 针对 `je_ffpa_byz_military_households_v1` 的 `ffpa_byz_cmf_reform_phases`（以及全仓同类阶段格如 `ffpa_usa_journal_presentation.gui`）：
  1. **修正方向错误**：阶段格位于按钮区下方（`custom_widget_container_3`），文案中严禁再写“通过下方按钮启动”——要么明确指明“通过上方《重编帝国军役户籍》/《清丈田产与军役》/《设立帝国军需与退伍安置院》按钮启动”，要么将阶段格调至按钮区上方（`custom_widget_container_2`）使“通过下方按钮启动”名副其实（**推荐将阶段格放到 `custom_widget_container_2` 紧贴按钮上方，视觉阅读顺序为：状态 → 当前阶段与门槛指引 → 按钮，最符合直觉！**）。
  2. **给阶段格补齐清晰的前进指引与悬浮提示**：
     - 阶段格下方用 **1 行紧凑状态提示**明确指出当前处于第几阶段、下一步要点击哪个按钮以及核心门槛是否已达标；
     - 为 3 个阶段格各自绑定 `tooltip`，鼠标悬浮任一阶段格即可清晰看到该阶段的完整前置条件与改革成果。

---

## 5. 架构模块 E：全仓彻底清零裸 `has_variable` 与 `var:` 数值比较

### 已实锤根因
- 全仓按钮（`ffpa_permanent_governance_buttons.txt`、`ffpa_byzantine_restoration_buttons.txt`、`ffpa_north_american_buttons.txt`、`ffpa_north_american_economy.txt`）、决议、JE `possible`/`outcome` 与 `scripted_triggers` 中大量裸露 `has_variable`（渲染为“国家有相关变量 / 国家没有相关变量”）与裸 `var:... = / < / >= N`（被玩家加载栈中其他 Mod 误覆盖通用键，劫持渲染为“文化永远不会真正停止变化（100次年度事件）……”）。

### 明确要求
- **全仓所有玩家可见条件路径**（JE `possible`/`outcome`、按钮 `possible`、决议 `possible` 及其展开的全部 `scripted_trigger`）严禁裸露任何 `has_variable` 或 `var:` 比较：
  - 纯内部状态门控（如 `stage = 0`、防重入/非进行中标记）放入 `hidden_trigger`；
  - 玩家需知晓的真实条件统一用 `custom_tooltip` 封装，产出干净可读的短句。
- **新增全仓自动化静态扫描测试**：递归展开全部面向玩家的 `possible` / `outcome` 触发树，凡发现未受 `hidden_trigger` / `custom_tooltip` 保护的 `has_variable` 或 `var:` 比较立即报错，永久杜绝复发。

---

## 6. 视觉模块 F：事件窗口精确收口（撤回信纸与电报，严控超事件）

| 窗口层级 | `gui_window` 设置 | 精确适用范围 |
|---|---|---|
| **默认主力（绝大多数事件）** | **删除 `gui_window` 字段**（V3 原版默认窗） | **全部**原 `com_event_window_letter_paper`、`com_event_window_letter_image`、`com_event_window_telegram` 事件；全部常驻治理危机/改革事件；全部战后安置、北美政治/经济/前身事件；《新罗马国本大议》《帝国军制大典》《现代希腊》、TUR 三路线终局、除极少数外的所有单战区事件。 |
| **少量精选宽屏（供实机试看）** | `event_window_widescreen_classic` | 仅保留极少数核心跨省大会或重大战区大捷（建议控制在 5–8 个以内，如 `ffpa_flavor.39` 御前复归会议、`ffpa_flavor.45` 重返七丘之城、`ffpa_flavor.2` TUR 重建后国家道路、`ffpa_flavor.30–.33` 西方整合大会），供用户实机检验观感。 |
| **极少数史诗里程碑（严控）** | `event_window_superevent_modern` | 仅保留 **2–4 个真正改写历史版图级的终极里程碑**：`formation.3`（BYZ 成立《紫凤凰重生》）、`ffpa_flavor.65`（BYZ 全 7 战区终局《重铸地中海秩序》），以及可选的 `ffpa_flavor.3` / `ffpa_flavor.7`（奥斯曼/罗马共同体终局）；其余超事件全部降回默认窗。 |

---

## 7. 交付与交接清单（对接 Opus 样式/文案阶段）

1. **按钮 `_desc` 占位精简**：新增/变动的按钮文案不复述下方原生 `效果：` 已展示的 buff 数值与持续时长，留给 Opus 统一做 `#lore` 精炼润色。
2. **测试更新与全套验证**：
   - 更新受 GUI/窗口/展示断言影响的既有测试（`check_cmf_presentation.py`、`check_usa_journal_presentation.py`、`check_usa_event_presentation.py`、`check_cmf_project_views.py` 等），使其对齐新视觉规范；
   - 运行 `validate_localization.py`、`generate_cmf_project_widgets.py --check`（若改动生成器）、全部模块回归测试、**新增的全仓裸变量静态检查**与 `git diff --check`。
3. **产出交接清单 `tests/ui_cleanup_v3_localization_keys.md`**：
   - 清晰列出：全部新增/改动的本地化键、变更后的事件窗口清单、全仓仍含 `#ffpa_ink_*` 需 Opus 回收为深色高光的键、以及全仓需 Opus 瘦身润色的按钮 `_desc` 与 `custom_tooltip` 清单；
   - 本机不启动游戏，明确列出静态已验项与待进游戏实机目视确认项。
