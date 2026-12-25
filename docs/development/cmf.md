# 日志界面与 CMF

本文件是[仓库规约](../../AGENTS.md)的一部分。代码路径相对仓库根目录。

## 地区工程与结果提示

- 先在外层绑定 `JournalEntry.GetCountry`，再在独立列表上使用 `Country.AccessStates`。保留活动态、空模型、逐州可见性和 `State.ZoomToCapital`。不要恢复引擎拒绝的 `JournalEntry.GetCountry.MakeScope.AccessCountry.AccessStates` 链。
- 正文用 `Country.GetCustom` 或 `State.GetCustom`。不要通过 `ExecuteTooltip()` 拼接正文。结果预览直接展开标题和详情，连同间接引用的双语键一起检查，阻止第二层悬停。进度条名的独立预测提示继续按下文处理。
- 州修正按真实持有条件和类型键显示。避免用翻译后的名称匹配或在横幅内嵌套州与定时修正列表。保留国家定时修正原有期限提示。
- 条件变动后执行 `python3 tools/generate_cmf_project_widgets.py`，再加 `--check` 复核。以生成器覆盖的全部工程、图标栏和预览为检查范围，不能只修复崩溃时显示的一个条目。

## 通用布局与进度条

完整规约见 [2026-12-05 日志表现层与事件弹窗统一设计规约](../superpowers/specs/2026-12-05-je-ui-and-event-window-standard-design.md) 与 [docs/agent-style-guide.md](../agent-style-guide.md) §3：

- CMF ID：`com.github.Victoria-3-Modding-Co-op.Community-Mod-Framework`；Workshop `3385002128`。本地核对版本 1.68.2，必须在本包前加载；不覆盖其源码。
- **共用布局基元（硬约束）**：`gui/ffpa_journal_layout.gui` 集中定义三个全仓共用 GUI type——`ffpa_journal_modifier_banner`（`560×120` 顶栏横幅右侧 `fade_left_simple` 渐变图标栏，单图标 `35×35`，`wrap_count = 4`，派生组件必须在 `blockoverride "buffs"` 最外层设 `visible` 防止空态残框）、`ffpa_journal_crisis_section`（`504×0` 零高度折叠、`504×2` 分隔线、区块间距 `6`、`#ffpa_crisis_header` 标头、危机条间距 `4`）与 `ffpa_journal_crisis_bar`（`504×30` 只读红条）。未来任何新模块凡需顶栏修正图标或危机倒计时区，**必须复用**上述三类共用基元，**禁止**各地区另抄独立布局、在同日志中复用相同占位图标，或再新增 `custom_widget_container_1` 挂载。
- **全面回归 V3/CMF 原生进度条与 VC 条面风格**：旧 `gui/ffpa_cmf_progress_bars.gui` 已删除，严禁再覆写 `com_custom_widget_container_scripted_progress_bars`（会导致 `ScriptedProgressBar.GetDesc` 无法解析 `[JournalEntry...]` 与红条变蓝）。全仓挂载 48 条 FFPA 原生进度条（另有 1 条美国停摆压力危机条 `ffpa_usa_mandate_strain_bar_v2` 渲染在 `custom_widget_container_4`，及 3 条休眠旧共同体条），采用 Victorian Century 风格（禁止整行 `#tooltippable` 下划线、整数统一 `|0` 省去 `.00`、危机条名不含内部冒号、冷却与关键数值统一 `#v` 高亮），条身用原生 `GetPeriodicProgressBreakdown`。其余常规条名由只读 `common/script_values/ffpa_journal_forecasts.txt`、`common/scripted_guis/ffpa_journal_forecasts.txt` 与双语 `localization/*/ffpa_journal_forecasts_l_*.yml` 在 country scope 通过 `#tooltip:...` 提供逐行月度预测（前置布尔条件行只示已满足/未满足不附 `+0`，末行为每月合计）。5 组常驻治理与停摆危机区共 9 条危机计时独立渲染在 `custom_widget_container_4`。
- **纯净化日志分区**：当前生效修正使用原生 `modifiers_while_active`（静态生命周期修正，如 TUR 三条建国日志）或顶栏右侧 `custom_widget_container_je_icon` 紧凑 `35×35` 图标栏（国家修正沿用原生提示，同类州修正合并并显示静态说明）；移除 4 组与进度条或完成条件重复的常态 `status_desc`；完成与失败详情收归原生 `outcome`（`event_outcome_desc` 内同层显示事件名与详情）；正文与容器严禁再堆砌文字效果墙、完成剧透、失败全文或“危机计时·最近结算”文字块；玩家可见条件零裸变量（自然短句集中于 `localization/*/ffpa_journal_ui_l_*.yml`，由 `tests/check_visible_variable_conditions.py` 永久把关）。
- **事件窗口收口**：常规事件一律回归原版默认事件窗（省略 `gui_window`）；特殊窗口沿用统一名单（8 个超事件、13 个宽屏和 1 个上游 tabloid）；`com_event_window_letter_paper`、`letter_image`、`telegram` 与 `#ffpa_ink_*` 引用清零。
- `gui/ffpa_eastern_mediterranean_cmf.gui`、`common/customizable_localization/ffpa_eastern_mediterranean_cmf.txt` 和两份 `ffpa_eastern_mediterranean_cmf_l_*.yml` 归东地中海；北美对应 `gui/ffpa_north_american_cmf.gui`、`common/customizable_localization/ffpa_north_american_cmf.txt` 和两份 `ffpa_north_american_cmf_l_*.yml`，不得互读地区状态。
- `*_conditions_factor_*`、`*_healthy_v1_factor_*` 是从既有条件拆出的查询接口，模拟与显示共用；计算脚本的 `desc` 只命名实际贡献，不改变数值。粮仓分档公式由原月度入口调用，不能再添加一份原生周期增长。
- 改革/会议阶段格（BYZ 军制改革 `ffpa_byz_cmf_reform_phases`、USA 政治会议 `ffpa_usa_cmf_political_phases`）挂载于按钮上方的 `custom_widget_container_2`，直接读取既有 stage 并提供悬浮说明与下一步指引；禁止增加不存在的立法成功率或停滞抽签。
- 地区工程的 `ffpa_regional_development_cmf` GUI、scripted GUI、script values、customizable localization 与双语文本归地区建设模块；北美对应展示文件归北美模块。`tools/generate_cmf_project_widgets.py` 从原 JE 条件和北美建筑白名单生成这些只读文件，修改条件后重新生成，不手改生成物。地区逐州条件保留单个 state 的判定，建筑等级不能跨州汇总；北美贡献采用已建成 level 与原就业门槛，不能使用包含队列的扩建等级。
- 表现层改动必跑：`python3 tests/check_cmf_presentation.py`、`python3 tests/check_cmf_project_views.py`、`python3 tests/check_visible_variable_conditions.py` 与 `python3 tests/validate_localization.py`（配合对应模块回归）；改动事件场景图或其引用时追加 `python3 tests/check_event_picture_sizes.py`。静态检查不代表游戏内实机视觉效果。

## USA 日志表现层

- `gui/ffpa_usa_journal_presentation.gui` 归 USA v2（横幅图标与阶段/危机展示，共用 `common/*/ffpa_usa_v2_presentation.txt`）；旧版 v1 scripted GUI、script values、customizable localization 与双语文件已移除。
- 顶部 `custom_widget_container_je_icon` 承载紧凑修正图标；政治阶段格位于按钮上方 `custom_widget_container_2`；条件与履约组件挂在 `custom_widget_container_3`。主进度条走原生渲染与条名预测悬浮；《联邦的承诺》的两项危机计时由 `custom_widget_container_4` 按条件显示；未解锁领域隐藏对应操作状态；近邻统一组件仅对 strict USA 显示，前身国家保留原描述。
- 条件行必须与原经济判定一致；修改门槛时同步更新展示。旧版 `ffpa_usa_journal_presentation` v1 组件与检查已随北美 v1 退役移除；现行 USA v2 检查使用 `python3 tests/check_usa_overhaul_v2.py --game-root GAME --firefall-root FIREFALL --techres-root TECHRES` 与 `python3 tests/check_usa_charter.py --game-root GAME --load-order LOAD`，并执行 CMF、可见变量、本地化检查。静态检查不证明实际布局、悬浮作用域或读档。

## TUR / BYZ 共用准入条件

- `ffpa_byz_foundation_territory_ready_v1` 是无状态 country trigger，用于 BYZ 成立准入：10/12 完整地区且必须包含东色雷斯、阿提卡（不再锁定君主制；`je_ffpa_byz_new_rome` 已于 2026-12-05 去重，不再重复检查该领土条件）。不可仅修改原生成立比例而漏改精确条件。
- 共用较低门槛适用于玩家与 AI。主动共同体因子位于 `ffpa_eastern_mediterranean_triggers.txt` 的 `*_conditions_factor_*`；不得误改旧日志兼容条件或 0–60 进度机制。
- TUR 参数以 [2026-09-21 准入设计](../superpowers/specs/2026-09-21-eastern-accessibility-design.md) 为记录，GRE/BYZ 最新参数以 [2026-12-05 BYZ 重铸规约](../superpowers/specs/2026-12-05-byz-overhaul-design.md) 为准；追加运行 `python3 tests/check_eastern_accessibility.py` 与 `python3 tests/check_byz_overhaul_v2.py`。
