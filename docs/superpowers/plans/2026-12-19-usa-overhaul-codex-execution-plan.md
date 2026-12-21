# USA 与北美前身全面重铸 Codex 施工说明书（U1–U10）

- **日期**：2026-12-19
- **状态**：需求与三轮 `/grill-me` 深度设计定稿，直接交由 **GPT 单模型 `/codex-executor` 多路并行流水线**施工（不涉及多模型切换）
- **关联权威文档**：
  - 仓库总规约：[AGENTS.md](../../../AGENTS.md)
  - 模块依赖与覆盖登记：[docs/development/modules.md](../../development/modules.md)
  - 北美与美国模块规约：[docs/development/north-america.md](../../development/north-america.md)
  - CMF 与日志界面规范：[docs/development/cmf.md](../../development/cmf.md)、[docs/journal-regression.md](../../journal-regression.md)
  - 表现层、文风与美术规约：[docs/agent-style-guide.md](../../agent-style-guide.md)、[2026-12-05 日志表现层与事件弹窗统一设计规约](../specs/2026-12-05-je-ui-and-event-window-standard-design.md)、[2026-12-03 FFPA 自定义美术资产规约](../specs/2026-12-03-ffpa-custom-art-assets-spec.md)
  - 同仓库平行施工参照：[2026-12-17 TUR & BYZ 精修 Codex 施工说明书](2026-12-17-tur-byz-refinement-codex-execution-plan.md)
- **目标运行环境**：Victoria 3 `1.15.*`、`2050: The Fire Falls`、`2050 Firefall — Victoria 3 1.15 Compatibility`、`[1.15] Tech & Res`、`[1.15] Community Mod Framework`（以及可选的 `2050-firefall-core-balance`、`More Unique Companies` 等完整 playset）

---

## 0. 重铸总纲、设计定稿映射与 Victoria 3 `1.15.3` 施工硬红线

### 0.1 差异化核心定位（彻底区别于 BYZ 与 TUR）

本轮重铸严格杜绝“套模板换皮”，与东地中海两大标杆在**玩法结构、节奏曲线与风味气质**上全面分层区隔：

- **BYZ**：帝国法统转译、三轴温和共同体、限时军事分区光复、单向权门压力；
- **TUR**：建国即三选一锁死路线、周边十战区、央地双向均衡账本、首都消耗型粮储；
- **新版 USA（2050 多轴宪政联邦）**：立足 Firefall 2050 北美“70%+ 废土分权部落、15 个异质大陆幸存孤岛、华盛顿特区仅余 5,661 人废墟”的地图现实——
  1. **统一前不与原版统一战争/和平统一撞车**：彻底废除旧版无效宣称轮盘，改为**4 类前身出身原型 + 补齐林矿的原乡建设 + 6 大废土收复限时里程碑 + 《大陆州际协约》（双边互济条约与州际标准预备度，直接折算减免建国初始 debuff）**；
  2. **建国后走“多轴宪政演进 + 三层拆痛成长曲线”**：不设建国一刀切的三选一闭锁路线，而是开局承接**宪政割据 / 断链大陆 / 人才断层**三层沉重制约，通过**四大主线支柱 + 8 项大区永久地方工程 + 3 家 2050 现代美企 + 美式《联邦四年施政周期与宪法修正案》**，从高制约逐步成长为大陆级现代强权；
  3. **利益集团“克制命名 + 初始偏保守 → 事件推进演进”**：彻底清除十九世纪古风、中二命名以及“美国小资拥秘密警察 / 地主拥农奴君主 / 教会拥国教”的全局错配，使前期改革真有阻力、中后期靠玩家抉择切实重塑美国政治光谱。

### 0.2 现状痛点与施工单元映射（U1–U10）

| 玩家痛点与代码库审计根因 | 本轮定稿改造方向 | 归属单元 |
|---|---|---|
| **1. 统一前互动失败、无力且漏林矿**（旧《共同体》硬卡接壤与原版统一战撞车；旧《州界之间》漏掉 7 个林/矿镇的林矿建筑） | 仅聚焦 15 个大陆本土前身（不含 `WHY`/`WAK`）。新建《荒原拓界与原乡奠基》（4 类出身原型+10 年建国母邦遗产、补全林矿的 5 向原乡工程、6 大废土收复完整省份限时里程碑）与《大陆州际协约》（跨州双边互济条约 + 州际标准预备度 `0–100`，提供移民/威望/影响力/整合加速与建国减痛继承，绝不加拓殖速度） | **U5** |
| **2. 成立 USA 缺“制约→成长”弧线，事件单薄且缺科研/外交/地方工程** | 建国挂载三层可拆解结构性 debuff；重做支柱①（建国超事件 #1、唯一特区迁都事件、4 场联邦制度大会、单按钮高门槛《2050 制宪法案》）、支柱②（主动动脉电网 + 去托拉斯化的《现代制造与超级供应链》宽屏 #2）、全新支柱③（《重启科技前沿》3 阶段高教/实验室/算力自动化 + 宽屏 #3）、支柱④（49 州终局超事件 #2 + 轻量美洲外交二选一；**暂不做外围三区 WAK/WHY/波多黎各**）；新增 **8 项美国大区永久地方建设工程**（独立分组 + CMF 逐州清单） | **U3, U6, U7, U8** |
| **3. 常驻治理《联邦的承诺》死钉 100/0、只罚少赏、每月移位 49×36 州变量** | 彻底废除双条与 39 州变量重循环，重构为美式**《联邦四年施政周期与宪法修正案》**：每 48 月 5 选 1 国家法案 + 中段国会/司法/州际/劳工博弈事件 + 3 枚慢节奏按钮 + 履约攒宪政资本批准最多 4 项永久宪法修正案 + 违约停摆重罚 | **U8** |
| **4. 身份、政体、政党、公司与双语文本出戏严重**（3/7 政体是皇帝、缺现代法系、留 1836 辉格/银衫军、全局理念错配、蒸汽起重机/银号/羊皮卷 + 15 次拍桌套话） | 克制平实重铸 8 大利益集团（初始偏保守 + 随事件升级先进理念 + 正负双面特质）、9 类现代政体、13 个共享政党名、克制动态国名/自定义星条变体旗/国家集团名池；新增 **3 家 2050 美企**（含 5 项新槽合法名贵商品：多电站/变电站同产名贵电、名贵运力、工业机器人、AI 系统、精密电子元件，以及安全复用 0 号槽名贵汽车）；全量 2050 现代美式文风清扫与禁词门禁 | **U1, U2, U9** |
| **5. 旧 `_v1` 沉重遗留与永久修正散落 20+ 图标** | 按新局干净重建（同版读档 100% 幂等，不做旧 `v1` 进度折算迁移）；废除 7,241 行省份快照表与 49×36 SoL 循环；新建 `tools/generate_usa_consolidated_modifiers.py` 将国家永久奖励收拢为 **5 大分组槽位**；静默停用旧 `_v1` 日志并保护共享测试脚本接口 | **U2, U4, U10** |

---

### 0.3 弹性边界与 Victoria 3 `1.15.3` 引擎避坑硬红线（全员必读）

> **弹性边界原则**：本文档冻结**玩法机制、数值总账、文件所有权隔离、技术 ID / 事件号段 / 变量 / 导出接口契约、引擎硬红线与验收门禁**；各 Lane 内部局部脚本拆分、事件具体叙事文笔（须严守 2050 克制现代美式语境与 `docs/agent-style-guide.md`）、AI 权重微调由执行器按本机最终数据库自主打磨。

1. **排他身份门控**：所有 USA / 15 前身 country scope 排他身份判断一律使用 `country_definition = cd:USA` 或 `ffpa_na_is_predecessor_v2 = yes`（15 项 strict `country_definition`），严禁裸用 `c:TAG ?= this` 作为排他门控。
2. **已核验 `1.15.3` 触发器语法（防写错！）**：
   - 效忠派/激进派人口占比**必须用块语法**：`loyalist_fraction = { value >= 0.30 }`、`radical_fraction = { value < 0.15 }`（**严禁**写 `loyalist_fraction >= 0.30`）；
   - 完整持有州区域使用 `owns_entire_state_region = STATE_XXX`；
   - 政治法律判断优先使用 `has_law_or_variant = law_type:...`；数据法规组名为 `lawgroup_data_policy`（`law_data_free_harvest` / `law_data_privacy_basic` / `law_data_biometric_ban`）；高等教育组为 `lawgroup_advanced_education`；国家电网组为 `lawgroup_national_electric_system`。
3. **名贵商品 3 槽铁律（已按完整 playset 实证核验）**：
   - Vic3 `1.15.3` `CGoodsPool::SPrestigeEntry::_Amounts[3]` 对每种 `base_good` 最多 3 槽。本机含 MUC 完整 playset 实测：
     - `electricity` 当前 `2/3` → **可安全新增** `prestige_good_ffpa_usa_grid_electricity`（占第 3 槽）；
     - `transportation` 当前 `1/3` → **可安全新增** `prestige_good_ffpa_usa_continental_transit`（占第 2 槽）；
     - `robotics` 当前 `1/3` → **可安全新增** `prestige_good_ffpa_usa_industrial_robotics`（占第 2 槽）；
     - `ai_systems` 当前 `0/3` → **可安全新增** `prestige_good_ffpa_usa_frontier_ai`（占第 1 槽）；
     - `electroniccomponents` 当前 `0/3` → **可安全新增** `prestige_good_ffpa_usa_microchips`（占第 1 槽）；
     - `automobiles` 当前上游已达 **`4/3`** → **严禁新增**！公司②必须安全复用原版 0 号槽 **`prestige_good_ford_automobiles`**。
   - 5 项新增名贵商品均须在 `possible = { has_dlc_feature = mp1_content }` 下定义，暂挂本机已验证存在的必需加载栈 goods 图标（见 §2 U2），后续由美术波次无缝替换。
4. **已核验 `1.15.3` 合法修正词条边界**：
   - **禁止使用未在本地库中存在的词条**：如 `building_group_bg_technology_throughput_add`、`building_group_bg_private_infrastructure_throughput_add`、`building_group_bg_power_construction_efficiency_add`、`building_group_bg_technology_construction_efficiency_add` 均未在本地定义中核出，**一律改用已核验词条**：
     - 科研/创新：`country_weekly_innovation_max_add`、`country_weekly_innovation_add`、`country_tech_research_speed_mult`、`country_production_tech_research_speed_mult`、`country_society_tech_research_speed_mult`、`country_military_tech_research_speed_mult`、`state_pop_qualifications_mult`、`state_education_access_add`；
     - 电力/基建/制造/资源：`building_group_bg_power_throughput_add`、`building_power_plant_throughput_add`、`building_power_grid_station_throughput_add`、`building_group_bg_infrastructure_throughput_add`、`building_group_bg_infrastructure_construction_efficiency_add`、`building_group_bg_heavy_industry_construction_efficiency_add`、`building_group_bg_manufacturing_throughput_add`、`building_group_bg_heavy_industry_throughput_add`、`building_group_bg_agriculture_throughput_add`、`building_group_bg_ranching_throughput_add`、`building_group_bg_mining_throughput_add`、`building_group_bg_logging_throughput_add`、`building_group_bg_oil_extraction_throughput_add`、`building_automotive_industry_throughput_add`、`building_robotics_industry_throughput_add`、`building_computer_assembly_plant_throughput_add`、`building_electronics_industry_throughput_add`、`building_software_industry_throughput_add`、`building_datacenter_industry_throughput_add`、`building_railway_throughput_add`、`building_port_throughput_add`；
     - 财政/治理/公司/人口：`state_construction_mult`、`state_infrastructure_mult`、`state_tax_capacity_mult`、`state_incorporation_speed_mult`、`state_turmoil_effects_mult`、`state_migration_pull_mult`、`country_bureaucracy_mult`、`country_legitimacy_base_add`、`country_law_enactment_speed_mult`、`country_authority_add`、`country_influence_mult`、`country_prestige_mult`、`country_loan_interest_rate_mult`、`country_minting_mult`、`country_government_wages_mult`、`country_military_wages_mult`、`country_military_goods_cost_mult`、`state_capitalists_investment_pool_efficiency_mult`、`country_max_companies_add`、`country_company_throughput_bonus_add`、`country_company_construction_efficiency_bonus_add`。
   - **GDP 乘数隔离铁律**：凡带 `country_expenses_add = 1`（通过 `multiplier` 挂接 `ffpa_fiscal_weekly_*_v1`）的财政支出修正，**绝对禁止与任何固定百分比词条混写在同一个静态修正内**！
5. **外交条约与国家集团硬规则**：
   - 双边条约执行前必检 `can_create_treaty`，且 `trade_privilege`、`foreign_investment_rights`、`transit_rights` 必须双向写明，`defensive_pact` 采用共同条款；
   - `create_power_bloc` 至少配一组匹配身份的 `primary_for_identity`（贸易同盟必用 `internal_trade` 或 `external_trade`，禁用 `market_unification`），创建前处理已有集团与 `has_dlc_feature = power_bloc_features` 检查。
6. **进度条、CMF 表现层与事件窗口硬门禁**：
   - 脚本进度条 ID **严禁含 `_crisis_bar`**（触发 `check_cmf_presentation.py` 失败）；
   - 进度条 `desc` / `second_desc` 展开双语引用后**严禁含 `\n`**；禁用 `#tooltippable` 与条面 `|2]`；大额金钱/GDP 一律用原生 **`@money![...|D]`**；单向正进度条只用 `default_green = yes`，不混 `marker`/`progress_texture`/`background_texture`；
   - 动态顶栏图标复用 `gui/ffpa_journal_layout.gui` 的 `ffpa_journal_modifier_banner` 并设外层复合 `visible` 防空态残框；常驻危机区挂于 `custom_widget_container_4` 且条名内禁用冒号；
   - **玩家可见条件零裸变量**（`tests/check_visible_variable_conditions.py`）：所有 JE `possible`、非隐藏 `outcome.trigger`、按钮 `possible`、决议 `possible` 及嵌套 `scripted_trigger` 中严禁裸露 `has_variable` / `var:` 比较；
   - **事件防重入与防撞键**：`immediate` 若 `remove_variable = *_scheduled*` 必须同块 `set_variable = *_fired*`；`desc`/`flavor` 绝不与 `option.name` 撞键；所有选项奖励直接写在选项内或显式预览；中文正文 ≥ 25 字、英文 ≥ 75 字符；
   - **特殊事件窗配额更新**：本次为 USA 分配 **2 个超事件**（`ffpa_usa_flavor.100`, `.140`）与 **3 个宽屏事件**（`ffpa_usa_flavor.110`, `.125`, `.135`），Sync Gate 2 须同步更新 `tests/check_cmf_presentation.py` 的 `expected` 注册表与 `docs/agent-style-guide.md` §3.4 配额表；**严禁使用已停用的纸面/电报窗及 `#ffpa_ink_*` 标签**；
   - **美术安全占位铁律**：代码波次中**严禁引用尚不存在的 `.dds` 路径**；所有事件与日志图片在美术波次交付前必须指向本机已核验存在的 `.dds`（见 §6 对照表），确保 `tests/check_event_picture_sizes.py` 全程 100% 绿灯。
7. **禁止触碰的外部包与共享接口红线**：
   - 严禁触碰或复制 `2050-firefall-core-balance`、`ffpa-building-pruning*`、`ffpa-techres-auto-pm-adapter`、`ffpa-techres-firefall-setting-adapter`；
   - 严禁直接修改东地中海业务脚本（扩展 `common/scripted_guis/ffpa_byzantium_party_names.txt` 仅允许增加 `else_if = { limit = { country_definition = cd:USA } ... }` 分支，绝不改 BYZ/TUR 分支）；
   - 注意 `tests/check_cmf_project_views.py` 与 `tests/check_fiscal_costs.py` 会直接从 `tests/check_usa_governance.py` 导入 `Script` 类——U10 清理旧测试时必须保留兼容导出或将 `Script` 迁至 `tests/script_support.py` 并同步更新导入方；
   - 施工全程不启动本地 Victoria 3 游戏进程；所有 `.yml` 保持 **UTF-8 BOM**、EN/ZH 100% 键对称、单行 `\n\n`。

---

### 0.4 全局数值总账（开局重制约 → 终局 5 大槽成长天花板）

| 成长阶段 | 活跃制约 / 国家永久大槽 | 核心数值区间与体感定位 |
|---|---|---|
| **统一前（15 本土前身）** | 原型特质（各有长短）+ 5 向原乡永久州专精（1 州）+ 6 大废土收复限时红利（6 年）+ 州际协约预备度 `0–100` | 预备度满档提供移民吸引 `+20%`、威望 `+15%`、外交影响力 `+20%`、整合速度 `+20%`（**不加拓殖速度**），并使建国初始三层 debuff 降档减痛 **35%–40%** |
| **建国初期（拼凑联邦满额开局压制）** | 三层可拆解 `modifiers_while_active`（若统一前高预备度则启用轻载减痛档）：①宪政割据 ②断链大陆 ③人才断层 | **满额档**：官僚 `-15%`、合法性 `-10`、立法 `-20%`、动乱 `+15%`；基建 `-15%`、建造 `-10%`、税能 `-10%`；创新上限 `-15`、科研 `-15%`、资格 `-15%`。<br>**高预备度减痛档（预备度 ≥ 70）**：分别降至 `-9% / -6 / -12% / +9%`、`-9% / -6% / -6%`、`-10 / -10% / -10%` |
| **中后期稳态（5 个分组永久国家大槽）** | 由 `tools/generate_usa_consolidated_modifiers.py` 维护的 5 个分组大槽：①《联邦宪政体制》②《大陆产业与公司国策》③《科学前沿与人才体系》④《联邦宪法修正案汇编》⑤《大陆合众国与美洲格局》 | 满配永久总天花板（按所选路线浮动，不打破 Tech & Res 大后期平衡）：<br>• **公司上限**：总计 **`+1`～`+2`**（2A 动脉 `+1` 或 2B 开放生态 `+1`；骨干路线改给公司吞吐 `+10%`）<br>• **行政与宪政**：合法性 `+8～+12`、官僚 `+10%～+14%`、立法速度 `+8%～+12%`、威望 `+18%～+22%`、权威 `+120～+200`<br>• **基建与制造**：全国建造 `+12%～+18%`、基建吞吐 `+10%～+15%`、税收能力 `+10%～+12%`（另加施工州独立永久专精）<br>• **科研与高科**：创新上限 `+20～+25`、科研速度 `+15%～+20%`、人口资格 `+10%～+15%`、教育可及 `+5%～+8%` |
| **8 项大区永久地方工程** | 独立州级永久修正（仅挂实际施工州，不占国家修正栏） | 每区 2–3 条贴合经济地理的州级永久专精（吞吐 `+8%～+15%`、建造/基建/税能/资格 `+8%～+12%`），覆盖 48 州自然带 |
| **常驻治理《联邦四年施政周期》** | 每 48 月当期法案增益 + 违约停摆重罚（4–5 年） | 当期主攻法案提供针对性 `+8%～+15%` 战略倾斜；违约/破产/大动乱触发 4–5 年国会停摆/信心震荡重罚（立法 `-20%`、官僚 `-12%`、建造/制造 `-12%`）；慢节奏按钮冷却 **24–36 月**，严格满足 `cooldown > duration` |

---

## 1. GPT 单模型多路并行施工拓扑与文件隔离架构

本次施工拆分为 **10 个高内聚单元（U1–U10）**，按 **Phase 0 → Wave 1（4 路并行）→ Sync Gate 1 → Wave 2（4 路并行）→ Sync Gate 2 → Wave 3（2 阶段串行收口）** 推进。

**关键并发保证**：同一波次内的所有并行 GPT Codex worker **100% 写入互不重叠的独立文件**（杜绝同文件行切片合并冲突）；全部跨模块共享注册表（`on_actions`、共享政党 SGUI、`generate_global_ig_compat.py`、`generate_cmf_project_widgets.py`、`gui/`、`check_cmf_presentation.py`）仅在 **Sync Gate** 由单一整合卡统一合流并打 Git 里程碑提交。

```mermaid
flowchart TD
    P0["Phase 0: 基线检查、环境路径确认与契约冻结"]

    subgraph W1["Wave 1: 地基、身份、公司/生成器与大区工程 (4 路 100% 独立文件并行)"]
        U1["Lane 1A · U1<br/>8 大利益集团/保守→演进理念/特质<br/>9 现代政体/动态国名/旗帜/集团名"]
        U2["Lane 1B · U2<br/>5 新名贵商品 + 3 家 2050 美企<br/>USA 5大槽永久修正生成器 tools/"]
        U3["Lane 1C · U3<br/>8 项美国大区永久地方建设工程<br/>独立分组 + 永久州修正 + 双语"]
        U4["Lane 1D · U4<br/>v2 公共触发器/49州与6大区表<br/>旧 v1 退役隔离设计 + 契约校验"]
    end

    G1["Sync Gate 1: 共享接缝合流 (global_ig_compat / party_sgui / cmf_projects / v1 静默) + Checkpoint Commit #1"]

    subgraph W2["Wave 2: 四大核心玩法系统 (4 路 100% 独立文件并行)"]
        U5["Lane 2A · U5<br/>统一前 15 前身双轨重构<br/>4原型+5向原乡+6废土区+州际协约"]
        U6["Lane 2B · U6<br/>USA 支柱①: 建国超事件#1 + 特区迁都<br/>重立联邦4大会 + 单按钮2050制宪法案"]
        U7["Lane 2C · U7<br/>USA 支柱②(动脉电网/现代制造宽屏#2)<br/>USA 支柱③(高教/实验室/算力宽屏#3)"]
        U8["Lane 2D · U8<br/>USA 支柱④(49州超事件#2+美洲外交)<br/>常驻《联邦四年施政周期与宪法修正案》"]
    end

    G2["Sync Gate 2: on_actions / 进度条 / CMF GUI与预测 / charter_rules / 窗口注册表合流 + Checkpoint Commit #2"]

    subgraph W3["Wave 3: 全局 2050 文风质检与全量门禁收口 (串行)"]
        U9["Stage 3A · U9<br/>全北美/USA 2050 克制现代美式文风连读清扫<br/>禁词清零 + 拍桌套话去重 + 双语对称校验"]
        U10["Stage 3B · U10<br/>新增 check_usa_overhaul_v2.py + 既有测试适配<br/>5 组完整门禁验收 + 6 份文档更新 + Final Commit"]
    end

    P0 --> U1 & U2 & U3 & U4
    U1 & U2 & U3 & U4 --> G1
    G1 --> U5 & U6 & U7 & U8
    U5 & U6 & U7 & U8 --> G2
    G2 --> U9 --> U10
```

### 1.1 并行波次文件所有权隔离矩阵（零重叠写入）

| 波次 / Lane | 独占创建或写入文件（Allowlist） | 禁止触碰的共享接缝（留待 Sync Gate） |
|---|---|---|
| **Wave 1 · Lane 1A (U1)** | `common/government_types/00_ffpa_american_governments.txt`、`common/ideologies/ffpa_north_american_ideologies.txt`、`common/interest_group_traits/ffpa_usa_interest_group_traits.txt`、`common/scripted_effects/ffpa_north_american_identity.txt`、`common/dynamic_country_names/ffpa_usa_dynamic_names.txt`、`common/flag_definitions/ffpa_usa_flag_definitions.txt`、`common/coat_of_arms/coat_of_arms/ffpa_usa_flags.txt`、`common/power_bloc_names/ffpa_usa_power_bloc_names.txt`、`localization/{english,simp_chinese}/ffpa_north_american_identity_l_*.yml` | `tools/generate_global_ig_compat.py`、`common/scripted_guis/ffpa_byzantium_party_names.txt`、`localization/*/ffpa_l_*.yml` |
| **Wave 1 · Lane 1B (U2)** | `common/prestige_goods/ffpa_usa_prestige_goods.txt`、`common/company_types/ffpa_usa_companies.txt`、`tools/generate_usa_consolidated_modifiers.py`、`common/static_modifiers/ffpa_usa_consolidated_gen.txt`、`common/scripted_effects/ffpa_usa_consolidated_gen.txt`、`localization/{english,simp_chinese}/ffpa_usa_companies_l_*.yml`、`localization/{english,simp_chinese}/ffpa_usa_consolidated_gen_l_*.yml` | 任何 JE、事件、on_actions |
| **Wave 1 · Lane 1C (U3)** | `common/journal_entry_groups/ffpa_usa_regional_works_group.txt`、`common/journal_entries/ffpa_usa_regional_works.txt`、`common/static_modifiers/ffpa_usa_regional_works_modifiers.txt`、`localization/{english,simp_chinese}/ffpa_usa_regional_works_l_*.yml` | `tools/generate_cmf_project_widgets.py`、`gui/`、`on_actions/` |
| **Wave 1 · Lane 1D (U4)** | `common/scripted_triggers/ffpa_usa_v2_common_triggers.txt`、`common/scripted_effects/ffpa_usa_v2_common_effects.txt`、`common/script_values/ffpa_usa_v2_common_values.txt`、`common/static_modifiers/ffpa_usa_v2_opening_modifiers.txt`、`localization/{english,simp_chinese}/ffpa_usa_v2_common_l_*.yml` | 旧 `_v1` JE 文件（留待 Sync Gate 1 统一切换静默）、`on_actions/` |
| **Sync Gate 1** | 合流 `tools/generate_global_ig_compat.py`（+ 重生成兼容副本）、`common/scripted_guis/ffpa_byzantium_party_names.txt`（追加 USA 13 党分支）+ `localization/*/ffpa_usa_parties_l_*.yml`、`tools/generate_cmf_project_widgets.py`（注册 U3 8 项大区工程 + 重生成）、将旧 6 项 `_v1` JE 统一置为 `is_shown_when_inactive = { always = no }` / `possible = { always = no }` 静默停用并停用旧 `on_actions` 中的 49×36 SoL 循环与旧补挂 | — |
| **Wave 2 · Lane 2A (U5)** | `common/journal_entries/ffpa_na_predecessor_v2.txt`、`common/scripted_buttons/ffpa_na_predecessor_v2.txt`、`common/scripted_triggers/ffpa_na_predecessor_v2.txt`、`common/scripted_effects/ffpa_na_predecessor_v2.txt`、`common/script_values/ffpa_na_predecessor_v2.txt`、`common/static_modifiers/ffpa_na_predecessor_v2.txt`、`common/customizable_localization/ffpa_na_predecessor_v2.txt`、`events/ffpa_na_predecessor_v2_events.txt`、`localization/{english,simp_chinese}/ffpa_na_predecessor_v2_l_*.yml` | `common/on_actions/`、`common/scripted_progress_bars/`、`gui/`、`ffpa_journal_ui_l_*.yml` |
| **Wave 2 · Lane 2B (U6)** | `common/journal_entries/ffpa_usa_politics_v2.txt`、`common/scripted_buttons/ffpa_usa_politics_v2.txt`、`common/scripted_triggers/ffpa_usa_politics_v2.txt`、`common/scripted_effects/ffpa_usa_politics_v2.txt`、`common/script_values/ffpa_usa_politics_v2.txt`、`common/static_modifiers/ffpa_usa_politics_v2.txt`、`common/customizable_localization/ffpa_usa_politics_v2.txt`、`events/ffpa_usa_politics_v2_events.txt`、`localization/{english,simp_chinese}/ffpa_usa_politics_v2_l_*.yml` | `common/on_actions/`、`tools/generate_usa_charter_rules.py`、`common/scripted_progress_bars/`、`gui/` |
| **Wave 2 · Lane 2C (U7)** | `common/journal_entries/ffpa_usa_economy_tech_v2.txt`、`common/scripted_buttons/ffpa_usa_economy_tech_v2.txt`、`common/scripted_triggers/ffpa_usa_economy_tech_v2.txt`、`common/scripted_effects/ffpa_usa_economy_tech_v2.txt`、`common/script_values/ffpa_usa_economy_tech_v2.txt`、`common/static_modifiers/ffpa_usa_economy_tech_v2.txt`、`common/customizable_localization/ffpa_usa_economy_tech_v2.txt`、`events/ffpa_usa_economy_tech_v2_events.txt`、`localization/{english,simp_chinese}/ffpa_usa_economy_tech_v2_l_*.yml` | `common/on_actions/`、`common/scripted_progress_bars/`、`gui/` |
| **Wave 2 · Lane 2D (U8)** | `common/journal_entries/ffpa_usa_union_mandate_v2.txt`、`common/scripted_buttons/ffpa_usa_union_mandate_v2.txt`、`common/scripted_triggers/ffpa_usa_union_mandate_v2.txt`、`common/scripted_effects/ffpa_usa_union_mandate_v2.txt`、`common/script_values/ffpa_usa_union_mandate_v2.txt`、`common/static_modifiers/ffpa_usa_union_mandate_v2.txt`、`common/customizable_localization/ffpa_usa_union_mandate_v2.txt`、`events/ffpa_usa_union_mandate_v2_events.txt`、`localization/{english,simp_chinese}/ffpa_usa_union_mandate_v2_l_*.yml` | `common/on_actions/`、`common/scripted_progress_bars/`、`gui/` |
| **Sync Gate 2** | 合流 `common/on_actions/ffpa_north_american_on_actions.txt`、`common/scripted_progress_bars/ffpa_usa_v2_progress_bars.txt`、`common/scripted_guis/ffpa_usa_v2_presentation.txt`、`gui/ffpa_usa_journal_presentation.gui`、`localization/{english,simp_chinese}/ffpa_journal_ui_l_*.yml`（新北美 UI 键）、升级并运行 `tools/generate_usa_charter_rules.py`（2050 现代法系冲突规则）、运行 `tools/generate_cmf_project_widgets.py`（补齐所有 v2 进度条月度预测）、更新 `tests/check_cmf_presentation.py` 注册表 | — |
| **Wave 3 · Stage 3A (U9)** | 全量 `localization/{english,simp_chinese}/ffpa_{na,usa}*_l_*.yml` 与新增的 `ffpa_journal_ui_l_*.yml` 北美段（只改文案，不改逻辑键名） | 逻辑脚本 |
| **Wave 3 · Stage 3B (U10)** | 新增 `tests/check_usa_overhaul_v2.py`；适配 `tests/check_global_ig_positions.py`、`tests/check_usa_*.py`、`tests/check_north_america_*.py`、`tests/check_cmf_*.py`、`tests/check_fiscal_costs.py`；同步更新 6 份 `docs/` 文档 | — |

---

## 2. 分单元详细施工规格（GPT Codex Worker 标准化任务卡 U1–U10）

### Phase 0：基线检查与契约冻结（Orchestrator 开工前必做）

1. 执行 `git status --short --branch`，记录用户工作区现状（严禁覆盖或暂存任何无关改动）。
2. 核实本机路径变量（仅作运行参数，严禁硬编码入仓）：
   - `GAME="$HOME/Library/Application Support/Steam/steamapps/common/Victoria 3/game"`
   - `CONTENT_LOAD="$HOME/Documents/Paradox Interactive/Victoria 3/content_load.json"`
   - 按 `README.md` 与 `content_load.json` 组装真实 `UPSTREAM_ARGS`（CMF、Kuromi AI、Tech & Res、Firefall、Firefall 1.15 Compat 等）。
3. 跑一次基线 `python3 tests/check_playset_guardrails.py --game-root "$GAME" --content-load "$CONTENT_LOAD"` 确认开工前环境全绿，核对 §3 全部 ID 在仓库零冲突后下发 Wave 1。

---

### U1（Wave 1 · Lane 1A）：USA 全维度克制身份体系、保守→演进理念、双面特质、政体、动态国名与旗帜

**职责与导出契约**：
- 导出一次性初始化入口 `ffpa_usa_ensure_identity_v2`（严格 `country_definition = cd:USA`，双独立门控变量 `ffpa_usa_identity_names_v2`、`ffpa_usa_identity_ideologies_v2`、`ffpa_usa_identity_traits_v2`，幂等不覆盖未知他国变体）；
- 导出 **6 个利益集团理念演进升级入口**（供 Wave 2 的 U6/U7/U8 事件调用）：
  - `ffpa_usa_evolve_ig_intelligentsia_civic_v2`（学界与法律界 → 现代公民自由主义）
  - `ffpa_usa_evolve_ig_industrialists_modern_v2`（美国商会 → 现代大陆产业主义）
  - `ffpa_usa_evolve_ig_trade_unions_modern_v2`（美国劳工联合会 → 现代产业工会主义）
  - `ffpa_usa_evolve_ig_petty_bourgeoisie_open_v2`（地方市民协会 → 现代宪政市民主义）
  - `ffpa_usa_evolve_ig_rural_modern_v2`（美国农会 → 现代合作农业主义）
  - `ffpa_usa_evolve_ig_devout_civic_v2`（美国各教派教会 → 现代社区公益立场）
  - （另可选 `ffpa_usa_evolve_ig_armed_forces_joint_v2`：联邦武装部队 → 现代联合技术防务）

**1. 8 大利益集团名称（克制平实）、初始偏保守理念与双面特质**：

| 原版 IG | 简中 / 英文名 | 初始替换来源（全量清除全局错配） | 初始偏保守立场核心 | 演进升级后立场（由支柱/修正案事件触发） | 正负双面特质（`ffpa_usa_interest_group_traits.txt`） |
|---|---|---|---|---|---|
| `ig_armed_forces` | **联邦武装部队** / Federal Armed Forces | 替换 `jingoist` + `patriotic` → `ideology_ffpa_usa_defense_baseline_v2` | 职业军、本土防卫、不拥秘密警察；暂保守对待裁军与数据开放 | `ideology_ffpa_usa_defense_joint_v2`：支持现代电网、军工科研与先进教育 | Happy `ig_trait_ffpa_usa_joint_logistics`（训练 `+10%`, 防御 `+5%`）<br>Unhappy `ig_trait_ffpa_usa_procurement_drag`（军饷 `+8%`, 官僚 `-5%`） |
| `ig_industrialists` | **美国商会** / American Chambers of Commerce | 替换 `laissez_faire`/`developmentalism`/`neoliberism` → `ideology_ffpa_usa_commerce_recovery_v2` | 偏重干预/保护复苏、商业化农业；初期对完全自由放任与高劳保保守 | `ideology_ffpa_usa_commerce_modern_v2`：强拥自由市场/自由贸易、现代电网、高等教育、轻数据监管 | Happy `ig_trait_ffpa_usa_supply_networks`（公司建造效率 `+8%`, 资本家投资池 `+5%`）<br>Unhappy `ig_trait_ffpa_usa_capital_retreat`（投资池 `-8%`, 税能 `-5%`） |
| `ig_intelligentsia` | **学界与法律界** / Universities & Bar | 替换 `republican` → `ideology_ffpa_usa_constitutional_republic_v2`；替换 `liberal`/`liberal_modern` → `ideology_ffpa_usa_cautious_liberal_v2`（`priority = 100`） | 坚持总统/议会共和与基础言论自由，但初期仅支持资格选举与有限公民权（尚不强推多元文化） | `ideology_ffpa_usa_modern_civic_liberal_v2`：强拥普选、多元文化、言论保障、公立大学与数据隐私 | Loyal `ig_trait_ffpa_usa_legal_research_hub`（科研速度 `+8%`, 人口资格 `+5%`）<br>Unhappy `ig_trait_ffpa_usa_judicial_gridlock`（立法速度 `-10%`） |
| `ig_petty_bourgeoisie` | **地方市民协会** / Local Civic Associations | **双替换** `reactionary`/`republican_conservatism` + `civil_patriotism` → `ideology_ffpa_usa_local_autonomy_v2` + `ideology_ffpa_usa_civic_order_v2` | 拥护共和、民选基层官僚、本土保护、限移与地方警政；**严禁支持秘密警察与取缔异见** | `ideology_ffpa_usa_open_civic_v2`：缓和排外与高关税，接纳跨州统一市场与公民保障 | Happy `ig_trait_ffpa_usa_municipal_tax_base`（税能 `+8%`, 官僚 `+5%`）<br>Unhappy `ig_trait_ffpa_usa_local_tax_resistance`（税能 `-8%`, 运动激进 `+5%`） |
| `ig_landowners` | **州际地产与能源主** / Regional Land & Energy Holders | **双替换** `paternalistic`/`property_conservatism` + `hierarchic` → `ideology_ffpa_usa_states_rights_v2` | **彻底清除君主制/农奴兵/种姓偏好**；改为州权保守、寡头/财产参政、抵制高累进税与联邦集权 | （保留为天然保守派基本盘；保留现实政治张力，不在主线轻易洗白为进步派） | Happy `ig_trait_ffpa_usa_resource_estates`（农业/矿业吞吐 `+6%`）<br>Unhappy `ig_trait_ffpa_usa_statehouse_obstruction`（官僚 `-5%`, 立法速度 `-8%`） |
| `ig_rural_folk` | **美国农会** / American Farm Bureau | 替换 `rural_autonomy` → `ideology_ffpa_usa_agrarian_protection_v2` | **彻底清除种族隔离/臣民制**；初期偏小农自耕/贸易保护/限移，警惕大城市补贴 | `ideology_ffpa_usa_modern_farm_coop_v2`：接纳现代商业农业、国家电网与跨州基建 | Happy `ig_trait_ffpa_usa_heartland_harvest`（农业吞吐 `+8%`, 牧业吞吐 `+6%`）<br>Unhappy `ig_trait_ffpa_usa_rural_protest`（农业吞吐 `-8%`, 动乱影响 `+8%`） |
| `ig_devout` | **美国各教派教会** / American Churches | 替换 `moralist` → `ideology_ffpa_usa_denominational_tradition_v2` | **彻底清除国教与神权硬偏好**；拥护信仰自由、宗教公益学校与慈善医疗、抵制彻底政教分离 | `ideology_ffpa_usa_civic_charity_v2`：接受政教分离与公立医疗教育，聚焦社区互助 | Happy `ig_trait_ffpa_usa_community_relief`（动乱影响 `-8%`, 教育可及 `+5%`）<br>Unhappy `ig_trait_ffpa_usa_moral_boycott`（权威 `-50`, 运动激进 `+5%`） |
| `ig_trade_unions` | **美国劳工联合会** / American Federation of Labor | 替换 `proletarian` → `ideology_ffpa_usa_labor_defensive_v2` | 聚焦工时保护、工会结社、本地就业保护，初期对移民开放与自动化偏保守 | `ideology_ffpa_usa_labor_modern_v2`：拥护职业再培训、社会保障、数据隐私与现代工业转型 | Happy `ig_trait_ffpa_usa_skilled_bargaining`（制造业吞吐 `+6%`, 人口资格 `+5%`）<br>Unhappy `ig_trait_ffpa_usa_interstate_strikes`（制造业吞吐 `-8%`, 建造 `-8%`） |

*(注：旧 `ideology_ffpa_usa_*` 5 个 ID 保留定义不删除以保结构兼容，但不再由 `ffpa_usa_ensure_identity_v2` 分配；Sync Gate 1 将上述全部新替换理念登记进 `tools/generate_global_ig_compat.py` 的 `special` 优先表并重生成！)*

**2. 9 类 2050 现代政府类型（`00_ffpa_american_governments.txt`，严格 `country_definition = cd:USA`，排除 `has_gov_regency` 与 `is_domain_alliance_gov`）**：
1. `gov_ffpa_usa_federal_government`（**联邦政府** / Federal Government，总统+有选举权，排除技官/一党）
2. `gov_ffpa_usa_federal_cabinet`（**联邦内阁政府** / Federal Parliamentary Government，议会+有选举权，排除技官/一党）
3. `gov_ffpa_usa_presidential_directorate`（**总统执政府** / Presidential Administration，总统+无选举权，排除技官/一党）
4. `gov_ffpa_usa_technical_commission`（**联邦技术委员会** / Federal Technical Commission，`law_technocracy`，头衔 `RULER_TITLE_FFPA_USA_DIRECTOR` 主任/Director）
5. `gov_ffpa_usa_corporate_directorate`（**工商理事政府** / Corporate Directorate，`law_corporate_state`，头衔 `RULER_TITLE_FFPA_USA_CHAIR` 主席/Chairman）
6. `gov_ffpa_usa_council_government`（**劳工委员会政府** / Council Government，`law_council_republic`，头衔主席）
7. `gov_ffpa_usa_single_party_federal`（**一党联邦政府** / Single-Party Federal Government，`law_single_party_state` + 总统/议会，头衔总统）
8. `gov_ffpa_usa_ecclesiastical_council`（**教会理事政府** / Ecclesiastical Council，`law_theocracy`，头衔 `RULER_TITLE_FFPA_USA_ELDER` 首席长老/Presiding Elder）
9. 君主制精简为 2 类克制称谓：`gov_ffpa_usa_constitutional_cabinet`（**合众国立宪王政** / Constitutional Monarchy，君主/社会君主+有选举权）与 `gov_ffpa_usa_imperial_government`（**合众国摄政政府** / Regency Government，君主+无选举权）——沿用既有技术 ID 保持向后兼容，重写为平实克制双语文本。

**3. 动态国名、自定义旗帜与国家集团名池（均保持克制平实）**：
- `common/dynamic_country_names/ffpa_usa_dynamic_names.txt`：使用 `REPLACE_OR_CREATE:USA`，低优先级（`0–1`）保留原版默认 `United States of America`，高优先级（`20–40`）按实际现代政体切换克制国名（`美利坚技术联邦` / `美利坚企业共同体` / `美利坚劳工联邦` / `美利坚教会共同体` / `美利坚联省王国`）；
- `common/flag_definitions/ffpa_usa_flag_definitions.txt` + `common/coat_of_arms/coat_of_arms/ffpa_usa_flags.txt`：仅使用已核验原版 `1.15` COA 图元与命名色，为常规联邦、技术联邦、企业共同体、劳工联邦配置 3–4 套简洁克制的星条变体旗帜；
- `common/power_bloc_names/ffpa_usa_power_bloc_names.txt`：纯增量随机名池（8 条平实名称，如“泛美贸易协定”“美洲共同市场”“西半球防务组织”“大西洋—太平洋合作同盟”等）。

**本卡局部自检**：`python3 tests/validate_localization.py`；检查所有新建 `ideology`/`trait`/`government_type` 引用的 `law_type` 与 `modifier_type` 均存在于本地最终库。

---

### U2（Wave 1 · Lane 1B）：5 项新槽名贵商品 + 3 家 2050 美企 + 5 大槽永久修正生成器

**1. 新增 5 项合法名贵商品（`common/prestige_goods/ffpa_usa_prestige_goods.txt`）**：

| 名贵商品 ID | `base_good` | 完整 playset 槽位（含 MUC） | 简中 / 英文名 | 暂用安全占位图标（已核验存在于必需栈） |
|---|---|---|---|---|
| `prestige_good_ffpa_usa_grid_electricity` | `electricity` | **3/3**（原 2/3） | **州际高稳电网电力** / Continental Grid Power | `gfx/interface/icons/goods_icons/electricity.dds` |
| `prestige_good_ffpa_usa_continental_transit` | `transportation` | **2/3**（原 1/3） | **大陆干线快运运力** / Continental Express Transit | `gfx/interface/icons/goods_icons/transportation.dds` |
| `prestige_good_ffpa_usa_industrial_robotics` | `robotics` | **2/3**（原 1/3） | **精密工业机器人** / Precision Industrial Robotics | `gfx/interface/icons/goods_icons/robotics.dds` |
| `prestige_good_ffpa_usa_frontier_ai` | `ai_systems` | **1/3**（原 0/3） | **联邦前沿计算系统** / Frontier AI Systems | `gfx/interface/icons/goods_icons/ai_systems.dds` |
| `prestige_good_ffpa_usa_microchips` | `electroniccomponents` | **1/3**（原 0/3） | **大陆精密微电子元件** / Continental Microelectronics | `gfx/interface/icons/goods_icons/electroniccomponents.dds` |

*(每项均配置 `possible = { has_dlc_feature = mp1_content }`、`prestige_bonus = 0.1`。)*

**2. 新增 3 家 2050 专属美企（`common/company_types/ffpa_usa_companies.txt`，全部透明 `attainable`，绝不用 `hidden_trigger`）**：

| 公司 ID | 简中 / 英文名 | `building_types` + `extension_building_types` | `possible_prestige_goods` | 透明解锁条件（`attainable`）与开办门槛（`possible`） | 繁荣奖励（`prosperity_modifier`） |
|---|---|---|---|---|---|
| `company_ffpa_usa_continental_grid` | **北美州际电网与联运局** / Continental Grid & Transit Authority | 主体：`building_power_plant`、`building_power_grid_station`（变电站）、`building_hydroelectric_power_plant`、`building_geothermal_power_plant`、`building_railway`<br>扩展：`building_renewable_energy_power_plant`、`building_fusion_power_plant` | `prestige_good_ffpa_usa_grid_electricity`（上述 4 类电站+变电站**全部产出**！）<br>`prestige_good_ffpa_usa_continental_transit`（铁路产出） | `attainable`：完成支柱 2A《大陆动脉与国家电网》（`ffpa_usa_grid_charter_v2 = yes`）<br>`possible`：任一本土已整合州有 ≥5 级发电/电网建筑或 ≥5 级铁路 | `building_group_bg_power_throughput_add = 0.10`<br>`state_infrastructure_mult = 0.10`<br>`building_group_bg_infrastructure_construction_efficiency_add = 0.15` |
| `company_ffpa_usa_advanced_mobility` | **大陆先进载具与智造联合体** / Continental Mobility & Robotics | 主体：`building_automotive_industry`、`building_robotics_industry`、`building_motor_industry`、`building_alloys_plant`<br>扩展：`building_steel_mill`、`building_electronics_industry` | `prestige_good_ford_automobiles`（**安全复用原版 0 号槽**，规避 `automobiles` 4/3 溢出！）<br>`prestige_good_ffpa_usa_industrial_robotics`（新增 2/3 槽） | `attainable`：完成支柱 2B《大陆先进制造与超级供应链》（`ffpa_usa_mobility_charter_v2 = yes`）<br>`possible`：任一本土已整合州有 ≥5 级汽车厂或机器人厂 | `building_group_bg_manufacturing_throughput_add = 0.08`<br>`state_construction_mult = 0.08`<br>`country_company_throughput_bonus_add = 0.05` |
| `company_ffpa_usa_frontier_computing` | **北美前沿算力与微电子公司** / Frontier Computing & Microsystems | 主体：`building_computer_assembly_plant`、`building_datacenter_industry`、`building_software_industry`、`building_electronics_industry`<br>扩展：`building_telecommunications_industry` | `prestige_good_ffpa_usa_frontier_ai`（新增 1/3 槽）<br>`prestige_good_ffpa_usa_microchips`（新增 1/3 槽） | `attainable`：完成支柱③阶段 2 国家实验室与半导体重建（`ffpa_usa_computing_charter_v2 = yes`）<br>`possible`：任一本土已整合州有 ≥5 级电子/计算机/数据中心建筑 | `country_production_tech_research_speed_mult = 0.10`<br>`state_pop_qualifications_mult = 0.08`<br>`country_company_construction_efficiency_bonus_add = 0.08` |

*(注：公司徽章 `icon` 在美术波次交付前复用已验证存在的原版/FFPA 公司图标如 `gfx/interface/icons/company_icons/historical_company_icons/...` 或 `ffpa_company_eurasian_corridor.dds` 占位并标 `# TODO(art)`，严禁写不存在路径！)*

**3. USA 分组永久修正确定性生成器（`tools/generate_usa_consolidated_modifiers.py`）**：
- 导入 `tools/ffpa_script.py`（禁止从 `tests/` 导入），支持 `--check`，生成 4 个纳入版本管理的产物：
  - `common/static_modifiers/ffpa_usa_consolidated_gen.txt`
  - `common/scripted_effects/ffpa_usa_consolidated_gen.txt`
  - `localization/{english,simp_chinese}/ffpa_usa_consolidated_gen_l_*.yml`（UTF-8 BOM）
- **5 大国家永久分组大槽与导出幂等刷新 API**（单组位掩码 ≤ 3 项防组合爆炸，词条同键合并求和、4 位小数取整、零值省略）：
  1. `ffpa_sync_usa_constitution_v2` → **《联邦宪政体制》**（合并支柱① 4 场制度大会永久条款 + 特区迁都/定都永久国策；拆分子槽保证总组合数 ≤ 24 个）；
  2. `ffpa_sync_usa_economy_policy_v2` → **《大陆产业与公司国策》**（合并 2A 动脉完工全国奖励 + 2B 开放生态/骨干协同二选一；**总永久公司上限严格控制为 `+1` 或 `+2`**）；
  3. `ffpa_sync_usa_science_frontier_v2` → **《科学前沿与人才体系》**（合并支柱③ 3 阶段高教/实验室/算力前沿永久突破，最多 12 种组合）；
  4. `ffpa_sync_usa_amendments_v2` → **《联邦宪法修正案汇编》**（4 项可累积永久宪法修正案的 4-bit 子集 `1..15` 合为单格，共 15 个组合！）；
  5. `ffpa_sync_usa_continental_union_v2` → **《大陆合众国与美洲格局》**（合并 49 州终局超事件里程碑 + 轻量美洲外交二选一，共 3 个组合）。
- 稳态验证：完整通关后 USA 永久国家修正严格收敛在 **≤ 6 格**（5 大槽 + 极少量独立特化修正如母邦过渡遗产到期后归零）。

**本卡局部自检**：`python3 tools/generate_usa_consolidated_modifiers.py --check`、`python3 tests/validate_localization.py`、`python3 tests/check_playset_guardrails.py --game-root "$GAME" --content-load "$CONTENT_LOAD"`（立即验证 5 项新名贵商品 100% PASS 1 零溢出！）。

---

### U3（Wave 1 · Lane 1C）：8 项《美国大区地方建设工程》（永久州专精 + 独立分组）

**职责**：效仿 BYZ/TUR `ffpa_imperial_regional_development.txt` 成熟的“锚点州 + 伴随州”范式，新增独立日志分组 `je_group_ffpa_usa_regional_works`（「北美区域建设」/ North American Regional Works），严格限定 `country_definition = cd:USA` 解锁（完成支柱①《重立联邦》或支柱② 2A 后自动可见，全部 8 项不设默认钉选 `should_be_pinned_by_default_uninvolved_or_context = no` 防刷屏）。

| # | 日志 ID / 显示名 | 完整持有前提州群 | 锚点州硬条件（`access ≥ 0.90`, `turmoil < 0.15`） | 伴随州条件（`access ≥ 0.85`, `turmoil < 0.20`） | 永久州修正（仅授参与州） |
|---|---|---|---|---|---|
| 1 | `je_ffpa_usa_region_northeast_corridor`《东北走廊与大西洋港群》 | `STATE_NEW_YORK`, `STATE_PENNSYLVANIA`, `STATE_MASSACHUSETTS`, `STATE_NEW_JERSEY`, `STATE_CONNECTICUT` | **纽约**：铁路 ≥5、港口 ≥5、政府行政 ≥5 | 其余 4 州各铁路 ≥2 或港口 ≥2 | `ffpa_usa_reg_northeast_corridor`：港口/基建吞吐 `+12%`、税能 `+10%`、人口资格 `+8%` |
| 2 | `je_ffpa_usa_region_great_lakes`《五大湖重工与航运带》 | `STATE_MICHIGAN`, `STATE_OHIO`, `STATE_ILLINOIS`, `STATE_WISCONSIN`, `STATE_INDIANA` | **密歇根**（汽车/机器人工厂 ≥5 + 铁路 ≥4）+ **俄亥俄**（钢厂/合金厂 ≥5 + 铁路 ≥4） | 其余 3 州各铁路 ≥2 且有制造/电力建筑 ≥2 | `ffpa_usa_reg_great_lakes`：重工/制造业吞吐 `+10%`、州建造效率 `+10%` |
| 3 | `je_ffpa_usa_region_tva_grid`《田纳西河谷与阿巴拉契亚电网》 | `STATE_TENNESSEE`, `STATE_KENTUCKY`, `STATE_WEST_VIRGINIA`, `STATE_NORTH_CAROLINA`, `STATE_ALABAMA` | **田纳西**：水电/电厂/变电站合计 ≥6 + 铁路 ≥3 | 其余 4 州各发电/电网或煤矿 ≥2 + 铁路 ≥2 | `ffpa_usa_reg_tva_grid`：电力设施吞吐 `+15%`、基础设施 `+12%`、州建造效率 `+8%` |
| 4 | `je_ffpa_usa_region_gulf_energy`《密西西比河运与墨西哥湾能源带》 | `STATE_TEXAS`, `STATE_LOUISIANA`, `STATE_MISSISSIPPI`, `STATE_ARKANSAS` | **得克萨斯**（油井/化工 ≥5 + 铁路 ≥4）+ **路易斯安那**（港口 ≥4 + 铁路 ≥3） | 其余 2 州各铁路 ≥2 或港口 ≥2 | `ffpa_usa_reg_gulf_energy`：石油采掘/化工吞吐 `+12%`、基建吞吐 `+10%` |
| 5 | `je_ffpa_usa_region_heartland_grain`《中西部平原粮仓与农机枢纽》 | `STATE_IOWA`, `STATE_KANSAS`, `STATE_NEBRASKA`, `STATE_MINNESOTA`, `STATE_MISSOURI` | **艾奥瓦**（粮牧/食品厂 ≥5 + 铁路 ≥3）+ **堪萨斯**（粮牧/食品厂 ≥4 + 铁路 ≥3） | 其余 3 州各农牧/食品 ≥2 + 铁路 ≥2 | `ffpa_usa_reg_heartland_grain`：农业/牧业与食品厂吞吐 `+12%`、州生活水平 `+0.5` |
| 6 | `je_ffpa_usa_region_pacific_silicon`《太平洋硅谷与西岸高科走廊》 | `STATE_CALIFORNIA`, `STATE_WASHINGTON`, `STATE_OREGON` | **加利福尼亚**：大学 ≥5 + 电子/计算机/软件/数据中心 ≥5 + 港口 ≥4 | 华盛顿/俄勒冈各铁路或港口 ≥2 且大学/电子/计算机 ≥2 | `ffpa_usa_reg_pacific_silicon`：电子/计算机/软件/数据中心吞吐 `+12%`、人口资格 `+10%`、教育可及 `+5%` |
| 7 | `je_ffpa_usa_region_sunbelt_aerospace`《南部阳光带精密与宇航基地》 | `STATE_GEORGIA`, `STATE_FLORIDA`, `STATE_SOUTH_CAROLINA`, `STATE_ARIZONA`, `STATE_NEW_MEXICO` | **佐治亚**（合金/电子/精密制造 ≥4 + 铁路 ≥4）+ **佛罗里达**（港口 ≥4 + 大学 ≥3） | 其余 3 州各铁路 ≥2 + 电力/制造 ≥2 | `ffpa_usa_reg_sunbelt_aerospace`：制造业吞吐 `+8%`、州建造效率 `+10%`、人口资格 `+6%` |
| 8 | `je_ffpa_usa_region_rocky_minerals`《落基山战略矿带与大陆横贯走廊》 | `STATE_COLORADO`, `STATE_UTAH`, `STATE_WYOMING`, `STATE_MONTANA`, `STATE_NEVADA`, `STATE_IDAHO` | **科罗拉多**（矿场合计 ≥5 + 铁路 ≥4）+ **犹他**（矿场合计 ≥4 + 铁路 ≥3） | 其余 4 州各矿场 ≥2 + 铁路 ≥2 | `ffpa_usa_reg_rocky_minerals`：矿业吞吐 `+15%`、基础设施 `+15%` |

*(所有 8 项 JE 均预留 `widget = { gui = "gui/ffpa_north_american_cmf.gui" name = "ffpa_usa_region_<id>_cmf_project" container = "custom_widget_container_4" }`，并在 Sync Gate 1 统一注册进 `tools/generate_cmf_project_widgets.py` 生成只读逐州清单与地图跳转按钮！)*

---

### U4（Wave 1 · Lane 1D）：`v2` 公共地基、49 州与 6 大区白名单及开局三层制约定义

**职责**：为 Wave 2 全部 4 条并行 Lane 提供零冗余、零性能负担的公共触发器、开局制约修正与统一管理入口：
1. **15 个大陆前身 strict 白名单**（`ffpa_na_is_predecessor_v2`）+ **4 类出身原型判定**：
   - `ffpa_na_origin_state_authority_v2`：`ZZZGEORGIA`, `ZZZCONNECTICUT`
   - `ffpa_na_origin_city_state_v2`：`ZZZILLINOISCITY`, `ZZZFLORIDACITY`, `ZZZDELAWARECITY`
   - `ffpa_na_origin_farm_v2`：`ZZZIOWAFARM`, `ZZZNEWMEXICOFARM`, `ZZZNEWYORKFARM`
   - `ffpa_na_origin_resource_town_v2`：`ZZZIDAHOWOOD`, `ZZZILLINOISWOOD`, `ZZZNEWHAMPSHIREWOOD`, `ZZZOREGONMINE`, `ZZZSOUTHCAROLINAMINE`, `ZZZWISCONSINMINE`, `ZZZWYOMINGMINE`
2. **49 个连续本土州 region 判定**（`ffpa_usa_is_mainland_state_v2` + `ffpa_usa_owns_all_49_mainland_v2`：直接用 49 条轻量 `owns_entire_state_region` 取代旧版 7,241 行省份遍历表！）；
3. **6 大大陆废土收复区完整省份判定**（`ffpa_na_owns_zone_{potomac,atlantic,great_lakes,mississippi_south,plains_texas,pacific_west}_v2`）：
   - ① **波托马克核心** (`STATE_DISTRICT_OF_COLUMBIA`, `STATE_MARYLAND`, `STATE_VIRGINIA`)
   - ② **大西洋沿岸走廊** (`STATE_NEW_YORK`, `STATE_MASSACHUSETTS`, `STATE_NEW_JERSEY`, `STATE_PENNSYLVANIA`, `STATE_CONNECTICUT`, `STATE_DELAWARE`)
   - ③ **五大湖工业带** (`STATE_ILLINOIS`, `STATE_MICHIGAN`, `STATE_OHIO`, `STATE_INDIANA`, `STATE_WISCONSIN`)
   - ④ **密西西比与深南** (`STATE_GEORGIA`, `STATE_LOUISIANA`, `STATE_ALABAMA`, `STATE_MISSISSIPPI`, `STATE_TENNESSEE`)
   - ⑤ **大平原与得克萨斯** (`STATE_TEXAS`, `STATE_OKLAHOMA`, `STATE_KANSAS`, `STATE_NEBRASKA`, `STATE_IOWA`, `STATE_MISSOURI`)
   - ⑥ **落基山与太平洋沿岸** (`STATE_CALIFORNIA`, `STATE_OREGON`, `STATE_WASHINGTON`, `STATE_COLORADO`, `STATE_UTAH`, `STATE_NEVADA`)
4. **开局三层可拆解制约静态修正**（`common/static_modifiers/ffpa_usa_v2_opening_modifiers.txt`），各自提供**满额档（预备度 < 40）**、**中减档（40–69）**、**轻载减痛档（≥ 70，减免约 35%–40%）** 以及**中段减半档**，严格由 `ffpa_usa_sync_opening_strains_v2` 按当前进度动态切换、脱离 USA 或完工立即清零：
   - 宪政割据：`ffpa_usa_strain_politics_{full,mid,light,half}_v2`
   - 断链大陆：`ffpa_usa_strain_grid_{full,mid,light,half}_v2`
   - 人才断层：`ffpa_usa_strain_science_{full,mid,light,half}_v2`
5. 统一定义 3 个透明公司特许检查 trigger（`ffpa_usa_grid_charter_v2`、`ffpa_usa_mobility_charter_v2`、`ffpa_usa_computing_charter_v2`）供 U2 与 U7 共用。

---

### Sync Gate 1（Wave 1 合流与检查点提交 #1）

单卡整合执行以下共享接缝：
1. 更新 `tools/generate_global_ig_compat.py` 的 `special` 优先表，将 U1 新增的全部 USA 国家理念登记在对应全局理念源下，运行生成并 `--check`；
2. 扩展 `common/scripted_guis/ffpa_byzantium_party_names.txt`：在全部 13 个共享 SGUI 中追加 `else_if = { limit = { country_definition = cd:USA } ... }` 克制美式政党名分支（保守党→**联邦党**、自由党→**共和党**、自由贸易党→**自由企业党**、激进党→**民主党**、社民党→**民主劳工党**、农本党→**农会党**、宗教/基督教党→**基督教民主党**、军方党→**国防党**、共党→**美国共产党**、无政府→**地方自治同盟**、法西斯→**国家秩序党**、革命党→**合众国革命阵线**），并新建双语 `localization/{english,simp_chinese}/ffpa_usa_parties_l_*.yml`；
3. 更新 `tools/generate_cmf_project_widgets.py`：注册 U3 的 8 项《美国大区地方建设工程》，重生成 `gui/ffpa_north_american_cmf.gui` 等产物并 `--check`；
4. 将旧版 6 个 `_v1` 日志（`je_ffpa_na_local_recovery_v1`、`je_ffpa_na_union_agenda_v1`、`je_ffpa_usa_federal_settlement_v1`、`je_ffpa_usa_continental_market_v1`、`je_ffpa_usa_industrial_scale_v1`、`je_ffpa_usa_federal_promise_v1`）与旧决议 `ffpa_usa_charter_decision_v1` 设为静默停用（`is_shown_when_inactive = { always = no }`、`possible = { always = no }`），同步在 `common/on_actions/ffpa_north_american_on_actions.txt` 摘除旧 `_v1` 月度补挂与 49×36 SoL 历史循环（保留文件结构等待 Sync Gate 2 挂入新 `_v2` 入口）；
5. 跑 Gate 1 门禁：`generate_usa_consolidated_modifiers.py --check`、`generate_global_ig_compat.py --check`、`generate_cmf_project_widgets.py --check`、`validate_localization.py`、`check_visible_variable_conditions.py`、`check_playset_guardrails.py`。通过后提交 **Checkpoint Commit #1**（不含用户无关文件）。

---

### U5（Wave 2 · Lane 2A）：统一前 15 大陆前身双轨彻底重构（零撞车原版统一战）

**职责**：彻底替换旧版无力前身玩法，不碰 `WHY`/`WAK`，不复制原版统一战争/和平统一，不加任何拓殖速度修正。

#### 1. 日志 1：`je_ffpa_na_frontier_foundation_v2`《荒原拓界与原乡奠基》
- **4 类出身原型特质（开局即挂，至成立 USA 自动卸除，并沉淀 10 年建国母邦遗产）**：
  - *州政权*（佐治亚/康涅狄格）：`state_tax_capacity_mult = +0.10`、`building_training_rate_mult = +0.10`，但 `country_bureaucracy_mult = -0.05`、`state_turmoil_effects_mult = +0.08`；建国母邦遗产（10 年）：官僚 `+5%`、权威 `+50`；
  - *城邦*（芝加哥/塔拉哈西/威尔明顿）：`state_pop_qualifications_mult = +0.12`、`building_group_bg_manufacturing_throughput_add = +0.06`，但 `state_infrastructure_mult = -0.08`、`country_military_wages_mult = +0.08`；建国母邦遗产（10 年）：制造业吞吐 `+5%`、人口资格 `+5%`；
  - *农庄*（艾奥瓦/拉斯克鲁塞斯/锡拉丘兹）：`building_group_bg_agriculture_throughput_add = +0.10`、`state_birth_rate_mult = +0.05`，但 `state_construction_mult = -0.08`、`country_production_tech_research_speed_mult = -0.05`；建国母邦遗产（10 年）：农业吞吐 `+6%`、生活水平 `+0.3`；
  - *林矿镇*（7 个林/矿镇）：`building_group_bg_mining_throughput_add = +0.10`、`building_group_bg_logging_throughput_add = +0.10`，但 `state_tax_capacity_mult = -0.10`、`country_bureaucracy_mult = -0.06`；建国母邦遗产（10 年）：矿业/林木吞吐 `+6%`、建造效率 `+5%`。
- **5 向原乡实业重建**（正式补全林场与矿山！）：
  - 玩家点击「选定原乡产业方向」触发 `ffpa_na_flavor.100`，从 **① 林业与建材（`building_logging_camp`, `building_furniture_manufactory`, `building_paper_mill`）② 矿业与冶金（各类矿场 + `building_steel_mill`）③ 农牧与食品 ④ 基础制造 ⑤ 铁路与港运** 5 选 1；
  - 改用 `0–100` 进度条（`ffpa_na_homebase_progress_bar_v2`，`default_green = yes`）：达标建筑 ≥3 级、就业 ≥60%、市场接入 ≥80% 时每月 `+6`（约 16 月）；另配 **1 枚主动扶持按钮**（冷却 18 月、12 月 `small` 财政、推进 `+20`）+ 第 50% 触发 1 场中段抉择事件（`ffpa_na_flavor.101`）；完工赋予首都/原乡州高质量永久专精（对应产业吞吐 `+10%` 或基建 `+12%`）+ 州际预备度 `+15`。
- **6 大废土收复里程碑（完整持有对应区全部省份即判定弹出，无论在成立 USA 前还是成立 USA 后均只触发一次！）**：
  - 事件 `ffpa_na_flavor.110–115` 分别对应：**波托马克废墟抢救**（注意：统一前仅给 5 年威望/档案科研短红利，**不发放迁都永久修正，绝不与 U6 唯一迁都事件重复！**）、**大西洋沿岸走廊**（6 年当地港口/基建 `+15%` + 税能 `+10%`）、**五大湖工业带**（6 年当地制造业吞吐 `+12%` + 建造效率 `+12%`）、**密西西比与深南**（6 年当地农牧/基建 `+12%` + 整合 `+25%`）、**大平原与得克萨斯**（6 年当地农牧/油气 `+12%` + 建造 `+10%`）、**落基山与太平洋沿岸**（6 年当地矿业/港口 `+12%` + 移民吸引 `+15%`）；每个里程碑同步奖励预备度 `+12`（若尚未建国）。

#### 2. 日志 2：`je_ffpa_na_interstate_compact_v2`《大陆州际协约》（零撞车原版统一战，纯经济/外交/标准互动）
- **模块 A · 跨州走廊与物资互济协议（2 枚实效外交按钮 + 动态候选弹窗，告别盲轮询）**：
  - 按钮 1：**「洽签州际通商与投资协定」**（冷却 24 月）：点击弹出动态候选事件（`ffpa_na_flavor.120`），自动列出当前最多 3 个关系良好且合法可签条约的其他本土前身；向选中对象发起真实双边条约（`can_create_treaty` 校验，双向 `trade_privilege` + `foreign_investment_rights`），双方获 5 年互济红利（基础设施吞吐 `+10%`、建造效率 `+8%`）+ 我方预备度 `+12`；附完整回执事件（接受/拒绝 `ffpa_na_flavor.121–122`）；
  - 按钮 2：**「推动州际标准与过境互联」**（冷却 24 月）：耗 12 月 `small` 财政，向邻近或同盟前身推广统一轨距、电网与商事标准（条件合法时附加 `transit_rights` 条约），推进预备度 `+15` 并触发 1 次跨州标准协调事件（`ffpa_na_flavor.123`，可选择让利换高友好/高预备度，或强硬定标换本地效率）。
- **模块 B · 州际标准预备度（`0–100` 绿条 `ffpa_na_readiness_bar_v2`，不含任何拓殖速度！）**：
  - 随真实条约数、原乡建设、废土大区收复与市场接入稳步累积；按 3 档提供切实有效的前期加成：
    - `25–49`：移民吸引 `+10%`、威望 `+5%`、外交影响力 `+10%`、整合速度 `+10%`；
    - `50–74`：移民吸引 `+15%`、威望 `+10%`、外交影响力 `+15%`、整合速度 `+15%`；
    - `75–100`：移民吸引 `+20%`、威望 `+15%`、外交影响力 `+20%`、整合速度 `+20%`；
  - **建国实在继承**：成立 USA 瞬间冻结记录 `ffpa_usa_inherited_readiness_v2`：`≥ 70` 使开局三层 debuff 直接降为**轻载减痛档**（立省 35%–40% 痛感），`40–69` 降为**中减档**，`< 40` 承受满额拼凑联邦开局制约！

---

### U6（Wave 2 · Lane 2B）：USA 支柱①（建国超事件、特区迁都、重立联邦与高门槛 2050 单按钮制宪）

**1. 建国超事件（超事件 #1：`ffpa_usa_flavor.100`《星条重燃：第二美利坚合众国》）**：
- `gui_window = event_window_superevent_modern`，仅在首次成立 `cd:USA` 时触发一次（防重锁 `ffpa_usa_formed_superevent_fired_v2`）；
- 交代建国母邦遗产（10 年）、展示由统一前预备度决定的开局三层制约档位，正式开启《重立联邦》《合众国 2050 制宪法案》《大陆动脉与国家电网》《重启科技前沿》与《大陆联邦收官》。

**2. 唯一联邦首都定都事件（`ffpa_usa_flavor.101`《波托马克残垣与联邦首都》）**：
- 门控：`country_definition = cd:USA` + `owns_entire_state_region = STATE_DISTRICT_OF_COLUMBIA` + `NOT = { has_variable = ffpa_usa_capital_decided_v2 }`（建国时已持有则 15 天后弹出，未持有则待日后完整收复特区当月弹出；**全剧仅触发一次，绝不与统一前波托马克废墟短红利重复！**）；
- **3 选 1**：
  - **A. 重建华盛顿联邦特区**：迁都 `STATE_DISTRICT_OF_COLUMBIA`，承担 3 年 `medium` 财政，特区获得 10 年强力重建修正（移民吸引 `+100%`、建造效率 `+35%`、基础设施 `+25%`，把 5,661 人废墟培育成联邦大都会），并向《联邦宪政体制》写入永久**合法性 `+5`、威望 `+8%`**；
  - **B. 定都开国母邦核心都会**：零迁都开销，现首都州获永久「新联邦首都都会」修正（税能 `+12%`、建造效率 `+10%`），并向《联邦宪政体制》写入永久**官僚产出 `+5%`**；
  - **C. 营建内陆防空纵深新都**（需完整持有伊利诺伊/俄亥俄/密苏里/肯塔基任一州，优先迁往最高人口枢纽州）：承担 2 年 `small` 财政，新都州获永久「内陆战略中枢」修正（基础设施 `+15%`、征兵/防御加成），向《联邦宪政体制》写入永久**官僚 `+4%`、权威 `+75`**。

**3. 日志：`je_ffpa_usa_federal_settlement_v2`《重立联邦》**：
- 挂载开局制约①（宪政割据，随进度剥离）；采用 `0–100` 进度条（`ffpa_usa_settlement_bar_v2`）+ 1 枚手动按钮「召开联邦制度大会」（冷却 12 月，不自动突脸弹窗）：
  - **4 场深度制度大会（`ffpa_usa_flavor.102–105`）**，每场均带真实**利益集团好感/激进反应 + 5 年短期磨合代价 + 永久宪政条款（接入 `ffpa_sync_usa_constitution_v2`）**：
    1. `.102` **州际基建与联邦拨款权**：联邦工程统筹（建造 `+8%`、官僚 `-4%`）vs 州际联合拨款（基建吞吐 `+8%`、税能 `+5%`）；
    2. `.103` **崩溃后产权与公共债务清算**：核验旧债权信用（税能 `+8%`、投资池 `+5%`，5 年动乱 `+10%`）vs 确认重建实际占有（动乱 `-10%`、合法性 `+3`，5 年税能 `-5%`）；
    3. `.104` **联邦议会代表与公民登记**：全面公民直接登记（合法性 `+5` + **触发 `ffpa_usa_evolve_ig_intelligentsia_civic_v2` 演进**！）vs 州际自治团体推举（官僚 `+6%`、权威 `+75`）；
    4. `.105` **联邦财政纪律与行政监督**：国会常设预算审计（立法速度 `+6%`、贷款利率 `-10%`）vs 行政应急协调权（权威 `+100`、紧急法案收益强化）。
  - 完成前 2 场后宪政割据 debuff 降半；4 场齐备且进度条满 100（合法性 ≥ 50、官僚 ≥ 0 月度推进）触发收束事件 `.106`，彻底消除宪政割据 debuff、**解锁《联邦四年施政周期》与 8 项美国大区地方工程**，并顺带缓和地方市民协会立场（`ffpa_usa_evolve_ig_petty_bourgeoisie_open_v2`）。

**4. 单按钮独立日志：`je_ffpa_usa_charter_v2`《合众国 2050 制宪法案》**：
- **纯玩家手动决定是否启用**：建国后显示在北美分组，内含简洁现代宪政风味叙事与**唯一按钮** `ffpa_usa_charter_launch_button_v2`（「召集 2050 联邦制宪会议」）；
- **高门槛前置（全部清晰显示在按钮 `possible` 悬浮提示中，零裸变量！）**：
  - `loyalist_fraction = { value >= 0.30 }`（全国效忠派人口占比 ≥ **30%**）
  - `radical_fraction = { value < 0.15 }`（全国激进派人口占比 < **15%**）
  - `government_legitimacy >= 65`（政府合法性 ≥ **65**）
  - `is_at_war = no` 且 `is_enacting_law = no`（和平且无进行中的普通立法）
- **4 编现代制宪事件链（`ffpa_usa_flavor.110–114`）**：
  - `.110`（**宽屏事件 #1**）第 1 编 · 治理原则：总统共和 / 议会共和 / 委员会共和 / 企业国 / 保留现法；
  - `.111` 第 2 编 · 权力分配：普选 / 资格选举 / 技术官僚 / 一党制 / 保留现法；
  - `.112` 第 3 编 · 经济体制：干预主义 / 自由放任 / 计划经济 / 合作所有制 / 保留现法；
  - `.113` 第 4 编 · 现代基本法（公民与数字/电网条款）：多元文化 / 文化排斥 / 公立大学 / 现代国家电网 / 保留现法；
  - `.114` 签署定本：使用 Sync Gate 2 升级的 `ffpa_usa_charter_structure_valid_v2` 核验法律冲突，按**经济 → 基本法 → 权力 → 政体**安全次序生效，并按**实际改动编数（1 / 2 / 3–4 编）**施加阶梯过渡阵痛（2 年轻痛 / 3 年中痛 + 集团不满 / 5 年深度宪政重塑阵痛 + 激进派反弹），完成后关闭日志并刷新动态国名与政体称谓！

---

### U7（Wave 2 · Lane 2C）：USA 支柱②（大陆动脉电网 + 现代制造与超级供应链）& 支柱③（重启科技前沿）

#### 1. 支柱②A：`je_ffpa_usa_continental_grid_v2`《大陆动脉与国家电网》
- 挂载开局制约②（断链大陆，进度过 50% 降半，完工彻底消除）；
- `0–100` 绿条 `ffpa_usa_grid_bar_v2`（本土高接入人口 ≥80% 且有达标铁路/电力建筑时每月 `+3`，未达标 `+0` 不暴力归零），搭配 **3 枚主动工程按钮（冷却 24 月，耗 12 月 `small` 财政 + 12 月 `-5%` 官僚施工负担，直接推进 `+18`）**：
  1. 「跨州高压电网并网工程」
  2. 「大陆干线铁路标准化改建」
  3. 「内河航道与海港枢纽清淤」
- 2 场中段现代冲突事件：`ffpa_usa_flavor.120`（州际电价与跨州配额博弈）、`.121`（公共骨干电网 vs 私营区域电力运营商）；
- 完工事件 `.122`：彻底剥离断链 debuff，二选一永久州奖励（核心 4 大都会走廊州基建/建造 `+15%` vs 全部达标州基建/税能 `+10%`），写入 `ffpa_sync_usa_economy_policy_v2`（永久公司上限 `+1`），**设置 `ffpa_usa_grid_charter_v2` 透明解锁公司①「北美州际电网与联运局」（多电站/变电站同产名贵电 + 铁路产名贵运力！）**，并触发公司特许提示事件 `.128` + 解锁支柱②B + 演进美国农会（`ffpa_usa_evolve_ig_rural_modern_v2`）。

#### 2. 支柱②B：`je_ffpa_usa_advanced_industry_v2`《大陆先进制造与超级供应链》（彻底去“托拉斯”化！）
- 开工锁定本土制造基数并设定固定增幅目标（涵盖现代汽车、机器人、电子、合金、化工、装备等 2050 产业），采用 `0–100` 绿条 `ffpa_usa_industry_bar_v2` + **2 枚主动产业杠杆按钮（24 月冷却）**（联邦供应链标准化补贴 / 跨州产业工人技术培训）；
- 中段事件：`ffpa_usa_flavor.123`（自动化产线冲击传统工厂就业与工资谈判）、`.124`（在营企业长期产能合作协议，真实消费玩家已有公司）；
- 完工事件 `.125`（**宽屏事件 #2《新大陆智造体系》**）：就 2050 现代产业组织二选一——
  - **开放供应链与中小创新生态**：永久公司上限额外 `+1`（全线总计 `+2` 封顶）、全国建造效率 `+8%`、多州永久制造业吞吐 `+8%`；
  - **垂直整合国家级产业巨头**：永久公司吞吐量增益 `+10%`、公司建造增益 `+10%`、核心 3 州永久制造业吞吐 `+15%`（全线公司上限保持 `+1`）；
- **设置 `ffpa_usa_mobility_charter_v2` 透明解锁公司②「大陆先进载具与智造联合体」（复用名贵汽车 + 新增名贵工业机器人）**，发特许提示 `.129`，并触发**美国商会演进**（`ffpa_usa_evolve_ig_industrialists_modern_v2`）。

#### 3. 支柱③：`je_ffpa_usa_science_frontier_v2`《重启科技前沿》（全新高教与高科跃升线）
- 挂载开局制约③（大崩溃人才断层，阶段 1 完成降半，阶段 2 完成彻底消除）；采用 **3 阶段递进结构**（配阶段徽章容器 `custom_widget_container_2` + `0–100` 进度条 `ffpa_usa_science_bar_v2` + 2 枚主动科研拨款/人才引育按钮，冷却 24–30 月）：
  - **阶段 1 · 高等教育与旧世档案抢救（0→33）**：要求本土大学总等级达标（如 ≥15）+ 识字率/教育机构达标 → 触发 `ffpa_usa_flavor.130`：选「公办州立大学网」（永久人口资格 `+8%`、教育可及 `+6%`）vs「精英研究型大学联盟」（永久创新上限 `+10`、科研速度 `+8%`）；**人才断层减半**，可选演进各教派教会（`ffpa_usa_evolve_ig_devout_civic_v2`）；
  - **阶段 2 · 国家实验室与半导体复兴（34→66）**：衔接 Tech & Res `semiconductor` 或 `computer` 科技 + 本土电子/计算机建筑或 `building_research_center` → 触发 `ffpa_usa_flavor.131`：选「联邦国家实验室主攻」（永久科研速度 `+10%`、军工/生产科研加成）vs「产学研风投集群」（永久公司建造 `+8%`、电子/计算机吞吐加成）；**彻底消除人才断层**，**设置 `ffpa_usa_computing_charter_v2` 透明解锁公司③「北美前沿算力与微电子公司」（新增名贵 AI 系统 + 名贵微电子元件）**，发特许提示 `.138`；
  - **阶段 3 · 算力、自动化与智能电网前沿（67→100）**：衔接 `internet` / `automated_industrial_robots` / `smart_energy_grid` 之一 + 软件/数据中心/机器人产能 → 触发 `ffpa_usa_flavor.135`（**宽屏事件 #3《明日的算力边界》**）：直面 2050 自动化冲击劳工与数据治理抉择，给予终局永久创新上限 `+12～+15`、科研速度 `+8%`（写入 `ffpa_sync_usa_science_frontier_v2`），并触发**美国劳工联合会演进**（`ffpa_usa_evolve_ig_trade_unions_modern_v2`）。

---

### U8（Wave 2 · Lane 2D）：USA 支柱④（49 州终局 + 美洲外交）& 常驻《联邦四年施政周期与宪法修正案》

#### 1. 支柱④：`je_ffpa_usa_continental_union_v2`《大陆合众国与美洲格局》（不做外围三区 WAK/WHY/波多黎各）
- 追踪本土 49 州完整统一进度（进度条 `ffpa_usa_mainland_bar_v2`，显示 `已完整控制 X / 49 州`，期间提供轻量整合加速 `+15%` 仅在尚未集齐时生效）；
- **终局里程碑（超事件 #2：`ffpa_usa_flavor.140`《重铸大陆联邦》）**：
  - `gui_window = event_window_superevent_modern`，当 `ffpa_usa_owns_all_49_mainland_v2 = yes` 立即触发，永久授予**《大陆合众国》核心收官加成**（威望 `+18%`、权威 `+120`、合法性 `+5`、整合速度 `+15%`，写入 `ffpa_sync_usa_continental_union_v2`，彻底修复旧版完成后反扣 buff 的败笔！）；
- **轻量美洲外交定位（`ffpa_usa_flavor.141`，在完成 49 州终局或拥有 ≥40 本土州后通过单按钮开启，二选一）**：
  - **A. 《新美洲协约》（半球合作）**：安全调用 `create_power_bloc`（检查已有集团与 `has_dlc_feature = power_bloc_features`，贸易同盟配 `internal_trade`/`external_trade` 或防务组织配 `defensive_cooperation`，严禁 `market_unification`），获得外向外交收益（影响力 `+15%`、威望 `+8%`），并解锁 2 枚面向 **加拿大（`CAN` 或其前身）与墨西哥（`MEX` 或其前身）** 的真实双边条约按钮（`can_create_treaty` 校验通商/投资/共同防御 + 回执事件 `.142–144`）；
  - **B. 《本土优先与西半球克制》**：放弃对外扩张集团，获得永久本土稳健加成（制造业吞吐 `+5%`、军备维护 `-8%`、国内动乱影响 `-10%`），同步触发 `ffpa_usa_evolve_ig_armed_forces_joint_v2`（或联合防务演进）。

#### 2. 常驻治理重做：`je_ffpa_usa_federal_mandate_v2`《联邦四年施政周期与宪法修正案》
- **解锁**：完成《重立联邦》自动开启（无终结 `always = no`）；零逐州变量循环，全部使用轻量国家变量与原生宏指标；
- **核心节奏（48 个月一期）**：
  - 周期进度条 `ffpa_usa_mandate_cycle_bar_v2`（`0–48`，`default_green = yes`）+ 宪政资本/稳定度展示；
  - 每期第 1 月触发 `ffpa_usa_flavor.150`《新届联邦施政纲领》，玩家从 **5 项当期重点法案**中任选 1 项签发（持续 48 月，附明确考核条件）：
    1. **《州际基础设施与清洁电网法》**：当期基建建造效率 `+12%`、电力吞吐 `+6%`；考核：本土 ≥85% 人口市场接入 ≥90% 且未违约；
    2. **《产业竞争与金融稳健法》**：当期税能 `+8%`、投资池效率 `+8%`；考核：`scaled_debt < 0.50` 且低就业制造业占比 < 25%；
    3. **《国家科学前沿与防务现代化法》**：当期科研速度 `+10%`、训练效率 `+10%`；考核：官僚 ≥ 0 且识字/大学维持增长、合法性 ≥ 55；
    4. **《联邦民生保障与劳工协定法》**：当期动乱影响 `-12%`、教育可及 `+5%`；考核：全国激进派 < 15% 且未违约；
    5. **《联邦紧急行政授权法》**：当期建造效率 `+15%`、权威 `+150`、立法速度 `+15%`；考核（更严苛）：合法性 ≥ 65、激进派 < 12%、未违约，并必然引发国会制衡反弹事件。
  - **中段博弈（每期第 24 月）**：按当期法案从 **6 场风格迥异的 2050 现代博弈事件池（`ffpa_usa_flavor.151–156`）** 中抽取 1 场（国会预算听证、最高法院跨州商事裁决、州长联席电网补贴谈判、行业工会自动化协商、审计总署招标复核、紧急授权日落质询），提供“妥协保过关”vs“加码收益担政治风险”的抉择；
  - **3 枚慢节奏主动按钮（冷却严格 `cooldown > duration`）**：
    - 「跨党派预算磋商」（冷却 **24 月**，12 月 `small` 财政 → 12 月合法性 `+5`、动乱 `-10%`，助推履约）
    - 「联邦审计与公开听证」（冷却 **30 月**，12 月 `-5%` 建造 → 降低债务/危机压力、恢复公信并提升下期容错）
    - 「联邦民生与产业纾困」（冷却 **36 月**，12 月 `medium` 财政 → 危机期提前减压或压低激进与动乱）
  - **周期结算与 4 项永久《2050 宪法修正案》**：
    - **履约成功（`ffpa_usa_flavor.160`）**：获得 **`+1` 点「宪政资本」** + 4 年公信红利（合法性 `+4`、官僚 `+6%`）；消耗 1 点宪政资本可通过按钮激活 **4 项永久宪法修正案**（`ffpa_usa_flavor.161–164`，每项限批一次，写入 `ffpa_sync_usa_amendments_v2` 合并为单格！）：
      1. *《州际商事与统一标准修正案》*（基建吞吐 `+6%`、税能 `+6%`）
      2. *《联邦储备与财政纪律修正案》*（贷款利率 `-15%`、投资池效率 `+6%`、铸币 `+5%`）
      3. *《国家科学宪章与数据权利修正案》*（创新上限 `+8`、科研速度 `+6%`、人口资格 `+6%`）
      4. *《现代公民权利与联邦制衡修正案》*（合法性 `+5`、立法速度 `+8%`、动乱影响 `-10%`）
    - **违约 / 停摆危机（`ffpa_usa_flavor.165`）**：若周期结束未达考核、或在周期内发生破产/债务 ≥ 80%/大面积动乱并持续触发危机计数（危机区独立挂载于 `custom_widget_container_4`，条名不含冒号，脚本条名不含 `_crisis_bar`），施加 **4 年重罚**（立法速度 `-20%`、官僚 `-12%`、建造/制造 `-12%`），触发危机应对事件 `.166`；修复后恢复正常周期，已批准修正案永久保留。

---

### Sync Gate 2（核心合流、UI 总装与检查点提交 #2）

单卡整合执行以下全部共享文件合流：
1. 重建 `common/on_actions/ffpa_north_american_on_actions.txt`：仅挂载精简高效的 `_v2` 唯一包装入口（`on_country_formed`、`on_monthly_pulse_country` 轻过滤 15 前身与 `cd:USA`、`on_law_enactment_started/ended` 仅供制宪期防冲突），彻底删除旧 49×36 州历史 `on_state_owner_change` 钩子；
2. 汇总全部新进度条至 `common/scripted_progress_bars/ffpa_usa_v2_progress_bars.txt`（全部严格符合单行 `desc`、`default_green`/`default_bad` 规则、零 `_crisis_bar` 子串）；
3. 升级 `gui/ffpa_usa_journal_presentation.gui` 与 `common/scripted_guis/ffpa_usa_v2_presentation.txt`：全部新日志采用 `ffpa_journal_modifier_banner` 顶栏动态图标（外层复合 `visible` 防残框、无重复占位图标），支柱③挂载 3 阶段徽章网格于 `container_2`，《联邦四年施政周期》危机条挂于 `container_4`；
4. 升级 `tools/generate_usa_charter_rules.py` 支持 2050 现代 4 编法系冲突校验并重生成规则文件；运行 `tools/generate_cmf_project_widgets.py` 为全部新进度条自动生成月度预测；
5. 更新 `tests/check_cmf_presentation.py`：在 `expected` 注册 2 个 USA 超事件（`.100`, `.140`）与 3 个 USA 宽屏事件（`.110`, `.125`, `.135`），并更新 `bar_modes` 与 `native_journals` 注册表；
6. 跑 Gate 2 静态与生成器门禁，通过后提交 **Checkpoint Commit #2**。

---

### U9（Wave 3 · Stage 3A）：全北美/USA 双语 2050 现代克制文风连读清扫

严格按可游玩顺序（15 前身 → 6 废土区 → 建国超事件 → 特区迁都 → 4 联邦大会 → 2050 制宪 → 动脉与先进制造 → 3 阶段科技前沿 → 8 大区地方工程 → 49 州终局与美洲外交 → 四年周期与宪法修正案）通读全部 EN/ZH 本地化文件，执行四项硬质检：
1. **L1 禁词清零（固化入 `check_usa_overhaul_v2.py` 防回流）**：
   - 禁十九世纪古风：`蒸汽起重机`、`蒸汽磨`、`银号`、`银元`、`羊皮卷`、`铁皮档案匣`、`蘸满黑墨`、`互致礼帽`、`行会理事`、`老爷们`、`托拉斯`、`马车`、`telegraph ticker`、`steam crane`、`parchment`、`silver dollar`、`iron-gall`、`trust-busting`；
   - 禁架空口号/中二词：`天火`、`烈火`、`铁血`、`铁序`、`核浩劫`、`俱生怨怼`、`美利坚凯撒`、`霸权铁蹄`；
   - 禁感叹号破折号喊话选项（`……——……！`）。
2. **打破“A 拍桌 B 反驳”套话模板**：相邻事件变换体裁（国会听证速记、电网调度简报、州长联席备忘录、法院判决摘要、产线工程师日志、社区听证见闻、新闻短评），严禁连续两场事件复用相同双人对喷结构。
3. **克制平实复核**：逐条复查 8 集团、9 政体、13 政党、动态国名、3 公司、5 名贵商品、4 修正案、8 地方工程中英文名称与 `#lore` 说明，确保专业、平实、有分量而不浮夸。
4. **双语与格式核对**：EN/ZH 100% 键对称、UTF-8 BOM、单行 `\n\n`、所有大额金额采用 `@money![...|D]`、零 `#ffpa_ink_*`、零错误标签闭合。

---

### U10（Wave 3 · Stage 3B）：专项回归测试、既有测试适配与文档同步验收

1. **新增专项回归测试 `tests/check_usa_overhaul_v2.py`**，程序化断言全部核心设计契约：
   - 15 大陆前身 strict 白名单与 4 类原型完整性（确认不含 `WHY`/`WAK`）；
   - 统一前零拓殖速度修正词条（`state_colony_growth_speed_mult` 命中数为 0）；
   - 建国宪章按钮门槛精确含 `loyalist_fraction = { value >= 0.30 }`、`radical_fraction = { value < 0.15 }`、`government_legitimacy >= 65`；
   - 5 项新名贵商品与 3 家美企的 `building_types`、`base_good`、3 槽不溢出与 `prestige_good_ford_automobiles` 安全复用断言；
   - `tools/generate_usa_consolidated_modifiers.py --check` 通过，模拟满配通关稳态永久国家修正总数 ≤ 6 格、永久公司上限总增幅 ∈ `[1, 2]`；
   - 8 项美国大区地方工程全部覆盖合法 `STATE_*` 且在 `ffpa_north_american_cmf.gui` 中拥有只读逐州清单；
   - 8 大利益集团名称、保守初始理念替换（零残留秘密警察/农奴君主/国教全局源）、6+ 演进升级入口与正负双面特质齐全；
   - 四年周期全部按钮满足 `cooldown > duration`、4 项修正案唯一批准、无 49×36 州变量循环残留；
   - L1 禁词表在全部北美/USA 双语本地化中命中数为 **0**；
   - 同版读档幂等验证（连续调用两次 `ffpa_usa_ensure_all_v2` 状态/修正/变量完全一致）。
2. **适配既有测试脚本**：
   - 将 `tests/check_usa_governance.py` 中被 `check_cmf_project_views.py` 与 `check_fiscal_costs.py` 导入的 `Script` 工具安全保留（或迁入 `tests/script_support.py` 并同步更新导入方）；
   - 更新 `tests/check_global_ig_positions.py`、`tests/check_usa_*.py`、`tests/check_north_america_*.py` 对齐新 `_v2` 契约与静默 `_v1` 定义，确保全仓测试目录无陈旧红灯。
3. **同步更新 6 份权威文档**：
   - `docs/development/north-america.md`（全面切换为 v2 架构、文件、存档 API 与回归入口）
   - `docs/development/modules.md`（更新覆盖与共享接缝登记：USA 政党 SGUI 分支、5 名贵商品与 3 公司、全球 IG 新优先名单）
   - `docs/agent-style-guide.md`（§3.4 更新全仓特殊事件窗配额：超事件 6→8、宽屏 11→14，登记 USA 的 2+3 名单）
   - `docs/journal-regression.md`（登记 USA v2 全部新日志、横幅、进度条与危机区回归清单）
   - `docs/风味路线/北美前身.markdown` 与 `docs/风味路线/USA-美国.markdown`（面向玩家的最新完整路线说明）

---

## 3. 冻结命名空间、事件 ID 与跨模块接口契约表（零冲突核验）

### 3.1 事件号段冻结分配（旧 `ffpa_na_flavor.1–5`、`ffpa_usa_flavor.1–16/.30–31/.40–44` 保留休眠不复用）

| 命名空间与号段 | 归属单元 | 内容与特殊窗标注 |
|---|---|---|
| `ffpa_na_flavor.100–105` | U5 | 原乡 5 向实业选择、中段抉择与完工回执（原版默认窗） |
| `ffpa_na_flavor.110–115` | U5 | 6 大大陆废土收复里程碑（波托马克废墟/大西洋/五大湖/密西西比深南/大平原得州/落基山太平洋，默认窗） |
| `ffpa_na_flavor.120–125` | U5 | 《大陆州际协约》动态候选签约、标准协调与条约回执（默认窗） |
| `ffpa_usa_flavor.100` | U6 | **超事件 #1**：《星条重燃：第二美利坚合众国》（`event_window_superevent_modern`） |
| `ffpa_usa_flavor.101` | U6 | 唯一《波托马克残垣与联邦首都》3 选 1 迁都/定都事件（默认窗） |
| `ffpa_usa_flavor.102–106` | U6 | 《重立联邦》4 场制度大会与完工收束（默认窗） |
| `ffpa_usa_flavor.110–114` | U6 | 《合众国 2050 制宪法案》4 编起草与定本签署（**`.110` 宽屏事件 #1** `event_window_widescreen_classic`，其余默认窗） |
| `ffpa_usa_flavor.120–129` | U7 | 支柱② 2A 动脉电网（`.120–122`）+ 2B 现代制造与供应链（`.123–125`，**`.125` 宽屏事件 #2**）+ 公司①②特许提示（`.128–129`） |
| `ffpa_usa_flavor.130–139` | U7 | 支柱③ 科技前沿 3 阶段（`.130–131`, **`.135` 宽屏事件 #3**）+ 科研中段争议（`.132–133`）+ 公司③特许提示（`.138`） |
| `ffpa_usa_flavor.140–145` | U8 | **超事件 #2**：`.140`《重铸大陆联邦》（`event_window_superevent_modern`）+ 美洲外交定位与加墨双边条约回执（`.141–145`） |
| `ffpa_usa_flavor.150–169` | U8 | 《联邦四年施政周期》每期法案择定（`.150`）、6 场中段听证/司法/州际/工会博弈事件（`.151–156`）、周期履约结算（`.160`）、4 项宪法修正案批准（`.161–164`）、停摆/震荡危机与恢复（`.165–167`） |

### 3.2 冻结日志、进度条与跨模块稳定接口

- **日志 ID（共 15 项，含 8 项大区工程）**：
  - 统一前：`je_ffpa_na_frontier_foundation_v2`、`je_ffpa_na_interstate_compact_v2`
  - USA 主线：`je_ffpa_usa_federal_settlement_v2`、`je_ffpa_usa_charter_v2`、`je_ffpa_usa_continental_grid_v2`、`je_ffpa_usa_advanced_industry_v2`、`je_ffpa_usa_science_frontier_v2`、`je_ffpa_usa_continental_union_v2`、`je_ffpa_usa_federal_mandate_v2`
  - USA 地方工程（分组 `je_group_ffpa_usa_regional_works`）：`je_ffpa_usa_region_{northeast_corridor,great_lakes,tva_grid,gulf_energy,heartland_grain,pacific_silicon,sunbelt_aerospace,rocky_minerals}`
- **脚本进度条 ID（零 `_crisis_bar` 子串！）**：
  - `ffpa_na_homebase_progress_bar_v2`、`ffpa_na_readiness_bar_v2`
  - `ffpa_usa_settlement_bar_v2`、`ffpa_usa_grid_bar_v2`、`ffpa_usa_industry_bar_v2`、`ffpa_usa_science_bar_v2`、`ffpa_usa_mainland_bar_v2`、`ffpa_usa_mandate_cycle_bar_v2`
  - 危机警示红条（挂于 `container_4`）：`ffpa_usa_mandate_strain_bar_v2`（`default_bad = yes` + `is_inverted = yes`）
- **跨 Lane 稳定导出接口**：
  - 身份与理念演进（U1 导出，U6/U7/U8 消费）：`ffpa_usa_ensure_identity_v2`、`ffpa_usa_evolve_ig_{intelligentsia_civic,industrialists_modern,trade_unions_modern,petty_bourgeoisie_open,rural_modern,devout_civic,armed_forces_joint}_v2`
  - 5 大槽永久修正同步（U2 导出，U6/U7/U8 消费）：`ffpa_sync_usa_{constitution,economy_policy,science_frontier,amendments,continental_union}_v2`
  - 公共开局制约同步（U4 导出，U5/U6/U7 消费）：`ffpa_usa_sync_opening_strains_v2`、`ffpa_na_add_readiness_v2`

---

## 4. 旧版 `_v1` 退役与新局幂等保障

遵循用户定案与 `AGENTS.md`（新局起步，不做旧 `v1` 存档折算迁移，保证同版读档 100% 幂等）：
1. **静默退役清单**：旧版 6 项 `_v1` 日志与旧宪章决议在 Sync Gate 1 统一切换为 `always = no`（保留旧事件/静态修正定义体不硬删，防止未知外部引用报错）；旧版 7,241 行 `ffpa_north_american_union_provinces.txt` 与 49×36 月逐州 SoL 历史循环彻底摘出运行时 `on_actions`（若无测试硬依赖则清理或隔离归档）。
2. **三入口严格幂等**：新局初始化（`on_monthly_pulse_country` 首次到达 15 前身）、成立 USA（`on_country_formed`）、同版读档与月度恢复（`ffpa_usa_ensure_all_v2` / `ffpa_na_ensure_all_v2`）连续执行两次保证变量、修正、进度条与日志挂载完全一致；脱离 USA 身份立即暂停并卸载活动期制约与临时状态，保留已完成永久成果。

---

## 5. 全量验收命令清单、实机必测项与交付模板

按实际加载顺序准备 `UPSTREAM_ARGS`（含 CMF、Kuromi AI、Tech & Res、Firefall、1.15 Compat 等）及去掉 CMF 后的 `AFTER_CMF_ARGS`：

```bash
# 1. 全部生成器一致性自检
python3 tools/generate_usa_consolidated_modifiers.py --check
python3 tools/generate_global_ig_compat.py --check --game-root "$GAME" "${UPSTREAM_ARGS[@]}"
python3 tools/generate_usa_charter_rules.py --check --game-root "$GAME" "${UPSTREAM_ARGS[@]}"
python3 tools/generate_cmf_project_widgets.py --check
python3 tools/generate_consolidated_modifiers.py --check
python3 tools/generate_tur_claims.py --check

# 2. 本地化、可见变量、表现层、财政成本与美术尺寸门禁
python3 tests/validate_localization.py
python3 tests/check_visible_variable_conditions.py
python3 tests/check_cmf_presentation.py --game-root "$GAME" --cmf-root "$CMF" "${AFTER_CMF_ARGS[@]}"
python3 tests/check_cmf_project_views.py
python3 tests/check_fiscal_costs.py
python3 tests/check_event_picture_sizes.py

# 3. USA v2 专项回归 + 全仓关联回归
python3 tests/check_usa_overhaul_v2.py --game-root "$GAME" --firefall-root "$FIREFALL" --techres-root "$TECHRES"
python3 tests/check_global_ig_positions.py --game-root "$GAME" "${UPSTREAM_ARGS[@]}"
python3 tests/check_tur_byz_refinement_v3.py --game-root "$GAME" "${UPSTREAM_ARGS[@]}"
python3 tests/check_grouped_rewards.py

# 4. 完整 playset 守卫（核心核验 5 项新名贵商品零溢出 + 国家集团原则 + 短文复核）
python3 tests/check_playset_guardrails.py --game-root "$GAME" --content-load "$CONTENT_LOAD" --list-prose

# 5. 元数据与 Git 卫生检查
python3 -c "import json; json.load(open('.metadata/metadata.json', encoding='utf-8-sig')); print('metadata OK')"
git diff --check
git status --short --branch
```

### 5.1 待游戏内实机复核清单（静态校验无法替代，交付报告必列）

1. **统一前体感**：分别开 1 个林/矿镇与 1 个州政权验证 4 类原型差异、林矿原乡可完成、6 大废土区完整收复自动弹窗，以及《大陆州际协约》真实双边条约与预备度（确认无拓殖速度加成、且建国时切实减免三层开局制约）；
2. **开局制约与迁都/制宪**：成立 USA 核验超事件 #1 正常弹出、三层制约随预备度正确分档；收复华盛顿特区确认唯一迁都事件不重复发奖；核验《合众国 2050 制宪法案》单按钮门槛（效忠派 ≥30%、激进派 <15%、合法性 ≥65）与 4 编阶梯改法阵痛；
3. **3 家美企与名贵电/运力/车实产**：完成 2A/2B/支柱③后分别创办 3 家专属美企，实机确认**电厂、变电站、水电、地热电站同时产出名贵电**，铁路产出名贵运力，公司②正常产出名贵汽车与工业机器人，公司③产出名贵 AI 与微电子元件，无 `error.log` 槽位溢出报错；
4. **利益集团保守→演进 & 政体政党**：确认开局 8 集团名称克制、立场偏保守（无秘密警察/君主农奴/国教错配），随支柱与修正案事件确实发生意识形态升级；切换不同现代法律核验 9 类政体、13 政党名、动态国名与自定义旗帜显示正常；
5. **8 项大区工程与四年周期**：核验独立分组下 8 项地方工程的 CMF 逐州跳转清单与完工永久州修正；体验《联邦四年施政周期》48 月选法案、第 24 月中段听证、履约批准永久宪法修正案（5 大槽总计 ≤ 6 格）与违约停摆危机；
6. **同版读档幂等**：在统一前与 USA 中后期分别存档读档，确认零重复发奖、零进度条重置、零 `error.log` 新增报错。

### 5.2 Codex 交付报告格式要求

执行收尾按 `AGENTS.md` 汇报：① 修改/新增模块与生成器清单；② 存档 API、上游覆盖与共享接缝变动说明；③ 上述 5 组门禁逐条 PASS 摘要；④ 6 项实机待验项；⑤ 最终分支与 `git status --short --branch`（严禁混入用户原有未提交修改）。

---

## 6. 附录：《USA 专属美术资源规格清单（解耦替换包）》

2026-12-21 已接入 3 张美国公司铭牌、5 张名贵商品和 13 张日志与事件图标。八区工程日志与对应永久州修正共用各区专图。区域总图用于跨州桥梁拨款事件 `ffpa_usa_flavor.102`。科技前沿与修宪的合并修正从生成器指定图标。北美区域建设横幅、两张里程碑和四组事件图均已接入。16 场事件的对应关系见[美术规格 §5.3 和 §6](../specs/2026-12-03-ffpa-custom-art-assets-spec.md)。下表最后一列仅保留代码阶段的占位记录。图标按[现行美术规格](../specs/2026-12-03-ffpa-custom-art-assets-spec.md) §4 和 §6.1 交付。非图标资产仍沿用原有地区色板。

| 类别 | 目标 `.dds` 路径 | 母图 / 产物规格 | 画面主题与安全构图 | 代码期安全占位 `.dds` |
|---|---|---|---|---|
| **分组横幅 (1)** | `gfx/interface/illustrations/journal/ffpa_je_group_illu_usa_regional_works.dds` | `2216×400` → `1108×200` DXT5 | 俯瞰跨州输电铁塔、大桥与现代港口货运编组（主体在右 62–96%） | `gfx/interface/illustrations/journal/ffpa_je_group_illu_na_continent_union.dds` |
| **超事件里程碑 (2)** | `gfx/event_pictures/ffpa/ffpa_milestone_usa_second_union.dds`<br>`gfx/event_pictures/ffpa/ffpa_milestone_usa_continental_restored.dds` | `2560×1600` → `1280×800` DXT5（主体在左 `x 0–1460`） | ① 正午联邦大会堂外收听建国广播的人群；② 横贯大西洋至太平洋的现代高速铁路、电网与港口大景 | 复用 `ffpa_scene_na_federal_hall_event.dds` / `ffpa_scene_na_continental_rail_event.dds`（或临时转成 1280×800 / 默认测试兼容） |
| **2050 新场景 (4 对 `_wide` + `_event`)** | `ffpa_scene_usa_potomac_rebuild_{wide,event}.dds`<br>`ffpa_scene_usa_power_grid_{wide,event}.dds`<br>`ffpa_scene_usa_robotics_floor_{wide,event}.dds`<br>`ffpa_scene_usa_science_lab_{wide,event}.dds` | `2560×1440` → `1920×756` + `1700×1200` DXT5 | ① 波托马克河岸吊车林立的现代特区重建工地；② 暮色下绵延山谷的高压变电站与输电走廊；③ 洁净宽敞的现代载具与机械臂装配车间；④ 国家实验室无尘室与大型服务器阵列 | 复用现有 3 套北美图：`ffpa_scene_na_federal_hall`、`ffpa_scene_na_continental_rail`、`ffpa_scene_na_main_street` 及 `ffpa_scene_engineering_works` |
| **公司牌匾 (3)** | `gfx/interface/icons/company_icons/ffpa_company_usa_grid.dds`<br>`gfx/interface/icons/company_icons/ffpa_company_usa_mobility.dds`<br>`gfx/interface/icons/company_icons/ffpa_company_usa_computing.dds` | `512×512` → `256×256` BGRA32 9-mip | 现代行业标志与实体铭牌，分别表现电网联运、车辆制造和精密计算 | 暂复用已核验存在之 `ffpa_company_eurasian_corridor.dds` / `ffpa_company_sumer_eti.dds` |
| **名贵商品图标 (5)** | `gfx/interface/icons/goods_icons/prestige_goods/ffpa_usa_{grid_electricity,continental_transit,industrial_robotics,frontier_ai,microchips}_prestige.dds` | `512×512` → `256×256` BGRA32 9-mip（**严禁自画金桂冠外框**） | ① 高压绝缘子与金属接头；② 现代流线货运机车头；③ 精密六轴工业机械臂；④ ChatGPT 白色六环标志；⑤ 处理器正面，露出金属顶盖与绿色基板 | 已核验必需栈 goods 图标：`electricity.dds`, `transportation.dds`, `robotics.dds`, `ai_systems.dds`, `electroniccomponents.dds` |
| **日志/事件图标 (5 + 8)** | `gfx/interface/icons/ffpa_icons/ffpa_icon_usa_{interstate_compact,science_frontier,mandate_cycle,amendment_seal,regional_works}.dds` | `600×600` → `150×150` BGRA32（等比留出圆框安全区，无外框） | 桥梁伸缩缝、晶圆与芯片、台历、压印机、工程地图与分规。另含八区专图 `ffpa_icon_usa_region_*.dds` | 暂复用现有 7 枚北美图标：`ffpa_icon_{state_lines,union_agenda,federal_compact,charter,continental_market,industrial_scale,federal_promise}.dds` |
