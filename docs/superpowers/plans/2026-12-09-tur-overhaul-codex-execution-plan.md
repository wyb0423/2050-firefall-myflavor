# TUR 全面重铸 Codex 分阶段施工说明书（T1–T8）

- 日期：2026-12-09
- 适用执行方：`/codex-executor`（或其他编码 Agent）
- 权威设计规约：[2026-12-09 TUR 土耳其系统全面重铸设计规约](../specs/2026-12-09-tur-overhaul-design.md)
- 视听资产配套：[2026-12-09 TUR 美术与外部音乐资产接入计划](../specs/2026-12-09-tur-art-and-audio-plan.md)
- 硬性工程与风格规范：[AGENTS.md](../../../AGENTS.md)、[docs/agent-style-guide.md](../../agent-style-guide.md)、[2026-12-05 日志表现层与事件弹窗统一设计规约](../specs/2026-12-05-je-ui-and-event-window-standard-design.md)

---

## 0. 施工前硬红线、弹性空间与 1.15 引擎避坑清单（Codex 必读）

> **边界与发挥空间原则**：本计划只冻结**架构目标、存档 API 边界、模块接口契约、引擎硬约束与文风/验收门禁**；以下部分留给下游施工 Agent 结合本地 1.15 最终数据库自主优化发挥：
> - 新增 `_v2` 内部临时变量/辅助 `scripted_effect` 的具体拆分方式；
> - 新增事件与按钮的剧情编排、台词润色、AI 权重细调与非核心过渡数值微调（只要保持各选项均有明确场景、无陷阱选项且满足“冷却 > 持续”与体感清晰原则）；
> - 在不违反全仓 CMF 表现层规范前提下，对局部 UI 悬浮文案与阶段格图标的细节打磨。

在修改任何文件之前，严格遵守以下 10 条硬红线：

1. **禁止触碰的外部模块与上游文件**：
   - 不得复制或调用同级外部包（`2050-firefall-core-balance`、`ffpa-building-pruning*`、`ffpa-techres-auto-pm-adapter`）的任何技术对象；
   - 不得覆盖 Firefall 上游 `TUR` 国家定义（`common/country_definitions`）或成立定义（`common/country_formation`）；
   - 不得修改共享 15 项区域工程的 `ffpa_<region>_complete` 变量语义或破坏 BYZ 西方整合接口。
2. **州 ID 严防同名陷阱**：
   - 高加索能源走廊的三个目标州必须是 **`STATE_ARMENIA`**、**`STATE_AZERBAIJAN`**、**`STATE_GREATER_CAUCASUS`**（**严禁使用 `STATE_GEORGIA`**，那是北美佐治亚州！）；
   - 汉志与红海护卫的两个目标州为 **`STATE_HEDJAZ`**、**`STATE_YEMEN`**。
3. **政党名 SGUI 防键冲突**：
   - 本仓库 13 个通用政党本地化键已在 `common/scripted_guis/ffpa_byzantium_party_names.txt` 绑定了 `ffpa_byz_*_party_name_sgui`。**禁止新建第二份覆盖这 13 个通用政党键的文件**；必须在现有 13 个 SGUI 中追加 `else_if = { limit = { country_definition = cd:TUR } ... }` 分支。
4. **排他身份门控**：
   - 所有 country scope 身份断言必须用 `country_definition = cd:TAG`（例如 `cd:TUR`、`cd:ZZZEASTERNTHRACEWOOD`、`cd:ZZZDIYARBAKIRCITY`），禁止仅写 `c:TAG ?= this`。
5. **国家集团事件 `create_power_bloc` 安全守卫**：
   - 执行前必须处理三种情况：① 若 `is_power_bloc_leader = yes`：绝不调用 `create_power_bloc`，改为直接向现有 `power_bloc` 施加专属集团修正与（有 DLC 且有空位时）追加原则；② 若 `is_in_power_bloc = yes` 且非领袖：先 `leave_power_bloc = yes` 再 `create_power_bloc`；③ 追加第二原则前必须包裹 `if = { limit = { has_dlc_feature = power_bloc_features } ... }`。
6. **玩家可见条件零裸变量**：
   - 所有日志 `possible`、非隐藏 `outcome.trigger`、按钮 `possible`、决议 `possible` 及它们调用的 `scripted_trigger` 中，禁止裸露 `has_variable` 或 `var:` 比较；内部门控进 `hidden_trigger`，面向玩家的真实状态条件用 `custom_tooltip` 绑定 `ffpa_journal_ui_l_*.yml` 键，并必过 `python3 tests/check_visible_variable_conditions.py`。
7. **CMF 表现层硬规范**：
   - 顶栏动态图标一律挂 `custom_widget_container_je_icon` 复用 `ffpa_journal_modifier_banner`，且在 `blockoverride "buffs"` 最外层加总 `visible` 防止空态残留渐变底框；同日志多修正禁止共用占位图标；
   - 进度条严格采用 VC 风格：禁用 `#tooltippable` 整行下划线、仅条名片段绑定 `#tooltip:[ROOT.GetCountry.GetTooltipTag],<key>`、整数用 `|0` 去 `.00`、前置布尔行不附 `+0`；
   - 常驻治理危机倒计时挂 `custom_widget_container_4`，危机条名内部禁止含冒号（用 `·` 或 `—`）。
8. **事件图与特殊窗口门禁**：
   - 尚未拿到外部制作方交付的新增 `.dds` 资产前，**脚本中禁止引用不存在的 `gfx/event_pictures/ffpa/*.dds` 路径**（否则 `tests/check_event_picture_sizes.py` 会直接报错！）；未交付新图前，先临时绑定已存在的验证 `.dds` 图或已启用的 3 张备用图（并在事件文件上方用 `# TODO(art): replace with ffpa_...` 标注待换图清单，配合视听计划一键替换）；
   - 本次新增 TUR 超事件与宽屏事件后，需同步更新 `tests/check_cmf_presentation.py`（若其中校验全仓特殊窗计数上限）及 `docs/superpowers/specs/2026-12-05-je-ui-and-event-window-standard-design.md` 配额登记（全仓超事件上限由 4 调至 6，但单局 TUR 仅会触发 2 个；宽屏由 8 调至 11）。
9. **存档 API 与旧档兼容**：
   - 保留全部既有 `_v1`/`_v2`/`_v3` 变量、旧修正定义与旧事件 ID；新增状态全部使用 `_v2` 后缀，所有迁移逻辑收口于幂等入口 `ffpa_migrate_tur_overhaul_v2`。
10. **本地化格式与文风清扫**：
    - 全部 `.yml` 保持 **UTF-8 BOM**、单行 `\n\n` 转义、中英双语键集合 100% 对齐；
    - 禁止本机启动 Victoria 3 游戏进程，交付报告严格区分「静态/脚本校验已通过」与「待实机视觉/引擎验收」。

---

## 1. 分阶段施工路线图（T1–T8）

建议 Codex 按以下 **8 个原子阶段**顺序推进；每完成一个阶段即运行该阶段的回归测试并确认零回归，再进入下一阶段。

### 阶段 T1：东地中海前身并行链与 TUR 建国超事件

**目标**：落地安纳托利亚与爱琴海两条并行轻量前身日志（覆盖全部 5 个开局城邦）、米迪耶林镇《海峡的抉择》分叉、以及 TUR 建国超事件 `ffpa_tur_flavor.102`。

- **新增文件**：
  - `common/journal_entries/ffpa_eastern_mediterranean_precursors.txt`：定义 `je_ffpa_pre_anatolian_unification_v2`（安纳托利亚）与 `je_ffpa_pre_aegean_unification_v2`（爱琴海），各带 1 条原生州数进度条（`0–8` / `0–6`）。
- **修改文件**：
  - `common/scripted_progress_bars/ffpa_eastern_mediterranean_progress_bars.txt`：新增前身核心州进度条 `ffpa_pre_anatolian_cores_bar_v2`、`ffpa_pre_aegean_cores_bar_v2`。
  - `common/scripted_triggers/ffpa_turkish_flavor_triggers.txt`：新增 5 个开局城邦与前身条件 trigger（无裸变量）。
  - `common/scripted_effects/ffpa_turkish_flavor_effects.txt` & `common/on_actions/ffpa_eastern_mediterranean_on_actions.txt`：
    - 在游戏开局/月度 ensure 中仅对 5 个城邦白名单做轻量过滤初始化，绝不遍历全世界国家；
    - 米迪耶林镇开局 14 天排入 `ffpa_tur_flavor.100`；马拉蒂亚自动开启安纳托利亚前身日志；迈索隆吉/阿格里尼翁/卡瓦拉自动开启爱琴海前身日志；
    - 在 `on_country_formed` 成立 `cd:TUR` 时记录前身来源 `ffpa_tur_founder_origin_v2` 并触发超事件 `ffpa_tur_flavor.102`（旧档若已有 `ffpa_tur_rebuild_anatolia_complete` 则跳过并置 `ffpa_tur_formation_superevent_fired_v2`）。
  - `common/static_modifiers/ffpa_turkish_flavor_modifiers.txt`：新增前身与建国初政 5 年修正。
  - `events/ffpa_turkish_flavor_events.txt`：新增 `ffpa_tur_flavor.100`、`.101`、`.102`（`gui_window = event_window_superevent_modern`）。
  - `events/ffpa_eastern_mediterranean_events.txt`：新增 `ffpa_flavor.67`（爱琴海城邦同盟阶段事件）。
  - 双语本地化：`ffpa_turkish_flavor_l_*.yml`、`ffpa_l_*.yml`、`ffpa_journal_ui_l_*.yml`、`ffpa_eastern_mediterranean_cmf_l_*.yml`。
- **阶段验收**：`validate_localization.py`、`check_visible_variable_conditions.py`、`check_eastern_accessibility.py`。

---

### 阶段 T2：路线准入解耦、高门共同体并行加速与 9 场中段辩论 + 9 项终局宪章重做

**目标**：彻底解除 `ffpa_flavor.2` 政体硬锁；高门《奥斯曼共同体》与《高门宪章》并行并加 `+0.5/月` 加速与首阻门槛诊断；实质化全部 9 场中段辩论（短期 6 年阵痛/红利 + 永久条款/意识形态改写 + 跨系统钩子）与 9 项 `_v2` 终局宪章。

- **修改文件**：
  - `events/ffpa_eastern_mediterranean_events.txt`：
    - 重写 `ffpa_flavor.2`：解除 Options A/B/C 的政体硬锁，改为全政体可选；选项 A 同时开启 `je_ffpa_tur_ottoman_commonwealth` 与 `je_ffpa_tur_charter_of_the_porte`；`event_image` 改为 `gfx/event_pictures/ffpa/ffpa_scene_public_address_wide.dds`；
    - 放宽 `ffpa_flavor.3` trigger（不再因中途改法卡死结算）。
  - `common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`：
    - 升级 `je_ffpa_tur_ottoman_commonwealth` 月度脉冲，改用 `ffpa_tur_commonwealth_{administration,civic,stability}_rate_v2`（支持 `+0.5/月` 加速）。
  - `common/journal_entries/ffpa_turkish_reconstruction_programs.txt`：
    - 移除 `je_ffpa_tur_charter_of_the_porte` 对 `ffpa_tur_ottoman_commonwealth_complete` 的阻塞前置；允许高门/共和国制宪期间通过首场事件顺势完成政体转制，并放宽共和国验收对投票权的过严锁死（改为非君主制即可）。
  - `common/script_values/ffpa_eastern_mediterranean_values.txt` & `common/script_values/ffpa_journal_forecasts.txt` & `common/customizable_localization/ffpa_eastern_mediterranean_cmf.txt`：
    - 新增 TUR 共同体三轴速率值与首阻门槛诊断，清除 `.00` 格式。
  - `common/ideologies/ffpa_eastern_mediterranean_ideologies.txt`：
    - 新增中段辩论永久改写所需意识形态（如 `ideology_ffpa_tur_civilian_republicanism_v2`、现代公共瓦克夫慈善变体、合作实业变体等）。
  - `common/static_modifiers/ffpa_turkish_flavor_modifiers.txt`：
    - 新增 9 场中段辩论的短期（6 年）与永久 `_v2` 制度条款修正（总计约 22 组清晰修正）；
    - 新增 9 项强化后的 `_v2` 终局宪章修正（保留全部旧 `_v1` 修正定义供旧档过渡）。
  - `events/ffpa_turkish_flavor_events.txt`：
    - 重构 `.10–.13`、`.20–.23`、`.30–.33` 全部选项效果，写入 6 年短期阵痛/红利 + 永久 `_v2` 条款/意识形态替换 + 跨系统标记变量。
  - `common/scripted_effects/ffpa_turkish_flavor_effects.txt`：编写旧档 `_v1 → _v2` 终局宪章与中段永久条款幂等迁移子程序。
- **阶段验收**：`validate_localization.py`、`check_visible_variable_conditions.py`、`check_cmf_presentation.py`、`test_tur_route_interest_group_identity.py`。

---

### 阶段 T3：边疆收复引擎全面重铸（10 条前线 + 软锁修复 + 奖惩与战后安置）

**目标**：全面对齐并差异化超越 BYZ M4——消除硬 `timeout` 与隐形 pending 槽，修复提前征服软锁，增补高加索能源走廊（总署）与汉志与红海护卫（高门），赋予全前线差异化永久州+国家奖励、开线动员、日志内撤回、路线专属战后抉择及三档战后行省安置。

- **新增文件**：
  - `common/scripted_buttons/ffpa_turkish_frontier_buttons.txt`：10 条前线的日志内主动撤回脚本按钮（和平且未达成目标时可用，3 年撤军修正 + 3 年冷却）。
- **修改文件**：
  - `common/journal_entries/ffpa_turkish_frontier_recovery.txt`：
    - 全部 8 条既有前线移除 `timeout`，改用月度计时 `ffpa_tur_front_<slug>_months_v2` + `default_bad` 已过月数警告条 + 日志内撤回按钮 + 战时顺延 `status_desc` + 顶栏动员图标；
    - 新增 `je_ffpa_tur_front_caucasus_corridor`（总署，20 年）与 `je_ffpa_tur_front_hejaz_red_sea`（高门，20 年）。
  - `common/scripted_progress_bars/ffpa_eastern_mediterranean_progress_bars.txt`：新增 10 条前线 `default_bad` 已过月数警告条。
  - `common/scripted_triggers/ffpa_turkish_flavor_triggers.txt`：
    - 新增 `ffpa_tur_front_prereq_<slug>_satisfied_v2`（完成变量 OR 完整拥有前置目标州），彻底根治提前占领软锁；
    - 将并发槽位 `ffpa_tur_frontier_slot_available_v1` 升级为最多同时运行 **2 条**前线。
  - `common/scripted_effects/ffpa_turkish_flavor_effects.txt`：
    - 补齐 2 条新前线的宣称授予/来源追踪/释放/前所有者追踪/完成/超时/撤回 effect；
    - 全 10 条前线开线赋予 8 年 `ffpa_tur_frontier_mobilization_v2`；
    - 完成后按前线授予永久州修正与永久国家修正，并记录日志期间新转入的目标州 `ffpa_tur_<slug>_postwar_target_v2` 供战后安置事件使用。
  - `common/static_modifiers/ffpa_turkish_flavor_modifiers.txt`：
    - 新增 10 组永久州奖励 + 10 组永久国家奖励 + 动员/撤军/超时失败修正 + 3 路线战后体制抉择修正 + 3 档战后行省安置修正。
  - `events/ffpa_turkish_flavor_events.txt`：
    - `ffpa_tur_flavor.60` 升格宽屏（`ffpa_scene_council_debate_wide.dds`），新增高加索与汉志选项；
    - `.61–.68` 与新增 `.161–.162` 接入路线专属战后体制二选一并触发对应行省安置事件 `.170–.179`；
    - 新增 `.163–.166`（新两线超时/撤回），重写 `.69–.84` 消除模板化公文并启用备用图 `ffpa_scene_mandate_revoked_event.dds` 与 `ffpa_scene_frontier_stalled_event.dds`。
  - `common/decisions/ffpa_turkish_flavor_decisions.txt`：旧全局撤回决议保留向后兼容或仅作为兼容后备（日志内按钮为主入口）。
- **阶段验收**：`validate_localization.py`、`check_visible_variable_conditions.py`、`check_cmf_presentation.py`、`check_event_picture_sizes.py`。

---

### 阶段 T4：三线专属中后期支柱、专属公司与名贵商品、国家集团与终局超事件

**目标**：打造 TUR 三条路线差异化且体量全面 ≥ BYZ 的中后期核心系统：安卡拉共和国双支柱（含事件直发国家集团）+ 重建总署《欧亚大陆陆桥总纲》（含 2 家新公司 & 2 种名贵商品）+ 三线终局超事件（`.119`/`.129`/`.139`）。

- **新增文件**：
  - `common/company_types/ffpa_turkish_companies.txt`：定义 `company_ffpa_sumer_eti_combines` 与 `company_ffpa_eurasian_corridor_power`（严格按 V3 `1.15` `building_types` / `extension_building_types` / `possible_prestige_goods` / `prosperity_modifier` / `ai_construction_targets` 书写，兼容 Tech & Res）。
  - `common/prestige_goods/ffpa_turkish_prestige_goods.txt`：定义 `prestige_good_ffpa_anatolian_alloy_steel`（`base_good = steel`）与 `prestige_good_ffpa_bosphorus_turbines`（`base_good = engines`）；若新 `.dds` 尚未交付，先临时指向经核验的原生名贵商品图标路径并标 `# TODO(art)`。
  - `common/journal_entries/ffpa_turkish_route_pillars.txt`：
    - `je_ffpa_tur_republic_modernization_v2`（共和国六矢现代改革盘，配 CMF 5 项阶段格与改革按钮）；
    - `je_ffpa_tur_republic_regional_pact_v2`（两海与近东和平协约，配 3 大方向进度条 + 3 枚互动外交按钮）；
    - `je_ffpa_tur_directorate_landbridge_v2`（总署欧亚大陆陆桥总纲，配 CMF 4 阶段工程格与总进度条）。
  - `common/scripted_buttons/ffpa_turkish_route_pillar_buttons.txt`：共和国改革推进按钮 + 外交峰会/顾问团/有限威慑 3 枚互动按钮 + 总署陆桥验收按钮。
- **修改文件**：
  - `common/scripted_progress_bars/ffpa_eastern_mediterranean_progress_bars.txt`：新增共和国改革条、安全协约 3 方向条、总署陆桥进度条。
  - `gui/ffpa_eastern_mediterranean_cmf.gui` & `common/customizable_localization/ffpa_eastern_mediterranean_cmf.txt`：新增共和国 5 专题阶段格、总署 4 阶段格及顶栏图标绑定。
  - `common/static_modifiers/ffpa_turkish_flavor_modifiers.txt`：新增 5 项共和国现代改革永久修正、国家集团专属修正 `ffpa_tur_ankara_pact_bloc_modifier_v2`、总署阶段及终局公司奖励修正（`country_max_companies_add = 1`、`country_company_throughput_bonus_add = 0.10`、`country_company_construction_efficiency_bonus_add = 0.10`）、以及三线终局超事件永久修正。
  - `events/ffpa_turkish_flavor_events.txt`：新增 `.110–.117`、`.119`（共和国终局超事件）、`.120–.121`、`.129`（总署终局超事件）、`.139`（高门终局超事件）。
  - `common/scripted_effects/ffpa_turkish_flavor_effects.txt` & `common/scripted_triggers/ffpa_turkish_flavor_triggers.txt`：接入 `create_power_bloc` 安全守卫（先查 `is_power_bloc_leader` / `is_in_power_bloc` / `has_dlc_feature = power_bloc_features`）、3 方向外交+保护国/附庸双轨统计、以及三线终局检查。
- **阶段验收**：`validate_localization.py`、`check_visible_variable_conditions.py`、`check_cmf_presentation.py`、`check_fiscal_costs.py`。

---

### 阶段 T5：重铸两大常驻治理日志（《中枢与行省》&《面包与首都》）

**目标**：彻底解决打卡化与数值倒挂，重构《中枢与行省》自然均衡点（含激进派、税收浪费州占比、合法性等 7 类因子）+ 3 档清晰流派 + 4 场动态博弈事件 + 政策杠杆按钮 + 路线化 3 阶段行政改革胜利闭环；重铸《面包与首都》工程/战时联动 + 3 大储备战略消耗出口 + 3 场民生事件 + 严守冷却 > 持续。

- **修改文件**：
  - `common/journal_entries/ffpa_permanent_governance_journals.txt`：
    - `je_ffpa_tur_imperial_registers_v1` 挂载 `custom_widget_container_2` 行政改革 3 阶段格、新增 3 阶段改革按钮，并将“胜利闭环” `outcome` 触发条件从 `always = no` 改为 `has_variable = ffpa_tur_center_reform_complete_v2`（附自然语言 `custom_tooltip`）；
    - 保持 `custom_widget_container_4` 条件隐藏危机条及 `custom_widget_container_je_icon` 顶栏图标（确保图标语义不重复）。
  - `common/script_values/ffpa_permanent_governance_values.txt` & `common/script_values/ffpa_journal_forecasts.txt`：
    - 新增 `ffpa_tur_center_target_v2`（计算 7 类均衡因子：集权法、宪章/中段选择、合法性、未整合州比例、税收浪费州比例 `tax_capacity < tax_capacity_usage`、激进派比例 `radical_fraction`、官僚赤字/违约）与收敛月变化 `ffpa_tur_register_monthly_balance_change_v1`；
    - 升级 `ffpa_tur_capital_monthly_reserve_change_v1` 纳入安纳托利亚/海峡工程韧性加值与战时/禁运/高恶名消耗因子；
    - 同步更新预测悬浮因子脚本值（确保只读、无 `+0` 前置行）。
  - `common/scripted_buttons/ffpa_permanent_governance_buttons.txt`：
    - 升级《中枢与行省》3 枚政策杠杆按钮（30/30/36 月冷却，12–15 月清晰红利）+ 新增 3 枚行政改革阶段按钮（按 `ffpa_tur_center_reform_stage_v2` 依次显隐）；
    - 升级《面包与首都》3 枚按钮：平价开仓（耗 25，24 月冷却/12 月持续）、战时军粮（耗 30，30 月冷却/12 月持续）、双模粮能平准/市价补库（≥60 消耗换贸工红利 30 月冷却/15 月持续；<60 补库 24 月冷却，危机可双倍覆写）。
  - `common/scripted_effects/ffpa_permanent_governance_effects.txt`：
    - 实现月度单次轻量州扫描（只对 `cd:TUR` 且日志激活时执行，单次遍历同时统计未整合州比例与税收浪费州比例，不遍历 pop 或建筑）；
    - 实现 3 阶段 12 个月改革施工、违约暂停、失败保留已完成阶段逻辑；
    - 实现低频动态博弈事件（`.140–.143`）与首都民生事件（`.146–.148`）4 年冷却调度。
  - `common/static_modifiers/ffpa_permanent_governance_modifiers.txt`：重平衡《中枢与行省》5 档修正、政策杠杆红利、3 阶段及《国家行政大典》6 项永久遗产、《面包与首都》首都都会级档位修正及 3 大战略消耗修正（注意首都专属修正施加在 `capital` 州 scope，全国红利施加在 country scope）。
  - `events/ffpa_turkish_permanent_governance_events.txt`：新增 `.140–.143`、`.145`、`.146–.148`，重写 `.90–.92` 文风（更名为《中枢与行省》语境）。
  - `gui/ffpa_eastern_mediterranean_cmf.gui` & `common/customizable_localization/ffpa_eastern_mediterranean_cmf.txt`：新增 `ffpa_tur_cmf_center_reform_phases` 阶段格，更新顶栏图标集合。
  - `localization/*/ffpa_permanent_governance_l_*.yml` & `ffpa_journal_forecasts_l_*.yml`：全面更名为《中枢与行省》（*The Center and the Provinces*），彻底清扫“簿册”用词。
- **阶段验收**：`validate_localization.py`、`check_visible_variable_conditions.py`、`check_cmf_presentation.py`、`check_fiscal_costs.py`。

---

### 阶段 T6：本土工程 M7 轻量化、《两洲之门》/《新海峡公约》与三场地区治理会议升级

**目标**：3 项安纳托利亚工程与《新海峡公约》按 M7 轻量化并补齐 CMF 逐州定位视图；《两洲之门》补齐 3 选 1；《安纳托利亚总规划大会》与《新海峡公约》升格宽屏；3 场地区治理会议去换皮并补齐共享工程完成即触发钩子。

- **修改文件**：
  - `common/journal_entries/ffpa_turkish_reconstruction_programs.txt`：轻量化黑海生命线、东部高原测绘、丘库罗瓦—幼发拉底与新海峡公约，挂入 `custom_widget_container_4` 的只读项目清单视图。
  - `tools/generate_cmf_project_widgets.py`：扩展生成器以覆盖这 4 项 TUR 工程，运行重新生成 `gui/ffpa_regional_development_cmf.gui` 与对应 loc，并保证 `python3 tools/generate_cmf_project_widgets.py --check` 通过。
  - `common/journal_entries/ffpa_imperial_regional_development.txt`：在 TUR 可参与的 10 个共享区域工程 `outcome.effect` 中追加 `if = { limit = { country_definition = cd:TUR } ffpa_check_tur_post_reconstruction_events_v1 = yes }`（不改动任何 BYZ 逻辑与 `ffpa_<region>_complete` 契约）。
  - `common/static_modifiers/ffpa_turkish_flavor_modifiers.txt` & `common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt`：强化 3 项本土工程永久州修正、新增《两洲之门》第 3 选项“海峡重工都会”修正、重做“要塞化海峡 `_v2`”修正、新增 3 场地区治理会议的路线×地区差异化长期修正（保留旧 `_v1` 8 年定义兼容旧档）。
  - `events/ffpa_eastern_mediterranean_events.txt`：`ffpa_flavor.4` 新增第 3 选项。
  - `events/ffpa_turkish_flavor_events.txt`：`.40`、`.41` 升格宽屏（配 `_wide.dds`）；`.50–.52` 接入真正按地区与路线区分的长期修正，消除文实不符。
- **阶段验收**：`python3 tools/generate_cmf_project_widgets.py --check`、`check_cmf_project_views.py`、`check_event_picture_sizes.py`、`validate_localization.py`。

---

### 阶段 T7：TUR 完整视觉身份包（动态国名 + 旗帜/COA + 政党名 SGUI）

**目标**：为 TUR 补齐对标并超越 BYZ 的动态国名、自定义旗帜/COA 与政党名显示，同时 100% 保留原版 TUR 定义兼容。

- **新增文件**：
  - `common/dynamic_country_names/ffpa_turkish_dynamic_names.txt`（`REPLACE_OR_CREATE:TUR`，保留原版 `dyn_c_ottoman_empire`，新增 7 组路线/政体动态国名）。
  - `common/flag_definitions/ffpa_turkish_flag_definitions.txt`（`REPLACE_OR_CREATE:TUR`，保留原版 6 组旗帜定义，新增 4 组高优先级路线/政体变体）。
  - `common/coat_of_arms/coat_of_arms/ffpa_turkish_flags.txt`（定义 `TUR_ffpa_porte_commonwealth`、`TUR_ffpa_ankara_republic`、`TUR_ffpa_directorate`、`TUR_ffpa_commune` 四个纯脚本纹章，只使用经 1.15 原版核验的纹理/图案）。
- **修改文件**：
  - `common/scripted_guis/ffpa_byzantium_party_names.txt`：在既有 13 个 SGUI 中分别追加 `else_if = { limit = { country_definition = cd:TUR } ... }`（按 `ffpa_tur_state_project_v1` 与政体返回土耳其专属政党名，绝不破坏 BYZ 与其他国家回退）。
  - 双语本地化：`ffpa_turkish_flavor_l_*.yml` 补齐全部动态国名、形容词与 13 组政党名键。
- **阶段验收**：`validate_localization.py` + 核查纹章引用的全部纹理路径均存在于 V3 `1.15` 原版 `gfx/coat_of_arms/`。

---

### 阶段 T8：全量双语文风清扫、外部音乐脚本骨架、自动化回归套件与文档收口

**目标**：对 TUR 全量既有与新增中英双语文本做一轮彻底的风格清扫；接入已存在的 3 张备用场景图；落地音乐骨架（外部 `.ogg` 尚未放入前使用注释化安全模板或条件占位，避免启动报错）；编写 `tests/check_tur_overhaul_v2.py` 并同步文档。

- **新增文件**：
  - `tests/check_tur_overhaul_v2.py`（对标 `tests/check_byz_overhaul_v2.py`，静态覆盖以下全部断言）：
    1. T1 前身双线 5 城邦门控、米迪耶分叉隔离、`ffpa_tur_flavor.102` 超事件与旧档防重弹；
    2. T2 `ffpa_flavor.2` 三路线全政体可选、共同体与宪章并行 + 三轴 `+0.5/月` 加速、9 场中段辩论全部具备永久+短期效果、9 项 `_v2` 终局宪章与旧档迁移；
    3. T3 10 条前线无硬 `timeout`、全配警告红条与日志内撤回按钮、提前征服不软锁、`STATE_GREATER_CAUCASUS` 等全部州 ID 合法（附 `--game-root` / `--upstream` 时核验）；
    4. T4 共和国 5 项改革 + `create_power_bloc` 安全守卫 + 双轨判定、总署 2 家新公司 & 2 种名贵商品 + 公司上限/吞吐奖励、三线终局超事件互斥；
    5. T5 《中枢与行省》7 因子均衡公式 + 3 阶段改革胜利闭环、《面包与首都》冷却严格大于持续（`cooldown > duration` 静态断言！）；
    6. T6 4 项本土/海峡工程 CMF 视图同步、3 场地区治理去换皮、共享工程补钩；
    7. T7 动态国名/旗帜/政党 SGUI 零冲突且纹理路径有效；
    8. T8 **文风黑名单硬扫描（专门针对 TUR 本地化文件）**：`0` 处破折号喊话选项（`ffpa_tur_flavor.*.[a-z]:.*——` 与 TUR `ffpa_flavor.*` 选项）、`0` 处 `核浩劫`/`铁血`/`衙署`/`复归`/`大火`/`烈火`/`天火`、`0` 处 `地契`、`0` 处 `簿册`（旧技术注释除外）、严控 `契约` 清零或仅限明确历史专名。
- **修改文件**：
  - `tools/ffpa_art_crops.json`：取消 `ffpa_scene_village_school`、`ffpa_scene_archive_registry`、`ffpa_scene_mandate_revoked` 的 `skip` 标记，用 `python3 tools/ffpa_png_to_dds.py`（若本地 `../ffpa-art-src` 存在）或按视听计划转换启用这 3 张既有备用图。
  - `localization/simp_chinese/{ffpa_turkish_flavor,ffpa_permanent_governance,ffpa_l,ffpa_eastern_mediterranean_cmf}_l_simp_chinese.yml` 及其对应英文文件：全量完成 T8 双语文风清扫与三线三声润色。
  - `tests/check_cmf_presentation.py`：同步更新特殊窗口计数基准（超事件与宽屏）。
  - `AGENTS.md`、`README.md`、`docs/风味路线/TUR-土耳其.markdown`、`docs/superpowers/specs/2026-12-05-je-ui-and-event-window-standard-design.md`：同步最新架构、存档 API 登记与验收边界。

---

## 2. 终验必跑测试清单（交付门禁）

施工完成提交前，`/codex-executor` 必须顺序运行以下全部命令并确认退出码为 `0`：

```bash
python3 tests/check_tur_overhaul_v2.py --game-root "$HOME/Library/Application Support/Steam/steamapps/common/Victoria 3/game"
python3 tests/check_byz_overhaul_v2.py
python3 tests/validate_localization.py
python3 tests/check_visible_variable_conditions.py
python3 tests/check_cmf_presentation.py
python3 tests/check_cmf_project_views.py
python3 tests/check_eastern_accessibility.py
python3 tests/check_event_picture_sizes.py
python3 tests/check_fiscal_costs.py
python3 tests/test_tur_route_interest_group_identity.py
python3 tools/generate_cmf_project_widgets.py --check
git diff --check
```

### 待实机游戏内验收项（本机不自动启动游戏，施工完成后须在总结中诚实单列）

1. 米迪耶林镇开局《海峡的抉择》双分叉与马拉蒂亚/3 个希腊城邦开局前身日志实际推进及转 tag 衔接；
2. 成立 `TUR` 时超事件 `ffpa_tur_flavor.102` 弹窗、音效/音乐 cue 与 11 核心州宣称；
3. `ffpa_flavor.2` 非君主制选择高门/重建总署、君主制选择安卡拉共和国时的顺势转制与共同体并行加速；
4. 10 条前线在战争中到期顺延、日志内撤回、提前征服解锁下游前线、战后体制与三档安置实际费用/整合效果；
5. 安卡拉共和国事件 `create_power_bloc`（未建集团新建 vs 已有集团升级）与保护国/外交条约双轨判定；
6. 重建总署 2 家新公司组建、2 种名贵商品生产与繁荣特效、公司上限 +1 与吞吐加成生效；
7. 《中枢与行省》7 因子均衡漂移实机手感、3 阶段改革胜利闭环及《面包与首都》三大储备战略消耗出口；
8. 动态国名、4 套新 COA 旗帜、13 组土耳其政党名在政体/路线切换下的实时刷新与老存档读档迁移无报错。

### T4–T5 交接接口

- 三路线支柱由 `ffpa_tur_ensure_route_pillars_v2` 幂等挂载；新文件按 journal、trigger、effect、value、button、SGUI 分层。共和国专题允许完整条件直接验收，或在基础法律及较低实体门槛下施工十二个月；违约/条件不足暂停。
- `.115` 仅在允许创建或退出旧集团时赋予组织；保留现有自建集团，DLC 控制安全身份及附加原则。三方向实时查询原生集团、条约、附属关系/自有枢纽。`.116` 请求交涉，`.118` 为接收方同意/拒绝；原版与 Firefall 地图没有独立亚历山大勒塔州，使用阿勒颇地区所属国家的保护协定，并保留塞浦路斯原生有偿转让。拒绝时只登记本模块自有且限时的宣称；不改上游州定义。
- 公司解锁由陆桥阶段标记或既有规划/工程选择查询；公司仍按原生公司创办与繁荣规则，不凭空建立。欧亚公司通过马达工业扩展经营者取得发动机商品生产能力。
- T5 沿用既有 JE 和余额/储备变量，`ffpa_tur_phase2_migrated_v2` 在外层旧版迁移标记之外独立执行一次，保留存档进度、不重放过去事件。每次央地脉冲只扫描一次自有州；完成最终行政改革后永久关闭对应 JE，已完成阶段永久保留。
- 上述展示接口与美术路径留给后续视觉任务；本阶段不启动游戏，也不替换尚未交付的 DDS。
