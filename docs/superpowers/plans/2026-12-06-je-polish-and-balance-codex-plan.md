# FFPA 日志表现精修与常驻冷却平衡 — Codex 逻辑与结构实现计划

日期：2026-12-06  
执行者：Codex（逻辑、机制、脚本结构、GUI 容器骨架与回归测试）  
上游依赖：无（本计划为三阶段流水线的第 1 步；完成后依次交由 Opus 执行视觉/样式精修、Gemini 执行文本/术语重写）  
目标环境：Victoria 3 `1.15.*` + Firefall + Tech & Res + CMF `1.68.1`

---

## 0. 已核实的引擎事实与约束（必读）

以下结论均已在本机 CMF `3385002128/gui/com_gui_journal_entry.gui`、Victorian Century `3219394272` 及本仓源码中核实，实现时必须以此为准，不得猜测：

1. **顶部横幅右上角 Buff 位（对齐 VC 图 1）**：
   - `com_gui_journal_entry.gui` L207–310 中，原版 `modifiers_while_active` 渲染在 **120px 顶部横幅内部右侧**（`parentanchor = vcenter|right`，`margin_right = 30`，自带 `fade_left_simple` 渐变底框，`35×35` 图标，`spacing = 5`，`wrap_count = 4`）。
   - 当前仓库把图标挂在 `custom_widget_container_1`（L379），该容器位于横幅**下方**，导致图 2/图 3 的图标孤零零悬在横幅底下的空白区。
   - 当 JE 挂载 `custom_widget_container_je_icon`（L200–205）时，CMF 会隐藏默认横幅（L209），由该 widget 接管 120px 横幅绘制；而未声明 `modifiers_while_active` 的 JE 其 `JournalEntry.GetTimedModifiers` 为空，L321 的 `ALT` 槽也会自动隐藏。
2. **危机条与主进度条分离槽位（对齐图 3 改造要求）**：
   - `com_gui_journal_entry.gui` L496–629 会将 JE 声明的所有 `scripted_progress_bar` 连续排在一个 `flowcontainer` 中，引擎不支持按条件隐藏单个 `scripted_progress_bar`。
   - `com_gui_journal_entry.gui` L765–770 的 `custom_widget_container_4` 正好位于原生进度条与折叠区 `> 推进条件` 之下、正文 `GetReason` 之上。
   - 全仓 5 条常驻日志的 10 项危机倒计时均已有权威国家变量（`*_months_v1`），无需依赖 `scripted_progress_bar` 存储状态。将其移出 JE 的 `scripted_progress_bar` 列表、改为挂在 `custom_widget_container_4` 的只读条件组件即可实现“**平时完全隐藏不占高，计数 >0 或进入危险态时在下方弹出带分割标题的红色危机区**”。
3. **进度条文本与原生绑定（对齐 VC 图 4）**：
   - VC 图 4 的原生进度条 `desc` 直接使用 `[JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)|%]` 与 `[JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)|1]`（无需把整条标题塞进 `#tooltippable` 造成全行下划线）。
   - **严禁**再覆写 `com_custom_widget_container_scripted_progress_bars`（会导致红条变蓝与作用域异常）。
4. **工程硬红线**：
   - 保留所有既有 `_v1` / `_v2` 存档变量、事件 ID 与完成标志语义，不破坏旧档；
   - 全仓可见条件树保持零裸变量（`tests/check_visible_variable_conditions.py` 必须 100% PASS）；
   - 不启动游戏；改动完成后跑通全套 `tests/` 回归。

---

## 1. 任务一：将常驻/动态 Buff 图标统一移入顶部横幅右上角并修复撞图

### 现存问题
- 全仓 16 条日志（东地中海 10 条 + 北美/USA 6 条）将修正图标挂在 `custom_widget_container_1`，实机（图 2、图 3）显示在横幅外侧下方空白处，破坏构图。
- 部分修正同框撞图或失语义：
  - `ffpa_byz_restoration_campaign_mobilization_v2` 使用了普通绿旗 `modifier_flag_positive.dds`（`_v1` 原用 `modifier_rifle_positive.dds`）；
  - `ffpa_byz_public_law_intact_v1`、`ffpa_byz_public_welfare_intact_v1`、`ffpa_byz_public_recognition_intact_v1` 全部共用 `modifier_statue_positive.dds`（图 3 出现三个一模一样的绿色雕像）。

### 所需效果与明确布局实现规范
1. **彻底清空全部 16 条日志上的 `custom_widget_container_1` 图标挂载**，改为以下两种原生等效路径：
   - **路径 A（严格与日志生命周期一致且无动态倍率的静态国家修正）**：优先直接改用原生 `modifiers_while_active = { ... }`（如 `je_ffpa_tur_porte_charter`、`je_ffpa_tur_second_foundation`、`je_ffpa_tur_directorate`、USA `je_ffpa_na_union_agenda_v1` 中如严格符合则沿用；注意不得改变任何既有倍率、时长或对前身/USA 的条件隔离——凡有条件隔离或动态倍率的走路径 B）。
   - **路径 B（动态档位切换、限时费用/惩罚、州级修正、带路线倍率的动员等）**：在 `gui/ffpa_eastern_mediterranean_cmf.gui` 与 `gui/ffpa_usa_journal_presentation.gui` 中，通过 `custom_widget_container_je_icon` 挂载标准横幅模板，**必须严格按以下布局结构实现**（与 `com_gui_journal_entry.gui` L207–310 对齐，后续由 Opus 做微调打磨）：
     - 外层 `widget`：`size = { 560 120 }`、`parentanchor = hcenter`；
     - 群组背景图：`background` 绑定 `visible = "[JournalEntry.GetType.GetGroup.HasIllustration]"`、`texture = "[JournalEntry.GetType.GetGroup.GetIllustration]"`、`using = top_illu_properties`、`alpha = 0.65`；
     - 居中圆章区：`widget { size = { 250 120 } parentanchor = hcenter }`，内含 `120×120` `round_frame_dec.dds` + 居中 `100×100` `[JournalEntry.GetIcon]` + 原版 `JournalEntry.IsProgressing` 右侧绿勾；
     - Debug ID：`textbox { visible = "[InDebugMode]" raw_text = "DEBUG_JOURNAL_ENTRY_ID" ... }`；
     - **右侧常驻/动态 Buff 图标区**：`flowcontainer`，`parentanchor = vcenter|right`，`margin = { 10 10 }`，`margin_right = 30`，`spacing = 5`，`wrap_count = 4`，`ignoreinvisible = yes`，`background = { using = fade_left_simple margin_right = 10 }`；**外层 `visible` 必须仅在至少一个图标有效时为真**（避免无 Buff 时横幅右侧出现多余暗条）；内部图标沿用 `size = { 35 35 }`、`using = tooltip_se` 与原生 `TimedModifier.GetIcon` / `GetTooltip`。
2. **修复修正图标撞图**：
   - `ffpa_byz_restoration_campaign_mobilization_v2` 改用 `gfx/interface/icons/timed_modifier_icons/modifier_rifle_positive.dds`；
   - `ffpa_byz_public_law_intact_v1` 改用 `modifier_documents_positive.dds`；
   - `ffpa_byz_public_welfare_intact_v1` 改用 `modifier_coins_positive.dds`（或原版已核验民生正向图标）；
   - `ffpa_byz_public_recognition_intact_v1` 保留 `modifier_statue_positive.dds`；
   - 顺带核对 `ffpa_usa_*`、`ffpa_tur_*` 同框修正是否存在无意义撞图，如存在则按原版语义图标区分。

---

## 2. 任务二：危机/破裂进度条独立分区 + 常态隐藏 + BYZ 三支柱重构 + 战区警告条

### 现存问题
- 5 条常驻日志（BYZ 公共体、BYZ 权门、TUR 簿册、TUR 首都、USA 联邦承诺）将 10 条红色危机倒计时条与主进度条混堆在一起，常态全是 `0.00/N` 空红条，视觉杂乱（见图 3）。
- BYZ《罗马人的公共体》三根支柱用 `default_bad = yes` 的 `0..3` 条表示，导致“完好”状态反常显示为 `0.00/3` 空条。
- BYZ 7 条战区日志（图 2）把已过月数写在顶部文字框内，缺乏直观的时间压迫感。
- 进度条文字目前包在 `#tooltippable` 中导致全行下划线，且数值带 `.00`。

### 所需效果与明确布局实现规范
1. **10 条危机倒计时条迁至独立条件分区（覆盖 5 条常驻日志）**：
   - 将以下 10 条危机条从对应 JE 的 `scripted_progress_bar` 列表中移除（并清理不再需要的 bar 定义或仅留只读显示值），底层国家变量与失败 `outcome.trigger` **完全不变**：
     - TUR 簿册：`ffpa_tur_register_low_months_v1`（/24）、`ffpa_tur_register_high_months_v1`（/24）
     - TUR 首都：`ffpa_tur_capital_crisis_months_v1`（/6）、`ffpa_tur_capital_famine_months_v1`（/3）
     - BYZ 公共体：`ffpa_byz_public_all_broken_months_v1`（/6）、`ffpa_byz_public_two_broken_months_v1`（/12）
     - BYZ 权门：`ffpa_byz_dynatoi_at_max_months_v1`（/6）、`ffpa_byz_dynatoi_high_months_v1`（/18）
     - USA 联邦承诺：`ffpa_usa_gov_credit_crisis_months_v1`（/12）、`ffpa_usa_gov_risk_crisis_months_v1`（/12）
   - 在 5 条常驻日志上挂载 `custom_widget_container_4` 只读危机组件（东地中海放 `gui/ffpa_eastern_mediterranean_cmf.gui`，USA 放 `gui/ffpa_usa_journal_presentation.gui`），**明确布局要求**：
     - 整个组件容器通过 `visible` 绑定只读 `scripted_gui`：**仅当该日志至少有一项危机计数 `> 0` 或处于对应危险阈值时才显示**，正常健康状态下高度为 `0`（完全不可见）；
     - 内部纵向布局（`vbox`, `minimumsize = { 504 0 }`, `spacing = 6`）：顶部一条 `divider_clean.dds` 分割线 → 危机分区标题 `textbox`（复用/新增统一键，由 Opus 精修样式）→ 仅在各自触发或计数 `> 0` 时显现的原生 `bad_progressbar_horizontal`（`size = { 504 30 }`，`min = 0`，`max = 1`，`value` 绑定只读归一化 `script_value`），条内左对齐显示标题与百分比/计数，悬浮绑定该危机条的触发条件、每月递增与归零/衰减规则说明。
2. **BYZ《罗马人的公共体》三支柱改为直观稳固度绿条（保留全部 `_v1` 存档变量）**：
   - 将 `ffpa_byz_public_{law,welfare,recognition}_pillar_bar_v1` 从 `default_bad = yes` `0..3` 改为 **`default_green = yes` `0..100` 稳固度百分比条**，同步逻辑如下（不改动底层状态机规则，只改镜像到 bar 的显示值与条面说明）：
     - `state = 0`（完好）：镜像值 `100`（满绿条）；
     - `state = 1`（警告）：镜像值 `100 × (deterioration_limit - deterioration) / deterioration_limit`（随恶化逐月下降，其中法统在路线 1 下限为 `15`，其余为 `12`）；
     - `state = 2`（破裂）：镜像值 `0`（空条）；
     - `state = 3`（修复中）：镜像值 `100 × repair_months / 6`（随修复逐月回升）。
   - 配套提供只读显示 `script_value` / `customizable_localization` 供条面精确展示四态标签与真实进度（如完好 `100%` / 警告 `剩余 X/12` / 破裂 `0%` / 修复 `X/6 月`），并让原生 `monthly_progress` 与条身悬浮能清晰反映各支柱当前健康条件与月变化。
3. **BYZ 7 条战区日志新增警告风格已过月数进度条**：
   - 在 `common/scripted_progress_bars/ffpa_eastern_mediterranean_progress_bars.txt` 为 7 条战区（巴尔干 180、安纳托利亚 144、东方 144、埃及 120、阿非利加 144、意大利 180、西班尼亚 120）新增 `default_bad = yes`、`is_inverted = yes` 进度条，挂载到 `je_ffpa_byz_restore_*`；
   - 在各战区 `immediate` 与 `on_monthly_pulse`（含旧档自愈分支）中将 `ffpa_byz_<region>_campaign_months_v2` 同步镜像至对应进度条；
   - `monthly_progress` 显示正常推进 `+1/月`（达上限且战时顺延期间显示顺延待和平结算）。
4. **进度条文本底座解除强制下划线绑定（为 Opus 视觉对齐 VC 图 4 铺路）**：
   - 核对所有保留的原生 `scripted_progress_bar`（东地中海 + 北美/USA + 新增 7 条 BYZ 战区）：移除把整行标题+数值包在 `#tooltippable;tooltip:...` 中的做法（它既是整行下划线的根因，也与原生条身悬浮冲突）；
   - 确保条面数值使用正确的格式（整数计数/月数用 `|0` 不再出现 `.00`，小数进度用 `|1`），并保留原版 `GetPeriodicProgressBreakdown` 与 `> 推进条件` 对全部条件因子的完整可读性（如需保留 country-scope 因子清单，可作为无下划线悬浮或供 Opus 在样式阶段微调）。

---

## 3. 任务三：清理全仓 4 类多余顶部 `status_desc`

### 现存问题
- 图 2 上方黑框显示 `已过月数：42/180。按期限完成直接统治；最多同时开展2项复归。`；全仓排查另有 3 类日志存在类似的无意义/重复顶部说明框。

### 所需效果
1. **BYZ 7 条战区日志（`ffpa_byzantine_restoration_campaigns.txt`）**：常态移除 `status_desc`（已过月数改由警告进度条呈现），**仅保留**到期且处于战争/博弈时的顺延提示分支（`trigger = { var:ffpa_byz_<region>_campaign_months_v2 >= <limit> ffpa_byz_campaign_peace_v2 = no } desc = ffpa_byz_campaign_deferred_v2`）。
2. **TUR / BYZ 共同体日志（`je_ffpa_tur_ottoman_commonwealth`、`je_ffpa_byz_rhomaic_commonwealth`、`je_ffpa_byz_rhomaic_commonwealth_v2`）**：移除 `status_desc`（原“各轴目标与实时条件见下方进度面板”属多余指引）。
3. **TUR 8 条边疆前线日志（`ffpa_turkish_frontier_recovery.txt`）**：移除冗余的“目标州：……” `status_desc`（下方原生完成条件已逐州列出）；**保持其原版 `timeout` 时钟不变**。
4. **GRE《爱琴海的十字路口》（`je_ffpa_gre_hellenic_destiny_v1`）**：移除泛泛无信息的 `status_desc`。
5. **明确保留**：4 条东地中海常驻治理日志（TUR 簿册、TUR 首都、BYZ 公共体、BYZ 权门）的动态档位 `status_desc` 继续保留（与 VC 图 4 的动态状态框一致）。
6. 清理上述已不再被引用的孤儿 `status` 本地化键，或记录在交接键清单中供 Gemini 核对清理（确保 `validate_localization.py` 无未使用/缺键报错）。

---

## 4. 任务四：常驻治理按钮冷却期大幅放缓（平衡性调整）

### 现存问题
- 东地中海常驻治理按钮 6–12 个月一次过于频繁（尤其 BYZ 公共体 12 月冷却等于 12 月主动施政无缝永动），USA 节奏也需同步适度放缓。

### 所需数值变更表（仅改按钮冷却时长；不改失败重开冷却、不改危急态一次性应急破冷却规则）

| 日志 | 按钮 / 变量 | 旧冷却 | 新冷却 | 备注 |
|---|---|---|---|---|
| **BYZ《罗马人的公共体》** | 法统/福祉/认同 3 钮（`ffpa_byz_public_*_button_cooldown_v1`） | `12 months` | **`24 months`** | 主动施政 Buff 仍维持 12 月，拉出 1 年空窗；断裂态一次性应急破冷却保留 |
| **TUR《帝国簿册与行省中介》** | 查账（`ffpa_tur_register_audit_cooldown_v1`） | `12 months` | **`24 months`** | — |
| | 行省清册（`ffpa_tur_register_provincial_cooldown_v1`） | `12 months` | **`24 months`** | — |
| | 双账折中（`ffpa_tur_register_dual_cooldown_v1`） | `24 months` | **`36 months`** | — |
| **TUR《面包与首都》** | 紧急采买（`ffpa_tur_capital_purchase_cooldown_v1`） | `6 months` | **`18 months`** | 急用按钮保留相对较短节奏 |
| | 开仓平粜（`ffpa_tur_capital_granary_cooldown_v1`） | `6 months` | **`18 months`** | 同上 |
| | 紧急配给（`ffpa_tur_capital_ration_cooldown_v1`） | `12 months` | **`24 months`** | — |
| **BYZ《军役户与权门》** | 宫廷查账（`ffpa_byz_dynatoi_audit_cooldown_v1`） | `18 months` | **`24 months`** | — |
| | 村社赎地（`ffpa_byz_dynatoi_redemption_cooldown_v1`） | `12 months` | **`24 months`** | — |
| | 权门连坐税（`ffpa_byz_dynatoi_allelengyon_cooldown_v1`） | `24 months` | **`36 months`** | — |
| **USA《联邦的承诺》** | 联邦协商（`ffpa_usa_gov_conference_cooldown_v1`） | `24 / 18 months` | **`30 / 24 months`** | 地方组织代表路线保持 -6 月优势 |
| | 资格审查（`ffpa_usa_gov_review_cooldown_v1`） | `24 months` | **`30 months`** | — |
| | 救济再培训（`ffpa_usa_gov_relief_cooldown_v1`） | `24 months` | **`30 months`** | — |
| | 产业信贷（`ffpa_usa_gov_credit_line_cooldown_v1`） | `24 months` | **`30 months`** | — |
| | 紧急授权（`ffpa_usa_gov_emergency_cooldown_v1`） | `36 months` | **`48 months`** | — |
| | 采购审查（`ffpa_usa_gov_procurement_cooldown_v1`） | `36 months` | **`48 months`** | — |

- 同步调整 `tests/check_byz_overhaul_v2.py`、`tests/check_usa_governance.py` 及其他校验新冷却数字的测试断言。

---

## 5. 验收与交接物（供 Opus / Gemini 衔接）

Codex 交付前必须满足：
1. 全套 `tests/` 脚本全部 PASS（重点包括 `check_byz_overhaul_v2.py`、`check_visible_variable_conditions.py`、`check_cmf_presentation.py`、`check_cmf_project_views.py`、`check_usa_journal_presentation.py`、`check_usa_governance.py`、`validate_localization.py` 与 `git diff --check`）；
2. 新增/修改的本地化键先写入功能完整、英中键集合 100% 对齐的占位/准确文案，不得留断键；
3. 在最终汇报中明确列出：
   - 哪些日志改用了原生 `modifiers_while_active`，哪些日志挂载了 `custom_widget_container_je_icon` 与 `custom_widget_container_4`；
   - 新增/改动的 GUI type 名称与本地化键清单（供 Opus 直接进入样式精修、Gemini 直接进入文案与术语收尾）。
