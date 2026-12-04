# BYZ 路线与数值系统深度重构实施规划（Codex-Executor 逻辑与机制篇）

> **日期**：2026-12-04  
> **执行分工**：本规划文档专供 **`codex-executor`** 实施全部脚本逻辑、触发器、效果、数值修正、CMF 只读容器挂载、生成器更新与回归测试。  
> **配套文案文档**：全部双语叙事文本、事件 `.t/.d/.f`/选项、按钮与修正 `_desc` 由 **Gemini** 按 [2026-12-04-byz-overhaul-prose-and-localization-plan.md](2026-12-04-byz-overhaul-prose-and-localization-plan.md) 接力填充。两者通过本文档约定的**本地化键契约（Key Contract）**严格对齐。  
> **工程红线**：全程遵守 [AGENTS.md](../../../AGENTS.md)（严格 `country_definition = cd:GRE / cd:BYZ` 排他身份门控、UTF-8 BOM、不破坏外部拆分包接口、不手改生成器产物、本机不启动游戏）。

---

## 0. 重构总纲与旧档兼容底线

1. **核心设计方向**：以 **A（宏大扩张与帝国消化闭环）** 为主轴，以 **B（三条互斥新罗马国本路线）** 作政治制衡；整体数值面向 Firefall + Tech & Res 中后期环境适度拉高存在感，同时配齐真实风险与机会成本。
2. **允许大刀阔斧重构，但守住“不炸旧档”底线**：
   - 不删除仍可能被旧档持有的旧 modifier / 旧 variable / 旧 JE 顶层定义（标记 `# Legacy save compatibility`）；
   - 新机制一律使用 `_v2` 键名或全新 `ffpa_byz_*` / `ffpa_gre_*` 前缀，旧档由幂等 `ensure` 入口平滑过渡；
   - 15 项地区建设与 `TUR` 共享，保留全部 `ffpa_<region>_complete` 完成变量，确保不破坏 `TUR` 的三场地区治理会议。
3. **本地化占位交付原则（Codex 阶段）**：
   - Codex 在完成全部脚本逻辑时，须在对应英文/简中本地化文件中为**所有新增键写入结构正确的占位文本（含完整动态 token 与格式闭合）**，保证 `python3 tests/validate_localization.py` 在 Codex 交付时即可 100% 通过；随后由 Gemini 逐批替换为最终高质量双语风味文本。

---

## 1. 模块 M1：废弃原版 `je_greek_nationalism`，新建自定义 `GRE → BYZ` 链

### 1.1 涉及文件
- `common/journal_entries/zzzz_ffpa_greek_nationalism_override.txt`
- `common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`
- `common/country_formation/ffpa_byzantium.txt`
- `common/decisions/ffpa_eastern_mediterranean_decisions.txt`
- `events/ffpa_formation_overrides.txt`
- `events/ffpa_eastern_mediterranean_events.txt`
- `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt`
- `common/scripted_effects/ffpa_eastern_mediterranean_effects.txt`
- `common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt`

### 1.2 核心机制改动
1. **静默停用原版 `je_greek_nationalism`**：
   - 修改 `zzzz_ffpa_greek_nationalism_override.txt`：`is_shown_in_lobby = { always = no }`、`is_shown_when_inactive = { always = no }`、`possible = { always = no }`；已有旧档活动实例通过 `invalid_outcome` 静默清理并由月度迁移接续到新日志，不再触发 `greece.1 / greece.4 / greece.5`。
2. **解除君主制硬锁**：
   - 修改 `common/country_formation/ffpa_byzantium.txt`：移除 `possible` 与 `ai_will_do` 中的 `country_has_monarchy_law = yes`。
   - 成立 `BYZ` 条件更新为：`country_definition = cd:GRE` + `ffpa_byz_foundation_territory_ready_v1 = yes`（10/12 核心地区，必含东色雷斯、阿提卡）+ `has_variable = ffpa_gre_new_rome_ambition_v2`（或旧档 `has_variable = embrace_ambitious_agenda_var`）。
   - `ffpa_byzantium` 既有政体文件 `00_ffpa_byzantine_governments.txt` 已含总统/议会执政官政体，无需新增政体即可自然支持非君主制 `BYZ`。
3. **新建自定义日志 `je_ffpa_gre_hellenic_destiny_v1`（《爱琴海的十字路口》）**：
   - **激活**：`country_definition = cd:GRE`，`is_subject = no`，未完成 `ffpa_gre_hellenic_destiny_complete_v1`。
   - **开场事件 `ffpa_flavor.60`**（`immediate` 触发，窗口 `event_window_widescreen_classic`）：二选一（A 精简双路线）：
     - **选项 A：现代希腊线（`ffpa_gre_path_v1 = 1`）**：拒绝帝国幻梦，聚焦现代希腊本土与爱琴海经贸；
     - **选项 B：新罗马雄心线（`ffpa_gre_path_v1 = 2`，同时设置 `ffpa_gre_new_rome_ambition_v2`）**：不限政体，确立东罗马法统目标并解锁 `BYZ` 成立；AI 权重维持约 2:1 倾向雄心线（原版/既有可达性约定）。
   - **完成条件与结果**：
     - 路线 1（现代希腊线）：拥有希腊 9 核心州 + `ffpa_gre_islands_and_mainland_complete` + 合法性 ≥ 60 + 官僚 ≥ 0 + 非战时 → 触发 `ffpa_flavor.61`，赋予永久修正 `ffpa_gre_modern_hellas_v1`（`country_prestige_mult = 0.15`、`state_trade_capacity_mult = 0.20`、`state_education_access_add = 0.10`、`state_pop_qualifications_mult = 0.15`、`country_bureaucracy_mult = 0.10`）。
     - 路线 2（新罗马雄心线）：成功成立 `BYZ` 后自动转入 `BYZ` 阶段（`invalid_outcome` 保留变量，或在成立回调中标记完成）；不再设置原版 `greece.5` 强行驱逐人口惩罚。
   - **旧决议处理**：`ffpa_request_eastern_roman_title` 仅保留为旧档兜底或改作路线 1 后期反悔切换入口（可选；若不再需要则限制为仅旧档存在 `embrace_megali_idea_var` 时显示）。
4. **`formation.3` 宣称收口**：
   - 修改 `events/ffpa_formation_overrides.txt`：将 `ffpa_grant_byzantine_justinianic_claims_v2` 替换为新 effect `ffpa_grant_byzantine_core_claims_v3 = yes`，**仅授予巴尔干与安纳托利亚核心战区宣称**（不再一次性发完东方/埃及/阿非利加/意大利/西班尼亚宣称）。

---

## 2. 模块 M2：《新罗马再加冕》去重 + 三条互斥“新罗马国本”路线（B 作制衡）

### 2.1 涉及文件
- `common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`（改造 `je_ffpa_byz_new_rome`）
- `events/ffpa_eastern_mediterranean_events.txt`（升级 `ffpa_flavor.6`）
- `common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt`
- `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt`

### 2.2 《新罗马再加冕》去重改造
- **移除重复的 10/12 领土检查**：成立 `BYZ` 时已校验 10/12 核心区，不再重复考核。
- **新完成条件**（聚焦“迁都稳盘与法统落定”）：
  - 首都位于 `STATE_EASTERN_THRACE`；
  - `government_legitimacy >= 55`，`bureaucracy >= 0`，`in_default = no`，`ffpa_has_no_insurrectionary_movement = yes`；
  - 至少 6 个核心州 `market_access >= 0.80`、`turmoil < 0.15`、`devastation < 0.10`。
- **完成效果**：标记 `ffpa_byz_new_rome_complete`，开启 `je_ffpa_byz_restore_new_rome`（首都基建）、解锁 15 项地区建设，并触发升级版 **`ffpa_flavor.6`《新罗马国本大议》**（窗口 `event_window_superevent_modern`）。

### 2.3 三条互斥“新罗马国本”路线（`ffpa_byz_polity_route_v2 = 1 / 2 / 3`）

在 `ffpa_flavor.6` 中三选一，写入持久变量 `ffpa_byz_polity_route_v2` 并施加对应永久修正（后续政体切换不静默改写国本）：

| 路线值 | 路线名称 | 永久国本修正 ID 与精确数值 | 与核心循环的机制制衡联动 |
|---|---|---|---|
| `1` | **紫衣与牧首**（正统皇权派） | `ffpa_byz_route_purple_patriarchate_v2`：<br>`country_authority_add = 250`<br>`country_legitimacy_headofstate_add = 12`<br>`state_assimilation_mult = 0.15`<br>`interest_group_ig_devout_approval_add = 3`<br>`country_law_enactment_speed_mult = -0.08` | • 共同体“稳定轴”额外加速；<br>• 公共体法统支柱危机容错略高；<br>• **代价**：《军役户与权门》月度基础压力 `+0.15`，知识分子/宪政改革更慢。 |
| `2` | **元老院与公法**（宪政罗马派） | `ffpa_byz_route_senate_public_law_v2`：<br>`country_bureaucracy_mult = 0.12`<br>`country_law_enactment_speed_mult = 0.10`<br>`country_law_enactment_success_add = 0.05`<br>`state_incorporation_speed_mult = 0.15`<br>`country_infamy_generation_mult = 0.10` | • 共同体“行政/公民轴”额外加速；<br>• 公共体平时主动施政冷却减免或代价略轻；<br>• **代价**：对外扩张恶名生成 `+10%`，战后选“凯旋乘胜”额外触发议会不满（知识分子/小市民 `-2` 短期好感）。 |
| `3` | **军区与统帅**（铁血军政派） | `ffpa_byz_route_strategoi_themes_v2`：<br>`unit_army_offense_mult = 0.08`<br>`unit_army_defense_mult = 0.08`<br>`unit_navy_offense_mult = 0.08`<br>`building_training_rate_mult = 0.15`<br>`country_military_goods_cost_mult = -0.08`<br>`country_legitimacy_base_add = -5` | • 复归战役动员效果增强，军事改革第 1 阶段更容易启动；<br>• **代价**：《军役户与权门》初始压力 `+15` 且月度基础压力 `+0.25`，公共体福祉/认同支柱更容易受战时动乱冲击。 |

> 旧档兼容：`ffpa_byz_civic_settlement` 与 `ffpa_byz_church_and_crown` 保留定义不删除；旧档若已完成 `ffpa_byz_new_rome_complete` 但缺少 `ffpa_byz_polity_route_v2`，根据旧修正自动推断为 2 或 1（不重弹 `ffpa_flavor.6`）。

---

## 3. 模块 M3：《罗马共同体》三轴提速

### 3.1 涉及文件
- `common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`（`je_ffpa_byz_rhomaic_commonwealth_v2`）
- `common/script_values/ffpa_eastern_mediterranean_values.txt`（新建或并入既有 script_values）
- `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt`

### 3.2 提速规则
- 维持 0–60 进度上限与三轴独立进退（不满足时 `-1/月`）。
- 满足当轴基础条件时，基础增速 `+1/月`，另加**最高 `+0.75/月`（或整数步进 `+1` 额外激励，推荐采用 `0.5` 步进并四舍五入显示，或直接 `add = 1.5` / `2`）**，将总耗时从死板 60 个月压缩至 **32–42 个月（约 3 年）**：
  - **行政轴加速（`+0.5/月`）**：满足 `ffpa_byz_polity_route_v2 = 2`（元老院派）或 `bureaucracy >= 250` 且 `government_legitimacy >= 75`；
  - **公民轴加速（`+0.5/月`）**：已通过 `law_multicultural` 或 `ffpa_byz_polity_route_v2 = 2`；
  - **稳定轴加速（`+0.5/月`）**：`government_legitimacy >= 75` 且 `ffpa_byz_polity_route_v2 = 1`（紫衣派）或 `is_at_war = no` 且无激进运动。
- 同步更新 CMF 进度条悬浮说明（`ffpa_eastern_mediterranean_cmf`），清晰显示基础 `+1` 与加速项来源。

---

## 4. 模块 M4：七大战区复归战役重构 + 全战区终局里程碑（核心闭环 A）

### 4.1 涉及文件
- `common/journal_entries/ffpa_byzantine_restoration_campaigns.txt`
- `common/scripted_buttons/ffpa_byzantine_restoration_buttons.txt`（新建，承载主动撤回按钮）
- `common/scripted_effects/ffpa_eastern_mediterranean_effects.txt`
- `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt`
- `common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt`
- `events/ffpa_eastern_mediterranean_events.txt`（升级 `.39–.47`，新增 `.64`、`.65`）

### 4.2 宣称按需授予与清理（复用 TUR 边疆前线的可靠模式）
- 巴尔干与安纳托利亚由成立 `BYZ` 时授予永久核心宣称；
- 其余 5 个外围战区（**东方、埃及、阿非利加、意大利、西班尼亚**）：
  - 在 `ffpa_flavor.39`（御前复归会议）授权开启对应战区时，逐州检查：若本国尚未拥有且尚无既有宣称，则添加宣称并登记逐州来源标记 `ffpa_byz_temp_claim_<state>_v2`；
  - 战区**超时失败**或**主动撤回**时，仅清理带有 `ffpa_byz_temp_claim_<state>_v2` 且仍未归本国拥有的临时宣称（已打下领土与原有外部宣称一律保留）。

### 4.3 战时延迟结算与主动撤回
- **移除硬编码 `timeout = ...` 的直接炸雷**，改为由战区 JE 自身 `on_monthly_pulse` 维护月数计数 `ffpa_byz_<region>_campaign_months_v2`（上限对应 120 / 144 / 180 个月 = 10 / 12 / 15 年）：
  - 达到期限时，若 `is_at_war = yes` 或 `is_diplomatic_play_committed_participant = yes`，进入**待和平结算状态**（不立刻判负，进度条/状态清晰提示）；和平后若仍未达标才结算失败。
- **新增主动撤回按钮**（挂于每条复归 JE）：
  - 条件：非战时、非外交博弈参与方；
  - 效果：清理该战区未夺取州的临时宣称，施加较轻的 3 年撤回惩罚 `ffpa_byz_restoration_withdrawal_v2`（`country_prestige_mult = -0.05`、`interest_group_ig_armed_forces_approval_add = -1`）与 3 年重试冷却（远轻于超时失败的 8 年惩罚 + 5 年冷却），触发简报事件 `ffpa_flavor.64`。

### 4.4 差异化战区永久遗产（主落对应州 + 少量全国光环）
每打通一个战区，立即向该战区所有本国控制州永久施加**战区特色州修正**，并向国家施加**少量差异化全国光环**（替代原千篇一律的 `prestige +1%, legitimacy +1`）：

| 战区 | 州级永久修正（落在该战区全部本国州） | 全国永久光环（少量差异化） |
|---|---|---|
| **巴尔干** | `ffpa_byz_balkans_restored_state_v2`：`state_tax_capacity_mult = 0.12`、`state_conscription_rate_mult = 0.10`、`state_infrastructure_add = 5` | `ffpa_byz_balkans_restored_v2`：`country_prestige_mult = 0.03`、`country_legitimacy_base_add = 2` |
| **安纳托利亚** | `ffpa_byz_anatolia_restored_state_v2`：`building_group_bg_manufacturing_throughput_add = 0.08`、`building_training_rate_mult = 0.12`、`state_tax_capacity_mult = 0.10` | `ffpa_byz_anatolia_restored_v2`：`country_prestige_mult = 0.03`、`country_bureaucracy_mult = 0.04` |
| **东方（黎凡特）** | `ffpa_byz_oriens_restored_state_v2`：`state_trade_capacity_mult = 0.20`、`state_migration_pull_mult = 0.15`、`state_tax_capacity_mult = 0.08` | `ffpa_byz_oriens_restored_v2`：`country_prestige_mult = 0.03`、`country_influence_mult = 0.05` |
| **埃及** | `ffpa_byz_aegyptus_restored_state_v2`：`building_group_bg_agriculture_throughput_add = 0.15`、`state_food_security_add = 0.10`、`state_infrastructure_add = 6` | `ffpa_byz_aegyptus_restored_v2`：`country_prestige_mult = 0.03`、`state_mortality_mult = -0.02` |
| **阿非利加** | `ffpa_byz_africa_restored_state_v2`：`building_shipyard_throughput_add = 0.15`、`state_trade_capacity_mult = 0.15`、`state_incorporation_speed_mult = 0.20` | `ffpa_byz_africa_restored_v2`：`country_prestige_mult = 0.03`、`unit_navy_defense_mult = 0.05` |
| **意大利（17州）** | `ffpa_byz_italia_restored_state_v2`：`building_group_bg_manufacturing_throughput_add = 0.10`、`state_pop_qualifications_mult = 0.15`、`state_education_access_add = 0.08` | `ffpa_byz_italia_restored_v2`：`country_prestige_mult = 0.08`、`country_authority_add = 150`、`country_legitimacy_base_add = 3`（事件 `.45` 同步升格为《重返七丘之城》大事件） |
| **西班尼亚** | `ffpa_byz_spania_restored_state_v2`：`building_group_bg_mining_throughput_add = 0.12`、`state_trade_capacity_mult = 0.20`、`building_shipyard_throughput_add = 0.10` | `ffpa_byz_spania_restored_v2`：`country_prestige_mult = 0.04`、`unit_navy_offense_mult = 0.05` |

> 动员 buff 同步升级：开启任意复归战区时，`ffpa_byz_restoration_campaign_mobilization_v2` 持续 10 年（`unit_army_offense_mult = 0.05`、`building_training_rate_mult = 0.15`、`country_military_goods_cost_mult = -0.08`），军区路线额外联动。

### 4.5 战后二选一重做（`.40–.46`）
- **选项 A：帝国和议 / 稳健消化（`ffpa_byz_restoration_settlement_v2`，5 年）**：
  - `country_infamy_decay_mult = 0.40`（大幅加强恶名衰减）；
  - `state_radicals_from_conquest_mult = -0.25`；
  - `interest_group_ig_armed_forces_approval_add = -1`、`country_diplomatic_play_maneuvers_mult = -0.10`（大幅减轻原版过重惩罚）；
  - **机制联动**：若《军役户与权门》活动，立即降低权门压力 `-8`。
- **选项 B：凯旋乘胜 / 趁热打铁（`ffpa_byz_restoration_triumph_v2`，5 年）**：
  - `country_prestige_mult = 0.10`、`country_legitimacy_base_add = 5`、`unit_army_offense_mult = 0.05`、`interest_group_ig_armed_forces_approval_add = 2`；
  - **机制联动**：若《军役户与权门》活动，立即推高权门压力 `+12`；若为元老院国本路线（`ffpa_byz_polity_route_v2 = 2`），额外触发议会掣肘（知识分子/小市民 `-2` 短期好感，3 年）。
- 后续三档行省战后安置事件（`.100–.106`）保留原优秀设计；若选择中/强档安置，额外微幅缓和权门压力 `-3 / -5`。

### 4.6 全战区终局里程碑（`ffpa_flavor.65`《重铸地中海秩序 / Renovatio Imperii》）
- **触发条件**：7 个战区完成标记 `ffpa_byz_*_restored_complete_v1` 全部达成，且未触发 `ffpa_byz_renovatio_imperii_complete_v1`（在任意战区完成或月度检查中触发）。
- **窗口**：`event_window_superevent_modern`。
- **永久奖励**：赋予 `ffpa_byz_renovatio_imperii_v1`（`country_prestige_mult = 0.20`、`country_authority_add = 200`、`country_legitimacy_base_add = 8`、`country_infamy_decay_mult = 0.25`、`state_incorporation_speed_mult = 0.25`），并在日志/公共体中大幅降低认同支柱动乱压力。

---

## 5. 模块 M5：《军役户与权门》重构（提前激活 + 扩张压力 + 硬门槛改革 + 胜利关闭）

### 5.1 涉及文件
- `common/journal_entries/ffpa_permanent_governance_journals.txt`（`je_ffpa_byz_military_households_v1`）
- `common/script_values/ffpa_permanent_governance_values.txt`
- `common/scripted_triggers/ffpa_permanent_governance_triggers.txt`
- `common/scripted_effects/ffpa_permanent_governance_effects.txt`
- `common/scripted_buttons/ffpa_permanent_governance_buttons.txt`
- `common/static_modifiers/ffpa_permanent_governance_modifiers.txt`
- `events/ffpa_byzantine_permanent_governance_events.txt`（新增 `ffpa_flavor.66`）

### 5.2 激活时机与胜利关闭
- **提前激活**：`country_definition = cd:BYZ`，未完成 `ffpa_byz_military_reform_complete_v2`，且满足 `OR = { has_variable = ffpa_byz_new_rome_complete  ffpa_byz_has_any_restoration_campaign_v2 = yes }`（不再苦等共同体完成）。
- **正式胜利关闭**：原 `outcome` 中 `trigger = { always = no }` 改为 `trigger = { has_variable = ffpa_byz_military_reform_complete_v2 }`！当第三阶段改革验收并完成 `ffpa_flavor.66` 终局定型后，清理临时权门档位与危机计数，**日志光荣胜利关闭**，留下永久帝国军制遗产。

### 5.3 现代与扩张双轨压力公式（`ffpa_byz_dynatoi_monthly_pressure_gain_v1` 升级）
- **扩张与军区来源（新增，与 A 强咬合）**：
  - 每条正在进行的复归战役：`+0.35 / 月`（同时开两条即 `+0.70`）；
  - 高恶名（`infamy >= 50`）：`+0.25 / 月`；
  - 军区与统帅国本（`route = 3`）：`+0.25 / 月`（紫衣派 `route = 1`：`+0.15 / 月`）；
  - 战后选“凯旋乘胜”：瞬时 `+12`；选“帝国和议”：瞬时 `-8`。
- **现代军政与土地来源（替代单一农奴制依赖）**：
  - 军方（`ig_armed_forces`）或地主（`ig_landowners`）为强势集团（`is_powerful = yes`）：各 `+0.30 / 月`（第 2/3 阶段改革后减半）；
  - 仍保留 `law_serfdom` / `law_tenant_farmers` / `law_peasant_levies`：分别 `+0.60 / +0.30 / +0.40`（对应改革后削减）；
  - 完成第 2 阶段“行省军政分立与清丈”后，所有非战区来源压力减半；西方统一地籍继续提供 `-0.25 / 月`。
- **压力档位微调（强化高压力的“危险甜头”与清晰痛感）**：
  - 0–24（受控）：`state_tax_capacity_mult = 0.08`、`state_conscription_rate_mult = 0.12`、`building_training_rate_mult = 0.10`；
  - 25–49（抬头）：`state_tax_capacity_mult = 0.04`、`state_conscription_rate_mult = 0.05`；
  - 50–74（坐大）：`unit_army_defense_mult = 0.05`、`building_group_bg_agriculture_throughput_add = 0.08`、`state_tax_capacity_mult = -0.08`、`country_bureaucracy_mult = -0.05`；
  - 75–89（尾大不掉）：`unit_army_defense_mult = 0.08`、`country_authority_add = 120`、`state_tax_capacity_mult = -0.12`、`country_bureaucracy_mult = -0.10`、`state_conscription_rate_mult = -0.10`；
  - 90–100（专权危机）：`unit_army_defense_mult = 0.10`、`country_authority_add = 150`、`state_tax_capacity_mult = -0.18`、`country_bureaucracy_mult = -0.15`、`state_conscription_rate_mult = -0.15`。

### 5.4 三阶段军制改革硬门槛重构（第 3 阶段适度拔高）
每阶段启动后运行 12 个月攻坚期（原 24 个月缩至 12 个月，但把难度前置到真实国力与改革门槛）：

| 阶段 | 启动硬门槛 | 攻坚期代价（12 个月） | 完成效果 |
|---|---|---|---|
| **阶段 1：现代军籍整编** | • 至少完成 **1 场复归战役**（或拥有 ≥ 60 个常备陆军营）；<br>• 解锁 `military_drill` 与 `enlistment_offices`；<br>• `bureaucracy >= 0`、`in_default = no`、无正在立法。 | 通过 `ffpa_flavor.51` 选择职业常备军或公民大规模征兵并立即落法，承受 12 个月整编成本。 | 权门压力 `-15`；切断征兵旧制压力源；解锁阶段 2。 |
| **阶段 2：行省军政分立与清丈** | • 阶段 1 已完成；<br>• 权门压力 `< 60`；<br>• 已废除 `law_serfdom` 且地主非强势（或已完成 2 场复归战役且合法性 ≥ 60）；<br>• 拥有至少 **15 个已整合州**；<br>• `bureaucracy >= 0`、`in_default = no`。 | 12 个月行政与投资池磨合成本。 | 权门压力 `-20`；大幅削减后续权门月度增速；解锁阶段 3。 |
| **阶段 3：帝国总参谋部与退伍军团（高门槛压轴）** | • 阶段 2 已完成；<br>• 至少完成 **3 场复归战役**；<br>• 拥有至少 **120 个常备陆军营**（或全国军工/兵工厂建筑总等级 ≥ 15）；<br>• 解锁高阶军事科技（核对 Firefall/T&R 中后期军科先例，如 `trench_works` / `general_staff`）；<br>• 权门压力 `< 45`；<br>• `government_legitimacy >= 60`、`gold_reserves > 0`、`bureaucracy >= 0`、无内战/起义运动。 | 12 个月财政（GDP 比例冻结周支出）+ 军费 `+5%` + 官僚 `-5%`。 | 触发终局抉择事件 **`ffpa_flavor.66`《帝国军制大典》**（`event_window_superevent_modern`），二选一永久遗产并**正式胜利关闭日志**：<br>• **A. 禁卫常备军团**（`ffpa_byz_legacy_imperial_guard_v2`）：`unit_army_offense_mult = 0.12`、`unit_army_defense_mult = 0.08`、`building_training_rate_mult = 0.20`、`unit_experience_gain_mult = 0.20`、`country_military_goods_cost_mult = 0.08`；<br>• **B. 现代军区防卫体系**（`ffpa_byz_legacy_modern_themes_v2`）：`unit_army_defense_mult = 0.15`、`state_conscription_rate_mult = 0.25`、`country_military_goods_cost_mult = -0.10`、`state_welfare_payments_add = 0.05`、`interest_group_ig_armed_forces_pol_str_mult = 0.15`。 |

---

## 6. 模块 M6：《罗马人的公共体》重构（平战双态按钮 + 独立修补 + 基线封顶）

### 6.1 涉及文件
- `common/journal_entries/ffpa_permanent_governance_journals.txt`（`je_ffpa_byz_public_polity_v1`）
- `common/scripted_buttons/ffpa_permanent_governance_buttons.txt`
- `common/scripted_triggers/ffpa_permanent_governance_triggers.txt`
- `common/scripted_effects/ffpa_permanent_governance_effects.txt`
- `common/static_modifiers/ffpa_permanent_governance_modifiers.txt`

### 6.2 核心改动
1. **单根支柱独立修补**：
   - 修改 `ffpa_monthly_byz_public_{law,welfare,recognition}_pillar_v1`：当支柱处于 `state = 3`（修复中）时，**仅要求该支柱自身健康**（如 `ffpa_byz_public_law_healthy_v1 = yes`），不再要求 `ffpa_byz_public_all_pillars_healthy_v1 = yes`。
2. **生活水平基线合理曲线与封顶上限**：
   - `ffpa_scan_byz_public_polity_states_v1` 改为**仅统计已整合州**的平均生活水平（用人口加权或已整合州达标比例），避免吞并大量未整合穷州导致福祉支柱瞬间崩盘；
   - 5 年复核棘轮改为**温和上升 + 硬封顶**：每次复核最多上调 `+0.5`（若当前已整合州均 SoL 高于基线），且**硬封顶于 `18.0`**（`clamp_variable max = 18`）；预警容忍度放宽至 `基线 - 1.5`。
3. **健康收益拉高存在感**：
   - `ffpa_byz_public_law_intact_v1`：`country_bureaucracy_mult = 0.08`、`country_law_enactment_speed_mult = 0.08`、`state_tax_capacity_mult = 0.06`；
   - `ffpa_byz_public_welfare_intact_v1`：`state_standard_of_living_add = 0.5`、`state_migration_pull_mult = 0.12`、`state_mortality_mult = -0.03`、`state_welfare_payments_add = 0.03`；
   - `ffpa_byz_public_recognition_intact_v1`：`country_legitimacy_base_add = 6`、`country_prestige_mult = 0.08`、`state_turmoil_effects_mult = -0.10`、`state_assimilation_mult = 0.10`。
4. **三个按钮升级为“平战双态主动施政工具”（冷却统一为 12 个月 / 1 年）**：
   - **当支柱处于警告/破裂（`state = 1 / 2`）**：维持原有紧急稳盘/开启修复行为（冷却 12 个月，破裂时允许单次双倍代价紧急强开）。
   - **当支柱处于健康（`state = 0`）**：按钮**保持可点击**，发动主动施政（持续 12 个月，冷却 12 个月，三者互不冲突）：
     - **法统按钮 → 《帝国新敕令》**（`ffpa_byz_public_law_proactive_v2`）：`country_law_enactment_speed_mult = 0.20`、`country_law_enactment_success_add = 0.08`，代价：`country_bureaucracy_mult = -0.06`、`country_authority_add = -100`；
     - **福祉按钮 → 《行省公共赈济》**（`ffpa_byz_public_welfare_proactive_v2`）：`state_standard_of_living_add = 0.75`、`state_turmoil_effects_mult = -0.20`、`state_migration_pull_mult = 0.15`，代价：冻结 12 个月财政周支出（`ffpa_fiscal_weekly_medium_v1`）；
     - **认同按钮 → 《帝国代表大会 / 首都庆典》**（`ffpa_byz_public_recognition_proactive_v2`）：`state_incorporation_speed_mult = 0.25`、`state_radicals_from_political_movements_mult = -0.25`、`state_loyalists_from_political_movements_mult = 0.25`，代价：`country_authority_add = -120`、`interest_group_ig_landowners_approval_add = -2`（加少量保守派激进）。

---

## 7. 模块 M7：15 项帝国地区建设重规划 + 西方整合提前触发

### 7.1 涉及文件
- `common/journal_entries/ffpa_imperial_regional_development.txt`
- `common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt`（全部 15 项 `ffpa_region_*`）
- `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt`（西方整合触发器）
- `tools/generate_cmf_project_widgets.py`（修改建筑条件后必须重新运行生成器并验证 `--check`！）

### 7.2 15 项地区建设重规划原则（TUR 与 BYZ 同步受益）
1. **放宽死板建筑门槛**：
   - 将各地普遍偏高/死板的单州固定高建筑等级（如多州同时要求 5 级官署 + 5 级铁路 + 4 级港口）统一梳理为**“核心枢纽州高标准 + 沿线配套州轻标准（如市场接入 ≥ 85%、动乱 < 20%、铁路/港口 2–3 级或择一达标）”**，消除为了做工程而在贫瘠小州硬造 5 级官署的憋屈感。
   - **保留全部 15 个 `ffpa_<region>_complete` 变量名**，确保 `TUR` 地区治理会议零破坏。
2. **强化 15 个地区的鲜明特色永久州 buff**（打破千篇一律的 `基建+6、贸易+15%`）：
   - **埃格纳提亚大道**：陆路干线枢纽（`state_infrastructure_add = 12`、`building_group_bg_infrastructure_throughput_add = 0.15`、`state_market_access_price_impact = 0.05`）；
   - **多瑙—色雷斯走廊**：边防与重工门户（`state_infrastructure_add = 10`、`building_group_bg_heavy_industry_throughput_add = 0.12`、`state_tax_capacity_mult = 0.15`）；
   - **爱琴海航运网**：商船与海贸中心（`state_trade_capacity_mult = 0.30`、`building_port_throughput_add = 0.20`、`state_migration_pull_mult = 0.20`）；
   - **安纳托利亚干线**：大陆工业腹地（`building_group_bg_manufacturing_throughput_add = 0.18`、`state_construction_mult = 0.12`、`state_pop_qualifications_mult = 0.15`）；
   - **黎凡特商道**：金融与服务中枢（`state_trade_capacity_mult = 0.25`、`building_group_bg_service_throughput_add = 0.15`、`state_tax_capacity_mult = 0.15`）；
   - **美索不达米亚水利**：石油/农业双引擎（`building_group_bg_agriculture_throughput_add = 0.20`、`building_group_bg_oil_extraction_throughput_add = 0.15`、`state_food_security_add = 0.15`）；
   - **尼罗河工程**：帝国大粮仓与人口池（`building_group_bg_agriculture_throughput_add = 0.25`、`state_birth_rate_mult = 0.08`、`state_tax_capacity_mult = 0.15`）；
   - **亚历山大—西奈轴线**：跨洋运河门户（`state_trade_capacity_mult = 0.35`、`building_port_throughput_add = 0.20`、`state_infrastructure_add = 12`）；
   - **伊弗里基亚滨海网**：地中海转运港（`state_trade_capacity_mult = 0.25`、`state_migration_pull_mult = 0.20`、`state_incorporation_speed_mult = 0.25`）；
   - **南意港群**：轻重工业与造船桥头堡（`building_group_bg_manufacturing_throughput_add = 0.15`、`building_shipyard_throughput_add = 0.15`、`state_trade_capacity_mult = 0.20`）；
   - **意大利都会轴线**：帝国头号工业与学术引擎（`building_group_bg_manufacturing_throughput_add = 0.20`、`state_pop_qualifications_mult = 0.20`、`state_education_access_add = 0.12`、`state_construction_mult = 0.10`）；
   - **亚得里亚军港群**：主力舰队基地（`building_shipyard_throughput_add = 0.25`、`building_naval_base_throughput_add = 0.15`、`state_infrastructure_add = 10`）；
   - **内海港群（西地中海航道）**：海权投射与海运（`building_shipyard_throughput_add = 0.18`、`state_trade_capacity_mult = 0.25`、`state_migration_pull_mult = 0.20`）；
   - **西班尼亚滨海**：矿冶与加工带（`building_group_bg_mining_throughput_add = 0.20`、`building_group_bg_manufacturing_throughput_add = 0.15`、`state_trade_capacity_mult = 0.18`）；
   - **古毛里塔尼亚滨海道**：大西洋门户与垦殖带（`building_group_bg_agriculture_throughput_add = 0.18`、`building_group_bg_mining_throughput_add = 0.15`、`state_migration_pull_mult = 0.20`）。

### 7.3 西方整合四大事件（`.30–.33`）提前触发
原触发条件要求完成 2 个西方大工程甚至特定意大利工程，导致整合红利来得太晚。重规划如下：
- **`ffpa_flavor.30`（地中海工业信贷）**：完成**任意 1 个西方地区工程**，或直接持有 ≥ 5 个西方白名单州即可触发；
- **`ffpa_flavor.31`（西方公民权章程 — 含动态整合速度 +75%/+50%/+25%）**：**大幅提前！**只要已拥有 `ffpa_rhomaic` 主流文化，且直接持有 ≥ 3 个西方白名单州（刚打进南意、埃及或北非即可触发），让整合加速真正帮玩家消化新地；
- **`ffpa_flavor.32`（西方地籍与税制）**：持有 ≥ 8 个西方白名单州，或完成任意 1 个意大利/北非/西班牙工程；
- **`ffpa_flavor.33`（西方行省代表制）**：完成任意 2 个西方工程，或完成意大利/阿非利加任意 1 场复归战役。

---

## 8. Codex-Executor 交付前必跑校验与新增回归测试

1. **重新生成只读组件**：
   - 运行 `python3 tools/generate_cmf_project_widgets.py` 更新 15 项地区建设的 CMF 逐州视图，并运行 `--check` 确认一致。
2. **既有全套回归**：
   - `python3 tests/validate_localization.py`
   - `python3 tests/check_cmf_presentation.py`
   - `python3 tests/check_cmf_project_views.py`
   - `python3 tests/check_eastern_accessibility.py`（同步更新新成立/国本/共同体断言）
   - `python3 tests/check_byz_reform_notification.py`（同步更新为 `.66` 终局抉择与日志关闭断言）
   - `git diff --check`
3. **新增专项回归脚本 `tests/check_byz_overhaul_v2.py`**：
   - 验证非君主制 `GRE → BYZ` 成立链、`je_greek_nationalism` 静默禁用、`formation.3` 仅发巴尔干+安纳托利亚核心宣称；
   - 验证 5 个外围战区的限时宣称授予、超时战时延后、主动撤回清理与保留已有领土；
   - 验证三条国本路线互斥与旧档推断；
   - 验证《军役户与权门》扩张压力源、三阶段硬门槛、`.66` 终局选择与日志胜利关闭；
   - 验证《罗马人的公共体》单根独立修补、12 个月平战双态按钮、已整合州 SoL 基线 18.0 封顶；
   - 验证西方整合 `.30–.33` 新前置触发与 7 战区终局 `.65` 触发条件。
4. **交付边界**：严格区分「静态与脚本子集检查通过」与「待游戏内实机视觉/引擎验收项」，并把冻结后的新增/改动本地化键清单交接给 Gemini。
