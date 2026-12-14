# BYZ 东罗马系统全面重铸设计规约（M1–M7）

- 日期：2026-12-05（2026-12-06 同步慢节奏冷却、进度条打磨与“光复/收复”用词规范）
- 状态：已实施（核心逻辑 `8486cbc`、双语润色 `8a23f5f`、UI/事件窗收口 `eb86659` 及 2026-12-06 二轮表现与冷却打磨已就绪），待游戏内实机验收
目标环境：Victoria 3 `1.15.*`、`2050: The Fire Falls` `0.1.*`、`2050 Firefall — Victoria 3 1.15 Compatibility` `1.*`、`[1.15] Tech & Res` `1.*`、`[1.15] Community Mod Framework` `1.*`（完整推荐加载顺序见 `AGENTS.md` §1）

---

## 1. 背景问题与重铸目标

早期 `GRE → BYZ` 链路沿用了原版 `je_greek_nationalism` 与相对保守的旧数值体系，在 Firefall + Tech & Res 1.15 环境中暴露出七类结构性体验问题：

1. **成立链割裂与强制锁政体**：沿用原版十九世纪希腊民族主义日志会强制要求君主制，并在失败时触发不合 2050 世界观的 `greece.5` 人口撤离与故土移除；同时 `formation.3` 一次性授予全套查士丁尼宣称导致边疆扩张失去节奏。
2. **建国后领土门槛重复验收且缺乏路线分化**：`je_ffpa_byz_new_rome` 重复检查成立时已满足的 10/12 州条件，而终局事件 `ffpa_flavor.6` 只有单一主线可开启《罗马人的共同体》。
3. **共同体耗时偏长**：三轴 0–60 固定每月 `+1`，缺乏与政体路线及执政质量的加速联动。
4. **七大战区收复缺乏弹性与差异化**：全部战区共享近乎相同的 `+1% 威望 / +1 合法性` 永久回报；硬性 `timeout` 在战争中直接爆雷且无主动撤回出口；和议方案惩罚过重；全战区收复后缺少终局里程碑。
5. **《军役户与权门》无胜利闭环且压力源偏窄**：启动偏晚、难以与扩张期形成张力，三阶段改革完工后日志仍悬置且缺乏终局军制遗产选择。
6. **《罗马人的公共体》修柱锁死与被动操作**：单柱断裂修复要求三柱同时健康 6 个月，全国生活水平基线被未整合征服州拖累且无限上抬，按钮在正常期闲置。
7. **十五项地区工程建筑门槛僵化、回报同质，西方整合触发过晚**：多州要求同步堆砌大量指定建筑，奖励差异不足；四场西方整合会议在全图收复末期才触发，错过中后期治理体验。

本次 M1–M7 重铸在不破坏既有存档 API、不改变 TUR 共享地区建设边界的前提下，对上述七个环节完成系统级重设计。

---

## 2. M1–M7 已实施机制细则

### M1：自有 `GRE → BYZ` 成立链（彻底解耦原版希腊民族主义）

- **静默停用原版 `je_greek_nationalism`**：在 [00_greek_nationalism.txt](../../../common/journal_entries/00_greek_nationalism.txt) 中将其 `possible`、`is_shown_in_lobby`、`is_shown_when_inactive` 全部设为 `always = no`，无效化分支设为 `always = yes`，彻底移除原版 `greece.5` 人口撤离与故土销毁路径。 若后载世界观适配包，由该包的同路径文件接管原版日志。两种组合均保留风味包的自有路线。
- **新建自有日志 `je_ffpa_gre_hellenic_destiny_v1`（《爱琴海的十字路口》）**：
  - 适用条件：`ffpa_gre_destiny_eligible_v2`（`country_definition = cd:GRE`、`is_subject = no`、未完成 `ffpa_gre_hellenic_destiny_complete_v1`）。
  - 立即触发开场抉择事件 `ffpa_flavor.60`，在两条互斥路线（`ffpa_gre_path_v1 = 1 / 2`）之间二选一：
    1. **现代希腊路线（`ffpa_gre_path_v1 = 1`）**：拒绝帝国旧梦，完成《群岛与大陆》并完整持有 9 个希腊成立州、合法性 ≥ 60、官僚余额 ≥ 0 且和平时完成日志，触发 `ffpa_flavor.61` 并永久获得 `ffpa_gre_modern_hellas_v1`（威望 `+15%`、贸易容量 `+20%`、教育机会 `+10%`、资质 `+15%`、官僚产出 `+10%`）。
    2. **新罗马雄心路线（`ffpa_gre_path_v1 = 2`）**：设置 `ffpa_gre_new_rome_ambition_v2`，解锁 `BYZ` 成立。
  - 旧档兼容：若已有历史变量 `embrace_ambitious_agenda_var` 或 `no_megali_idea_var`，初始化自动识别并免弹窗对齐路径。
- **解除 `BYZ` 君主制硬锁**：[common/country_formation/ffpa_byzantium.txt](../../../common/country_formation/ffpa_byzantium.txt) 仅要求 `country_definition = cd:GRE`、`ffpa_byz_foundation_territory_ready_v1`（10/12 完整地区，含东色雷斯与阿提卡）及 `ffpa_gre_has_roman_ambition_v2`（不再要求君主制）。
- **收窄建国初始宣称**：[events/ffpa_formation_overrides.txt](../../../events/ffpa_formation_overrides.txt) 的 `formation.3`（保留为全仓 2 个超事件之一）改调 `ffpa_grant_byzantine_core_claims_v3`，仅授予巴尔干（23 州）与安纳托利亚（11 州）核心腹地永久宣称；外围五大战区改为在御前会议开线时按需授予临时宣称。

### M2：《新罗马再加冕》去重与三条互斥政体路线

- **`je_ffpa_byz_new_rome` 去重验收**：不再重复检查 10/12 领土，聚焦立国稳态——首都位于东色雷斯、合法性 ≥ 55、官僚余额 ≥ 0、未违约、无起义性运动、12 核心区中至少 6 州市场接入 ≥ 80%、动乱 < 15%、荒废 < 10%。
- **完成解锁与三条互斥路线（`ffpa_flavor.6`）**：完成后自动开启《复兴新罗马》（`je_ffpa_byz_restore_new_rome`），弹出《新罗马的第二次奠基》（`ffpa_flavor.6`），在三条互斥永久路线（`ffpa_byz_polity_route_v2 = 1 / 2 / 3`）中择一，且**三条路线均可开启《罗马人的共同体》**：

| 路线值 | 路线与永久修正 ID | 核心收益与代价 | 跨系统联动 |
|---|---|---|---|
| `1` | 紫袍与牧首座（`ffpa_byz_route_purple_patriarchate_v2`） | 权威力 `+250`、元首合法性 `+12`、同化 `+15%`、虔信者赞同 `+3`、立法速度 `-8%` | 合法性 ≥ 75 时共同体稳定轴 `+0.5/月`；公共体法统恶化上限由 12 延至 15；权门月压力 `+0.15` |
| `2` | 元老院与公法（`ffpa_byz_route_senate_public_law_v2`） | 官僚产出 `+12%`、立法速度 `+10%`、立法成功率 `+5%`、整合速度 `+15%`、恶名产生 `+10%` | 共同体行政轴与公民轴各 `+0.5/月`；和平时公共体主动法统按钮获 12 月官僚 `+2%` 返还；凯旋触发元老院反对（知识分子/小市民赞同 `-2`） |
| `3` | 军区与将帅（`ffpa_byz_route_strategoi_themes_v2`） | 陆军攻防各 `+8%`、海军船体伤害 `+8%`、训练率 `+15%`、军用品成本 `-8%`、基础合法性 `-5` | 军制改革一阶段常备军门槛由 60 降至 50；权门月压力 `+0.25`；战时公共体福祉/认同判定略微收紧 |

- **旧档迁移**：`ffpa_ensure_eastern_mediterranean_v2` 依据既有 `ffpa_byz_church_and_crown` / `ffpa_byz_civic_settlement` 幂等映射 `ffpa_byz_polity_route_v2`（1 / 2）并替换为对应 `_v2` 永久修正，不重复弹事件。

### M3：《罗马人的共同体》加速机制

- [common/script_values/ffpa_eastern_mediterranean_values.txt](../../../common/script_values/ffpa_eastern_mediterranean_values.txt) 定义三轴速率值（`ffpa_byz_commonwealth_{administration,civic,stability}_rate_v2`）：
  - 达标基础 `+1.0/月`，失标 `-1.0/月`，区间保持 `0–60`；
  - 达标时满足对应加速条件额外 `+0.5/月`（上限 `+1.5/月`）：
    - **行政轴**：政体路线 2，或官僚余额 ≥ 250 且合法性 ≥ 75；
    - **公民轴**：政体路线 2，或实行多元文化；
    - **稳定轴**：政体路线 1 且合法性 ≥ 75，或和平且无激进度 ≥ 65 的政治运动。

### M4：七大战区收复重铸与《重铸地中海秩序》终局

- **核心与外围宣称分离**：巴尔干（15 年 / 180 月）与安纳托利亚（12 年 / 144 月）使用建国永久宣称；东方大区（12 年）、埃及（10 年）、阿非利加（12 年）、意大利（15 年）、西班尼亚（10 年）五个外围战区在御前收复会议（`ffpa_flavor.39`）开线时按州授予临时宣称（`ffpa_byz_<region>_grant_campaign_claims_v2`），并在完成、失败、撤回或失效时通过 `ffpa_byz_<region>_release_campaign_claims_v2` 清理未取得的自有临时宣称（保留已有宣称与已取得州）。
- **战争/外交博弈延缓到期 + 警告进度条 + 主动撤回**：
  - 移除硬性 `timeout`，改用逐月计时 `ffpa_byz_<region>_campaign_months_v2` 并同步镜像至各战区 `default_bad` 已过月数警告进度条（移除常态文字状态框，仅战时/外交博弈顺延时显示顺延提示）；期满仅在 `ffpa_byz_campaign_peace_v2 = yes`（和平且未作为承诺方介入外交博弈）时结算超时失败（8 年 `ffpa_byz_restoration_failure_v1` + 5 年重试冷却）。
  - 新增七个战区主动撤回按钮（[common/scripted_buttons/ffpa_byzantine_restoration_buttons.txt](../../../common/scripted_buttons/ffpa_byzantine_restoration_buttons.txt)），仅和平且未达成目标时可用，触发 `ffpa_flavor.64`，承担较轻的 3 年撤军惩罚（`ffpa_byz_restoration_withdrawal_v2`：威望 `-5%`、军方赞同 `-1`）与 3 年重试冷却。
- **开线动员升级**：`ffpa_byz_restoration_campaign_mobilization_v2`（陆军进攻 `+5%`、训练率 `+15%`、军用品成本 `-8%`）。
- **七大战区差异化永久州 + 国家奖励**（`ffpa_byz_<region>_restored_state_v2` 与 `ffpa_byz_<region>_restored_v2`）：
  - **巴尔干**：州税收能力 `+12%`、征兵率 `+10%`、基建 `+5`；国威望 `+3%`、合法性 `+2`。
  - **安纳托利亚**：州制造业吞吐 `+8%`、训练率 `+12%`、税收能力 `+10%`；国威望 `+3%`、官僚产出 `+4%`。
  - **东方大区**：州贸易容量 `+20%`、移民吸引 `+15%`、税收能力 `+8%`；国威望 `+3%`、影响力 `+5%`。
  - **埃及**：州农业吞吐 `+15%`、粮食安全 `+10%`、基建 `+6`；国威望 `+3%`、人口死亡率 `-2%`。
  - **阿非利加**：州船厂吞吐 `+15%`、贸易容量 `+15%`、整合速度 `+20%`；国威望 `+3%`、海军受船体伤害 `-5%`。
  - **意大利**（收复事件 `ffpa_flavor.45` 升格为宽屏《重返七丘之城》）：州制造业吞吐 `+10%`、资质 `+15%`、教育机会 `+8%`；国威望 `+8%`、权威力 `+150`、合法性 `+3`。
  - **西班尼亚**：州采矿吞吐 `+12%`、贸易容量 `+20%`、船厂吞吐 `+10%`；国威望 `+4%`、海军船体伤害 `+5%`。
- **重做战后和议 vs 凯旋**：
  - **5 年和议**（`ffpa_byz_restoration_settlement_v2`）：恶名衰减 `+40%`、征服激进派 `-25%`、外交博弈机动 `-10%`、军方赞同 `-1`，并使权门压力 `-8`。
  - **5 年凯旋**（`ffpa_byz_restoration_triumph_v2`）：威望 `+10%`、合法性 `+5`、陆军进攻 `+5%`、军方赞同 `+2`，权门压力 `+12`；若为元老院路线（`route = 2`），另触发 `ffpa_byz_restoration_senate_opposition_v2`（知识分子与小市民赞同各 `-2`）。
- **全七战区终局超事件（`ffpa_flavor.65`）**：七大战区全部收复后通过 `ffpa_byz_check_renovatio_v2` 唯一触发超事件《重铸地中海秩序》（`ffpa_flavor.65`，全仓 2 个超事件之一），永久赋予 `ffpa_byz_renovatio_imperii_v1`（威望 `+20%`、权威力 `+200`、合法性 `+8`、恶名衰减 `+25%`、整合速度 `+25%`），并将公共体认同支柱的动乱州容忍比例翻倍。

### M5：《军役户与权门》扩容、三阶段硬门槛与胜利闭环

- **提前激活**：`ffpa_byz_military_households_ready_v2` 放宽为完成《新罗马再加冕》或开启任意一条光复战区即可触发（不再等待共同体完成）。
- **现代与扩张压力源**（`ffpa_byz_dynatoi_monthly_pressure_gain_v1`）：强势军队 `+0.3`、强势地主 `+0.3`、农奴制 `+0.6`、佃农制 `+0.3`、一阶段前农民征召 `+0.4`、恶名 ≥ 50 `+0.25`、路线 1 `+0.15`、路线 3 `+0.25`（二阶段完成后以上基础源减半）；每条活动光复战区另 `+0.35`；实行西方统一地籍（`ffpa_byz_western_cadastre_choice_v2 = 1`）每月 `-0.25`。压制权门的三项按钮冷却于 2026-12-06 调整为 24 / 24 / 36 个月（清查免税、赎回村社、连带税）。
- **三阶段 12 个月硬门槛改革**（每阶段施工统一为 12 个月，违约暂停）：
  1. **一阶段·重编军役户籍**（`ffpa_byz_military_register_reform_ready_v1`）：科技 `military_drill` + `enlistment_offices`、官僚 ≥ 0、未在立法，且至少收复 1 个战区或常备军 ≥ 60（路线 3 降至 50）；启动后落实职业军队或大规模征兵。
  2. **二阶段·清丈田产与军役**（`ffpa_byz_land_tenure_ready_v2`）：完成一阶段、权门压力 < 60、官僚 ≥ 0、≥ 15 个已整合州，且满足“非农奴制且地主非强势”或“至少收复 2 个战区且合法性 ≥ 60”；完成后结构压力源减半。
  3. **三阶段·帝国总参谋部与军需安置院**（`ffpa_byz_general_staff_ready_v2`）：完成二阶段、权门压力 < 45、至少收复 3 个战区、科技 `trench_works`、合法性 ≥ 60、黄金储备 > 0、官僚 ≥ 0，且常备军 ≥ 120 或军工建筑（轻武器/弹药/火炮厂）总等级 ≥ 15。
- **胜利终结与军制遗产抉择（`ffpa_flavor.66`）**：三阶段完工时永久授予 `ffpa_byz_supply_veterans_welfare_v1`（福利金 `+10%`），弹出《帝国军制大典》（`ffpa_flavor.66`）二选一永久遗产——**帝国近卫军团**（`ffpa_byz_legacy_imperial_guard_v2`：进攻 `+12%`、防御 `+8%`、训练 `+20%`、经验获取 `+20%`、军用品成本 `+8%`）或**现代军区制**（`ffpa_byz_legacy_modern_themes_v2`：防御 `+15%`、征兵率 `+25%`、军用品成本 `-10%`、福利金 `+5%`、军队政治力量 `+15%`），同时设置 `ffpa_byz_military_reform_complete_v2` 并**正式以胜利完成《军役户与权门》日志**，清除权门压力档位修正与危机计时。

### M6：《罗马人的公共体》独立修柱、已整合州基线封顶与双模按钮

- **单柱独立修复**：法统、福祉、认同三柱断裂后各自进入修复，只需本柱条件健康 6 个月即可独立复原，不再要求三柱同时健康。
- **已整合州生活水平基线封顶**：`ffpa_scan_byz_public_polity_states_v1` 按已整合州人口加权计算 `ffpa_byz_public_incorporated_sol_v2`，过滤未整合征服州波动；历史基线 `ffpa_byz_public_sol_baseline_v1` 缓升并封顶于 `18.0`。
- **加强健康支柱回报**：法统（官僚 `+8%`、立法速度 `+8%`、税收能力 `+6%`）、福祉（生活水平 `+0.5`、移民吸引 `+12%`、死亡率 `-3%`、福利金 `+3%`）、认同（合法性 `+6`、威望 `+8%`、动乱影响 `-10%`、同化 `+10%`）。
- **三支柱稳固度绿条与 24 个月冷却双模式按钮**：
  - 三支柱条面升级为 0–100% 满绿稳固条（完好 100%、警告按剩余稳固点数回落、破裂 0%、修复中按月回升至 100%），危机倒计时迁至条件隐藏的 `custom_widget_container_4`。
  - 三项按钮冷却于 2026-12-06 调整为 **24 个月**（主动施政维持 12 个月，形成 12 个月空窗；支柱跌入预警/破裂时仍可提前紧急覆写进入止损或修复）：
    - 支柱处于**健康状态（state = 0）**时，主动触发 12 个月强力行政/救济/议会施政（`ffpa_byz_public_{law,welfare,recognition}_proactive_v2`；路线 2 和平时法统按钮另享 `ffpa_byz_public_senate_rebate_v2` 官僚 `+2%` 返还）。
    - 支柱处于**预警/断裂状态（state = 1 / 2）**时，执行原有的稳控保护或断裂修复。

### M7：十五项地区建设轻量化与西方整合前置

- **锚点州 + 配套州结构**：[common/journal_entries/ffpa_imperial_regional_development.txt](../../../common/journal_entries/ffpa_imperial_regional_development.txt) 15 项工程改为“1 个锚点州承担核心枢纽建筑要求 + 其余配套州统一为市场接入 ≥ 85%、动乱 < 20% 与 1 项 2 级基础交通/港务设施”，降低机械堆建负担；同时为全部 15 项 `ffpa_region_*` 永久州修正赋予 3–4 项差异化专精（与 TUR 共享工程保持 `ffpa_<region>_complete` 变量契约不变）。
- **西方整合四会议显著前置**（`ffpa_check_western_integration_events`）：
  - `ffpa_flavor.30`（地中海投资大会，7 天后）：完成任意 1 项西方工程，或持有 ≥ 5 个西方整合白名单州（`ffpa_byz_western_investment_ready_v2`）。
  - `ffpa_flavor.31`（西方诸省田土总清丈，21 天后）：持有 ≥ 8 个西方整合白名单州，或完成任意意大利/西班尼亚/古毛里塔尼亚/伊弗里基亚/亚历山大—西奈工程（`ffpa_western_tax_settlement_ready`）。
  - `ffpa_flavor.32`（西方罗马公民权大章程，35 天后）：主流文化含 `cu:ffpa_rhomaic` 且持有 ≥ 3 个西方整合白名单州（`ffpa_western_civic_extension_ready`）。
  - `ffpa_flavor.33`（西方诸省的帝国议席，21 天后）：完成任意 2 项西方工程，或完成意大利/阿非利加收复战区（`ffpa_byz_western_representation_ready_v2`）。

---

## 3. 有意排除项与存档 API 边界

- **未改动对象**：不重编号或删除任何既有的 `_v1` 存档变量、事件 ID、`ffpa_<region>_complete` 完成标志、战后安置档位与前所有者追踪键；旧修正 `ffpa_byz_church_and_crown`、`ffpa_byz_civic_settlement`、`ffpa_byz_restoration_*_v1`、`ffpa_byz_<region>_restored_v1` 保留定义以防旧档断链。
- **不复制 TUR 架构**：BYZ 政体路线只作用于国家制度性格与联动，不照搬 TUR 的三条独立政治日志和路线利益集团身份包；TUR 的地区治理会议、边疆收复和常驻治理均未受本次 BYZ 改造影响。
- **与后续 UI 规范的配合**：本轮新增与改动的日志、按钮、进度条、条件与事件窗均已由 [2026-12-05 日志表现层与事件弹窗统一设计规约](2026-12-05-je-ui-and-event-window-standard-design.md) 完成统一收口。

---

## 4. 验证记录与边界

- **已通过静态与脚本子集验证**：
  - `python3 tests/check_byz_overhaul_v2.py`（覆盖 GRE 双路线、旧档路由迁移、共同体三轴加速、七战区 128 种终局组合与外围宣称释放、战争延缓到期与撤回、三阶段硬门槛改革、公共体单柱独立修柱与 18.0 封顶、15 项工程结构及西方整合条件；附带 `--game-root` / `--upstream` 时核验全部 modifier 类型、四项军事科技与三类军工建筑）。
  - `python3 tests/validate_localization.py`、`python3 tests/check_eastern_accessibility.py`、`python3 tests/check_byz_reform_notification.py`、`python3 tests/check_cmf_presentation.py`、`python3 tests/check_cmf_project_views.py`、`python3 tests/check_visible_variable_conditions.py`。
- **尚未完成的实机验证（本机禁止启动游戏）**：
  - 实际游戏内 `GRE → BYZ` 非君主政体成立流程、动态国名/政体称谓/党名与旗帜显示；
  - 外围战区临时宣称增删与战争延期结算、主动撤回、战后安置费用与官僚扣除的实机引擎行为；
  - 公共体与权门日志在新开局、跨版本旧档读档、改 tag 与 AI 行为下的表现。
