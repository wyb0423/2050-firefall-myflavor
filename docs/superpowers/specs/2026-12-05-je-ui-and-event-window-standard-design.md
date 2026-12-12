# FFPA 日志表现层、原生进度条、可见条件与事件弹窗统一设计规约

- 日期：2026-12-05（2026-12-06 按实机反馈完成二轮打磨）
- 状态：已实施（一轮引擎/结构 `eb86659`；二轮横幅右侧图标、危机分离、VC 条面风格、三支柱绿条、战区警告条与冗余状态清理已就绪），待游戏内实机视觉验收
目标环境：Victoria 3 `1.15.*`、`2050: The Fire Falls` `0.1.*`、`2050 Firefall — Victoria 3 1.15 Compatibility` `1.*`、`[1.15] Tech & Res` `1.*`、`[1.15] Community Mod Framework` `1.*`（本地源码基线 CMF `1.68.1`）  
配套风格总纲：[docs/agent-style-guide.md](../../agent-style-guide.md)

§2–7 保留各阶段的清单与验收记录。当前进度条数量、土耳其支柱布局和名品引用以 §8 为准。

---

## 1. 背景问题与设计决策

在 2026-09 至 2026-11 的表现层探索后，实机截图与源码复核暴露出五类显著缺陷：

1. **自定义进度条覆盖存在引擎作用域缺陷**：旧 `gui/ffpa_cmf_progress_bars.gui` 覆写 `com_custom_widget_container_scripted_progress_bars` 时，`ScriptedProgressBar.GetDesc` 悬浮提示无法解析 `[JournalEntry...]` GUI 上下文，导致进度条悬浮缺失数字（如 `公民包容 /60`）并产生大块空白；外层 `blockoverride` 也未能穿透内层 `item`，导致红色危机条误显为蓝色。
2. **日志正文与容器堆砌文字墙**：当前生效修正、完成奖励剧透、失败全文与“危机计时·最近结算”段落以纯文字塞在日志正文与 `custom_widget_container_2` 中，干扰阅读且与原生 `效果` / `结果` 区重复。
3. **玩家可见条件裸露内部变量**：日志 `possible` / `outcome`、按钮与决议中直接写 `has_variable` 或 `var:... = N`，在游戏内一方面显示机械的“国家有相关变量”，另一方面某些裸 `var:` 比较会被加载栈中的外部 Mod（如 Cultural Settlement System）本地化键劫持显示为无关文案。
4. **事件窗口滥用与浅色信纸体验不佳**：大量常规国内事件使用了超事件（`event_window_superevent_modern`）、浅色信纸（`com_event_window_letter_paper` / `letter_image`）和电报窗（`com_event_window_telegram`），既削弱里程碑仪式感，又增加了双底色维护负担。
5. **按钮描述与原生效果区重复**：大量按钮 `_desc` 冗长复述下方原生 `效果：` 已自动列出的修正名称、数值与时长。

经用户明确拍板，确立以下全仓统一标准并全量实施。

---

## 2. 核心设计规范（已实施状态）

### 2.1 恢复 V3/CMF 原生进度条、VC 条面风格与条件隐藏红色危机区

- **删除自定义进度条覆写**：移除旧 `gui/ffpa_cmf_progress_bars.gui`，全仓 18 条使用进度条的日志回归 Victoria 3 / CMF 原生进度条渲染。
- **全仓原生进度条清单**（`common/scripted_progress_bars/` 共 27 条，其中 FFPA 自有 25 条 + 全球理念兼容 2 条）：
  - **绿条（`default_green = yes`，15 条）**：TUR/BYZ 共同体 6 条轴线、TUR 首都战略储备、**BYZ 公共体三支柱稳固度（3 条，0–100% 满绿条，沿用既有 `_v1` 存档变量）**、USA 联邦信用、USA 大陆市场/工业规模连续月份、北美《州界之间》连续月份、USA 政治稳定连续月份。
  - **中性平衡条（`default`，1 条）**：TUR 帝国簿册中央—地方平衡条（`ffpa_tur_register_balance_bar_v1`）。
  - **红条（`default_bad = yes`，9 条）**：**BYZ 七大战区已过月数警告条（7 条）**、BYZ 权门压力条（1 条）、USA 经济风险条（1 条）。
- **10 条红色危机倒计时条独立至条件隐藏区（`custom_widget_container_4`）**：
  - 5 条常驻治理日志的 10 条危机计时（TUR 簿册低/高端 2、TUR 首都供应/饥荒 2、BYZ 公共体三柱/两柱 2、BYZ 权门满压/高压 2、USA 信用/风险危机 2）不再与正常指标混排，而是通过 [gui/ffpa_journal_layout.gui](../../../gui/ffpa_journal_layout.gui) 的共用类型 `ffpa_journal_crisis_section` 与 `ffpa_journal_crisis_bar` 挂载于只读 `custom_widget_container_4`；
  - 当所有危机计数为 0 且未进入危险阈值时，外层 `visible` 折叠为零高度隐藏；进入危险或计数大于零时，才显示顶部分隔线、`#ffpa_crisis_header 危机进展#!` 标头与对应红色危机条。
- **Victorian Century（VC）条面风格与月度预测悬浮**：
  - 禁用整行 `#tooltippable` 下划线，仅对条名片段使用 `#tooltip:[ROOT.GetCountry.GetTooltipTag],<key> <条名>#!`；整数月数/计数统一用 `|0` 去除 `.00`，连续 0–100 量表用 `|1`；中文使用全角冒号 `：` 与括号 `（）`，英文使用半角 `: ` 与 `()`。
  - 常规条由生成器输出 `名称：#v 百分比#!（当前/上限）`；七个战区警告条为 `已过月数：#v 百分比#!（当前/上限）`；三支柱显示 `名称：状态（计数）` 四态（`#p 完好#!（100%）`、`#O 警告#!（稳固 X/上限）`、`#n 破裂#!（0%）`、`#v 修复中#!（X/6 个月）`）；危机条为 `名称：#v 百分比#!（当前/上限 个月）`，且危机条名称内部禁止含冒号（改用 `·` / `—`）以免拼出双冒号。
  - 只读预测模块 [common/script_values/ffpa_journal_forecasts.txt](../../../common/script_values/ffpa_journal_forecasts.txt)、[common/scripted_guis/ffpa_journal_forecasts.txt](../../../common/scripted_guis/ffpa_journal_forecasts.txt) 与双语 `localization/*/ffpa_journal_forecasts_l_*.yml` 在 **country scope** 展示逐行月度预测因子：前置布尔条件行只提示已满足/未满足而不附 `+0`，数值增减行生效按正负着绿/红（`|+=2`）、未生效以 `#grey ...  +0#!` 置灰，末尾汇总每月合计。
  - 按钮描述与效果说明中的冷却时长与核心数值统一用 `#v ...#!` 高亮。

### 2.2 日志信息分区、顶栏右侧修正图标与冗余状态清理

遵循 CMF `com_gui_journal_entry.gui` 纵向阅读顺序，彻底解耦叙事、数值与结果：

1. **当前生效修正 → 120px 顶栏横幅右侧 `35×35` 图标**：
   - 与日志生命周期完全绑定的静态修正改用原生 `modifiers_while_active`（如 TUR 三条建国日志的高门/共和国/重建总署持续修正）；
   - 随档位或事件切换的动态/定时/州修正统一挂载于 `custom_widget_container_je_icon`（复用 [gui/ffpa_journal_layout.gui](../../../gui/ffpa_journal_layout.gui) 的 `ffpa_journal_modifier_banner`：横幅 `560×120`、背景 `alpha = 0.65`、中央徽章 `250×120`、右侧 `flowcontainer` 锚定 `vcenter|right`、`margin = { 10 10 }`、`margin_right = 30`、`spacing = 5`、`wrap_count = 4`、`fade_left_simple` 渐变底框，单图标 `35×35` + `tooltip_se`），不再使用 `custom_widget_container_1`；派生组件必须在 `blockoverride "buffs"` 最外层设置覆盖全部子图标的 `visible` 以防止空态残留渐变底框；
   - 同日志多修正禁止复用相同占位图标（军区动员改用步枪图标、BYZ 公共体三支柱分别使用法令/钱币/雕像图标），正文与 `custom_widget_container_2` 保持零文字效果墙。
2. **清除多余 `status_desc` 说明框**：
   - 移除 4 组与进度条或原生完成条件重复的常态 `status_desc`（共计 18 个双语键）：BYZ 七大战区常态月数文案（仅战时/外交博弈顺延时显示 `ffpa_byz_campaign_deferred_v2`）、TUR/BYZ 共同体常态说明、TUR 八条边疆前线常态文案、GRE 命运日志静态说明；保留 4 条东地中海常驻治理日志的动态摘要。非硬性到期计时优先以 `default_bad` 已过月数警告条代替文字框。
3. **完成与失败后果 → 原生 `outcome` 悬浮**：
   - 2026-12-12 修订。`event_outcome_desc` 在同一层提示中展开事件标题及 `*_completion_details` 或 `*_failure_details`。逐层检查间接引用，不能再给事件名套第二层悬停提示。
   - 日志正文不再剧透完成奖励、失败两案或阈值说明书；失败悬浮仅描述失败后果，不混用成功奖励文本。
4. **危机计时文字块 → 条件隐藏红色危机区（`ffpa_journal_crisis_section` + `ffpa_journal_crisis_bar`）**：
   - 删除所有“危机计时·最近结算”文本标题与纯文字危机表，统一收归 `custom_widget_container_4` 的 10 条条件隐藏红色危机条：外层 `vbox` 固定 `minimumsize = { 504 0 }`、`ignoreinvisible = yes`（健康态零高度隐藏），展开时依次为 `504×2` 分隔线（`divider_clean.dds`）→ 区块间距 `6` → `#ffpa_crisis_header` 标头（`margin_left = 10`）→ 危机条组（条间距 `4`），单条继承 `bad_progressbar_horizontal`（`504×30`，标签 `vcenter` + `margin_left = 10`）。
5. **阶段格前置至按钮上方**：
   - BYZ 军制改革三阶段（`ffpa_byz_cmf_reform_phases`）与 USA 政治四会议阶段（`ffpa_usa_cmf_political_phases`）挂载于 `custom_widget_container_2`（位于按钮上方），悬浮提供各阶段说明与下一步指引。
6. **保留已验证的只读项目清单**：
   - 15 项东地中海地区工程的 56 组逐州条件与定位按钮（`gui/ffpa_regional_development_cmf.gui`）及北美《州界之间》的 16 类建筑定位器（`gui/ffpa_north_american_cmf.gui`）继续由 `tools/generate_cmf_project_widgets.py` 生成并保留。

### 2.3 玩家可见条件零裸变量（永久回归门禁）

- 全仓日志 `possible`、非隐藏 `outcome.trigger`、按钮 `possible`、决议 `possible` 及其间接调用的 `scripted_trigger`（含 `REPLACE:` 替换定义）中，**禁止裸露 `has_variable` 与 `var:` 比较**。
- 内部门控一律收入 `hidden_trigger`，面向玩家的真实状态条件用 `custom_tooltip` 写成自然中文/英文短句（集中管理于 `localization/*/ffpa_journal_ui_l_*.yml`）。
- 新增永久静态扫描回归 [tests/check_visible_variable_conditions.py](../../../tests/check_visible_variable_conditions.py)，递归追踪全仓 **161 棵玩家可见条件树**，任何新增裸变量都会直接触发失败。

### 2.4 事件窗口（`gui_window`）严格收口与色板统一

- **主力窗口**：全仓 **111 个**常规国内、政治、经济、战后安置、治理危机与单战区结算事件全部撤回 Victoria 3 原版默认事件窗（省略 `gui_window`）。
- **严格限量特殊窗口**：
  - `event_window_superevent_modern`（**2 个**，控制上限 2–4 个）：`formation.3`（重建东罗马）、`ffpa_flavor.65`（重铸地中海秩序）。
  - `event_window_widescreen_classic`（**7 个**，控制上限 5–8 个）：`ffpa_flavor.2`（安纳托利亚重建完成）、`ffpa_flavor.30–.33`（四次西方整合大会）、`ffpa_flavor.39`（御前收复会议）、`ffpa_flavor.45`（重返七丘之城）。
  - 既有上游保留：`event_window_1char_tabloid`（1 个）。
- **彻底停用浅色纸面与电报窗**：全仓 `com_event_window_letter_paper`、`com_event_window_letter_image`、`com_event_window_telegram` 数量清零（`0`）。
- **`#ffpa_ink_*` 退场与深色字号阶梯**：全仓本地化文件已清除全部 `#ffpa_ink_*` 引用（计数 `0`），统一使用深色底板 4 级字号阶梯——`19pt bold`（`#ffpa_section_header`、`#ffpa_gold_header`）→ `17pt bold red`（`#ffpa_crisis_header`，专用于危机分区标头）→ `16pt italic`（`#ffpa_epigraph`）→ `15pt grey`（`#ffpa_sub_note`），配合原版语义色（`#V`、`#O`、`#yellow`、`#P`、`#N`、`#lore`）。`#ffpa_ink_*` 定义暂留于 `gui/ffpa_textformatting.gui` 处于休眠态，禁止在新文本中使用。
- **按钮 `_desc` 精简**：统一收束为 1–2 句 `#lore` 政治意图（约 30–70 字），不重复下方原生 `效果：` 已展示的修正、数值与时长；仅在效果区不可见且影响决策时补充极短尾注（如冷却、按状态分支、注销宣称）。

---

## 3. 替代关系与有意排除项

- 本规约**正式替代**早期展示与窗口规范的以下历史设计（对应旧文档已从工作树清理，历史保留于 Git 记录）：
  - `2026-09-09` CMF 接入设计中的自定义 `ffpa_cmf_progress_bars.gui` 覆写及信件/电报/宽屏/超事件大面积分派；
  - `2026-09-22` USA 日志表现与 `2026-09-26` 日志可读性设计中的文字效果墙与静态说明区块；
  - `2026-11-29` 表现层草案中的浅色纸面底板启用规范与 `letter_paper`/`telegram` 窗口分配（其仍有效的叙事黑名单、历史政治笔法、体裁标准与深色色板已统一沉淀于 [docs/agent-style-guide.md](../../agent-style-guide.md)）。
- **有意不改动项**：
  - 不改变任何玩法数值、事件选项效果或存档变量语义；
  - 不删除 `gui/ffpa_textformatting.gui` 中休眠的 `#ffpa_ink_*` 定义，以免外部或未来按需恢复时重建样式；
  - 不覆盖 CMF 源码本身，仍通过其公开容器槽位挂载只读小组件。

---

## 4. 验证记录与边界

- **已通过静态与脚本校验**：
  - `python3 tests/check_visible_variable_conditions.py`（全仓玩家可见条件树零裸变量）；
  - `python3 tests/check_cmf_presentation.py`、`python3 tests/check_cmf_project_views.py`、`python3 tests/check_usa_journal_presentation.py`、`python3 tests/check_usa_event_presentation.py`、`python3 tests/validate_localization.py`、`python3 tools/generate_cmf_project_widgets.py --check` 及全仓 20 个 `tests/` 回归脚本；
  - 静态计数核验：`27` 条原生进度条（FFPA 自有 `25` 条，含 15 绿 / 1 中性 / 9 红）+ `10` 条 `custom_widget_container_4` 条件隐藏危机条、`0` 处旧 `custom_widget_container_1` 挂载、`gui_window`（`2` 超事件 / `7` 宽屏 / `1` 既有 tabloid / `0` 信纸与电报）、本地化 `#ffpa_ink_` 引用 `0` 处。
- **尚未完成的实机验证（本机禁止启动游戏）**：
  - 18 条日志在真实 1.15.* + CMF 1.68.1 界面中的 VC 风格进度条渲染、无下划线条名预测悬浮、BYZ 三支柱绿条四态与七战区已过月数警告条表现；
  - 120px 顶栏横幅右侧 `35×35` 图标渐变底框与空态隐藏、`custom_widget_container_4` 健康态零高度折叠与危机态红条展开、旧档加载首帧同步；
  - 默认窗与 9 个特殊窗（2 超事件 + 7 宽屏）在深色色板下的实际观感。

## 5. TUR 重铸配额登记（2026-12-09，T1–T3）

- 新增超事件 `ffpa_tur_flavor.102` 与宽屏 `ffpa_tur_flavor.60`；现有 `ffpa_flavor.2` 改用验证过的宽屏场景图。当前实际计数为 3 超事件 / 8 宽屏（另有 1 个上游 tabloid），完整 TUR T1–T8 的全仓限额为 6 超事件 / 11 宽屏。
- 新增 2 条前身原生绿条与 10 条边疆原生警告红条，10 条边疆日志复用顶栏动员图标。当前共 30 条原生进度日志 / 37 条 FFPA 自有原生条。
- 超事件定稿大图于 2026-12-10 接入，外部音乐未启用；未进行引擎渲染验收。

## 6. TUR 中后期支柱及治理（T4–T5）

- 超事件增加共和国终局 `.119`、总署终局 `.129`、高门终局 `.139`；全仓定义 **6** 个超事件、8 个宽屏、1 个上游 tabloid。三线共用唯一终局标记 `ffpa_tur_route_terminal_v2`，单次 TUR 攻略只会进入对应路线的终局。
- 新增 3 条原生进度日志与 3 个原生条（共 33 条日志 / 40 条）。`gui/ffpa_turkish_route_pillars.gui` 提供两组只读完成格和三个顶栏修正挂点；`ffpa_tur_cmf_center_reform_phases` 提供治理三阶段。底层状态由 country-scope 条件和效果所有，后续视觉改造不得写入变量或重复调度。
- 央地平衡悬浮显示七个目标因子、自然均衡点、可选政策偏移和收敛后的实际月变动；首都储备显示工程韧性和外部消耗。两者均由生成器维护，零值因素不占行。
- 2026-12-10 已接入 2 枚公司铭牌、4 枚名贵商品、4 幅里程碑大图、4 枚日志图标与 4 幅场景（双窗口裁切），18 件母图共 22 份 DDS；运行脚本美术占位已清除。完整 ID/状态见 [TUR 美术定稿清单](2026-12-09-tur-art-and-audio-plan.md#22-新增资产定稿清单按优先级)。引擎内 UI 与贴图验收仍留待后续。


## 7. TUR 工程与身份后端收口（T6–T8）

- `ffpa_tur_flavor.40`、`.41` 升为宽屏，分别引用 engineering_works 与 straits_passage 的 1920×756 DDS。最终静态计数为 **6 超事件 / 10 宽屏 / 1 既有上游 tabloid / 0 信纸与电报**；原全仓预算 11 宽屏，保留一个空余槽。
- TUR 四个宽屏为 `ffpa_flavor.2`、`ffpa_tur_flavor.40/.41/.60`；四个 TUR 超事件为 `.102/.119/.129/.139`，另有原 BYZ `formation.3` 与 `ffpa_flavor.65`。本阶段不增加或改变日志进度条数量。
- 学堂图引用 `.21/.111`；档案图引用 `.1/.140–143/.145`；撤回图引用 `.77–84/.165–166`，共 18 处。全部为默认事件窗的 1700×1200 DDS 引用。静态尺寸/存在性检查不证明实际裁切与渲染。
- 后端已提供陆桥四阶段 `ffpa_tur_landbridge_stage{1,2,3,4}_in_progress`（当前解锁、未验收或待议定）、完成 `*_v2_visible`；央地三阶段 `ffpa_tur_center_reform_stage{1,2,3}_{in_progress,complete}`。Claude 下一卡调整两处 GUI、加入四项工程的生成逐州视图及纹章；本卡不改变现有 GUI 或生成器。
- 全仓六首超事件触发曲（TUR 四首、BYZ 两首）及对应 cue 均保持注释，不增设日常情绪曲或播放器分类；外部授权音源到位前无活动音频文件引用。引擎视觉、音频和存读档均未实机验证。

## 8. 土耳其三线与希土增长日志（2026-12-13）

Victoria 3 `1.15.3`、CMF `1.68.2` 下，35 条 FFPA 日志挂载 42 条原生条（22 绿、1 平衡、19 红）。另有 2 条上游兼容定义。以下规则适用于同类新内容。

1. **条面与徽章**。展开引用后的 `desc` 和 `second_desc` 禁用 `\n`，多行说明放入条名悬浮。单向达成条只用 `default_green = yes`，禁止混用 `marker`、`progress_texture`、`background_texture`。央地平衡并列当前值与动态目标，首都粮仓列百分比和当前值/容量，月净变动 0 表示收支平衡。用 `monthly_progress` 逐项列出增减，预测按 `#P`、`#N`、`#grey` 区分正、负、零值，省略无贡献的治理分项。六矢用 2 行 3 列、每格 `164×40`，陆桥用 2 行 2 列、每格 `249×40`。各状态等宽，启用 `multiline = yes`，悬浮列阶段门槛。
2. **增长日志**。以开工基准计算的指标必须有原生绿条。TUR《重建安纳托利亚》目标为起始 GDP 的 115%，GRE《群岛与大陆》为 120%。条面显示起点、目标和完成比例，动态状态补充当前值。读档后沿用原基准。
3. **支柱收束**。六矢、区域协约与陆桥通过 `modifiers_while_active` 同时显示过渡负担和推进收益，配套阶段事件。六矢按已完成项逐步抵消行政负担。三条日志完成时分别触发 `.130`、`.131`、`.132`，各授予一次 20 年修正。路线终局另行判定。
4. **外交回执**。峰会要求关系至少 25，顾问团至少 15。按 `can_create_treaty` 核对实际条款再签发，`trade_privilege`、`foreign_investment_rights` 和可用时的 `transit_rights` 互换双方各写一条，`defensive_pact` 为共同条款。领土或特权交涉只列非自持目标，禁止整国附庸。接受、折中、拒绝、条件失效分别回执 `.123` 至 `.126`。
5. **公司资格**。公开公司不得用 `hidden_trigger` 隐藏条件。面板与解锁节点说明特许来源及开业门槛，首次特许由 `.120`、`.122` 提示。完整加载集每种 `base_good` 只有 3 个名品槽，两家公司共用原版槽 0–2，§6 的四枚图标不再对应新增商品定义。

按[回归表](../../journal-regression.md)检查生成物和完整加载集。静态检查无法确认实际换行、悬浮裁切、条约执行与存读档表现。
