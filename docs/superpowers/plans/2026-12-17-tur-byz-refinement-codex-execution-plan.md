# TUR & BYZ 风味深化与去模板化改造 Codex 施工说明书（R1–R8）

- **日期**：2026-12-17
- **状态**：需求与设计定稿（经三轮深度评审闭环），直接交由 `/codex-executor`（单模型流水线）执行
- **关联权威文档**：
  - 仓库总规约：[AGENTS.md](../../../AGENTS.md)
  - 东地中海模块规约：[docs/development/eastern-mediterranean.md](../../development/eastern-mediterranean.md)
  - 模块依赖与覆盖登记：[docs/development/modules.md](../../development/modules.md)
  - CMF 与日志界面规范：[docs/development/cmf.md](../../development/cmf.md)、[docs/journal-regression.md](../../journal-regression.md)
  - 表现层与文风总纲：[docs/agent-style-guide.md](../../agent-style-guide.md)、[2026-12-05 日志表现层与事件弹窗统一设计规约](../specs/2026-12-05-je-ui-and-event-window-standard-design.md)
  - 前序重铸基线：[2026-12-09 TUR 重铸设计规约](../specs/2026-12-09-tur-overhaul-design.md)、[2026-12-05 BYZ 重铸设计规约](../specs/2026-12-05-byz-overhaul-design.md)
- **目标运行环境**：Victoria 3 `1.15.*`、`2050: The Fire Falls`、`2050 Firefall — Victoria 3 1.15 Compatibility`、`[1.15] Tech & Res`、`[1.15] Community Mod Framework`

---

## 0. 改造目标、设计定稿映射与 1.15 引擎硬红线

### 0.1 五大实机反馈与本轮改造映射

本轮施工针对 T1–T8 实机游玩反馈的五类体验短板做系统级精修，同时覆盖 TUR 与 BYZ 的同类问题：

| 玩家实机痛点 | 代码库实测根因 | 本轮定稿改造方向 | 对应模块 |
|---|---|---|---|
| **1. TUR 边疆完成事件与 BYZ 高度雷同、套模板感严重** | TUR 10 前线与 BYZ 7 战区复刻了完全相同的“通用 2 选 1 完成窗 + 通用 3 档花钱安置二弹窗（`.170–.179` vs `.100–.106`）”，甚至开线动员修正 3 条数值一模一样 | 彻底砍掉 TUR 的第二段通用花钱安置弹窗（`.170–.179` 休眠保兼容），将 10 条前线完成事件改写为**一地一案 + 路线分化 + 跨系统联动**的单弹窗抉择；三路线开线动员彻底分化；顺手修正 BYZ 安置文案年化/周化误差 | **R4** |
| **2. `ffpa_ottoman` 文化与 Firefall `turkish` 100% 重合；《奥斯曼共同体》与 BYZ 镜像克隆且偏易** | Firefall 上游 `turkish` 已自带 `tradition_rumelian` 与 `{ coffee tea }`，导致 `ffpa_ottoman` 零机械增量；`je_ffpa_tur_ottoman_commonwealth` 与 BYZ 共用 3 绿条骨架及 6 个 `ffpa_imperial_*` 修正 | `ffpa_ottoman` 扩展为 **3 传统**（`tradition_rumelian` + `arab_cultural_sphere` + `tradition_persianate`）+ `{ coffee tobacco }`，完成时对全部已整合安纳托利亚 11 核州及已整合稳定外围前线州授故土并转化 20% 已接纳人口；日志彻底放弃三绿条，重构为**「帝国共识」+「守旧阻力（自然回落 + 无损减压）」+ 跨区版图硬实证 + 4 枚现代政经按钮** | **R2 + R5** |
| **3. 永久修正过多过零散（TUR 常驻 20–22 格、BYZ 18 格）** | 建国 3 辩论 + 终局、7 前线、6 矢、3 阶中枢、3 阶陆桥、西方 4 会议、公共体 3 支柱各自独立挂格，且多出 3 个 20 年冗余过渡遗产 | 引入确定性 Python 生成器 `tools/generate_consolidated_modifiers.py` 预生成组合/进阶聚合静态修正，实现**单一公共修正随进度动态追加异质词条**，将 TUR 压至 **5–6 格**、BYZ 压至 **5–6 格**，并吸收 3 个 20 年冗余遗产与合并《首都供给状态》双格 | **R2（生成）+ R3/R4/R6（接入）** |
| **4. 《重建安纳托利亚》顶部文本与进度条重复，GDP 展示精确到个位的原始大数字** | `status_desc` 与 `*_growth_bar_caption` 及 tooltip 三重重复，且错将 raw GDP 涨幅标注为“完成 X%”；全仓用 `|0` 展示 GDP/大额金额，未启用 Vic3 `1.15` 原生 `|D` | 删除 TUR《重建安纳托利亚》、GRE《群岛与大陆》及 TUR 三支柱日志的冗余 `status_desc`；修复完成度标签矛盾；全仓（含东地中海与北美）大额 GDP 与货币统一改为原生 **`@money![...|D]`** 动态 `K/M/B` 格式 | **R1** |
| **5. 前期/支柱日志（如《六矢纲领》）门槛过低、缺乏互动与期间阵痛** | Firefall 2050 开局即带现代法律，`ffpa_tur_monthly_modernization_v2` 的 `*_ready_v2` 会当月瞬间秒通；按钮 0 成本无并发上限；BYZ《新罗马再加冕》去重后建国次月秒通 | **TUR**：《六矢纲领》废秒通、18 月施工、最多并发 2 项（双开叠双倍阵痛）、2050 级高门槛（含机构等级）、6 套单矢阵痛 + 6 场中段冲突事件；同步强化《重建安纳托利亚》、三线建国、《两洲之门》、《欧亚大陆陆桥》施工期 debuff 与互动；**BYZ**：《新罗马再加冕》加持续阵痛 + `0–24` 稳态巩固条 + 按钮；《复兴新罗马》加施工负担；《罗马人的共同体》加行政成本、提门槛与 3 枚互动按钮 | **R3 + R6** |
| **6. 贯穿全仓：贴合 2050 架空未来近现代政经语境** | 既有东地中海文本残留“维拉耶特、瓦克夫、坦志麦特、御前、朝觐、化武功为文治、枢密院、帕夏、皇室巡幸、田产清丈、地契、簿册”等过偏十九世纪古风词 | 确立**全仓 2050 近未来现代通用政经语境红线**，新增/改写文本全面去古风，并专门执行一次全仓东地中海既有本地化排查与双语清扫 | **R7（全量清扫）+ 全模块遵守** |

---

### 0.2 施工硬红线与 Victoria 3 `1.15` 引擎避坑清单（执行前必读）

> **弹性边界原则**：本文档冻结**机制规格、模块边界、事件/变量/进度条命名契约、存档兼容策略、并行分工与验收门禁**；脚本内部局部变量拆分、具体事件剧情文笔（须严守 2050 近未来语境与 `docs/agent-style-guide.md`）、AI 权重微调由执行阶段按本地最终数据库自主打磨。

1. **禁止触碰的外部包与上游边界**：
   - 禁止复制、覆盖或调用外部独立包（`2050-firefall-core-balance`、`ffpa-building-pruning*`、`ffpa-techres-auto-pm-adapter`）的任何技术对象；
   - 禁止修改 Firefall 上游 `turkish` / `greek` 文化定义、上游 `TUR` 国家/成立定义，禁止修改共享 15 项地区建设的 `ffpa_<region>_complete` 契约与 BYZ 西方整合桥接查询。
2. **排他身份门控**：
   - 所有 country scope 身份断言一律使用 `country_definition = cd:TUR`、`cd:GRE`、`cd:BYZ`，禁止裸用 `c:TAG ?= this` 作为排他门控。
3. **Victoria 3 `1.15` 静态修正聚合约束（极易踩坑！）**：
   - Vic3 `1.15` **不存在**运行时动态增删词条的 `dynamic_modifier`，`add_modifier` 仅支持静态修正 + 可选标量 `multiplier`；
   - **严禁将 `country_expenses_add = 1`（需 GDP `multiplier`）与普通固定百分比词条放进同一个静态修正**！否则乘数会把百分比词条放大数千倍！因此《首都供给状态》合并储备 ≥80 双格时，须用固定比例维护词条（已验证 `1.15` 存在：`country_government_wages_mult = 0.06` + `country_bureaucracy_mult = -0.03`）替代独立的 `ffpa_tur_capital_supply_expenses_v2`；
   - 由 `tools/generate_consolidated_modifiers.py` 批量生成的组合静态修正（如 127 种战区位掩码）**严禁**手写维护，必须由生成器输出并支持 `--check` 校验；本地化键统一使用 `$BASE_NAME$` / `$BASE_DESC$` 复用，避免文本爆炸。
4. **进度条与 CMF 表现层硬门禁（对照 `tests/check_cmf_presentation.py` & `check_playset_guardrails.py`）**：
   - 进度条 `desc` / `second_desc` 展开双语间接引用后**严禁含 `\n`**；
   - 禁用 `#tooltippable` 整行下划线，禁用条面 `|2]`；
   - 新增脚本进度条名称**严禁含 `_crisis_bar`**（会触发 `check_cmf_presentation.py:433` 断言失败！例如共同体反扑红条命名为 `ffpa_tur_commonwealth_backlash_bar_v3` 并设 `default_bad = yes` + `is_inverted = yes`）；
   - 单向绿条只用 `default_green = yes`，**严禁**混用 `marker` / `progress_texture` / `background_texture`；
   - `*_growth_bar` 条面必须保留 `|0]%#!` 供完成进度百分比显示，但 GDP 基准/当前/目标数值必须改用 `@money![...|D]`（已验证 Vic3 `1.15` 原生支持 `ScriptValue(...)|D` 动态 `K/M/B` 格式化）；
   - 新增或替换进度条后，**必须同步更新 `tests/check_cmf_presentation.py` 中的 `bar_modes` 与 `native_journals` 注册表**。
5. **事件防重入与键值防冲突（对照 `tests/check_playset_guardrails.py`）**：
   - 任何事件的 `immediate` 若 `remove_variable = *_scheduled*`，**必须在同一 `immediate` 块内** `set_variable = *_fired*`；
   - 事件 `desc` / `flavor` 键绝对不得与任一 `option.name` 键重名；
   - 每个事件 `desc` / `flavor` 正文不得过短（中文 ≥ 25 字、英文 ≥ 75 字符），严禁残留占位文案；
   - 选项永久或公共修正变化须直接写在选项内或通过明确 `custom_tooltip` 预览，不得依赖“点击后才写入的变量”来决定悬停是否显示。
6. **玩家可见条件零裸变量（对照 `tests/check_visible_variable_conditions.py`）**：
   - 所有日志 `possible`、非隐藏 `outcome.trigger`、按钮 `possible`、决议 `possible` 及它们调用的 `scripted_trigger` 中，**严禁裸露 `has_variable` 或 `var:` 比较**；内部状态进 `hidden_trigger`，玩家可见门槛用 `custom_tooltip` 绑定 `ffpa_journal_ui_l_*.yml`。
7. **存档 API 与旧定义保留**：
   - 禁止删除既有 `_v1`/`_v2`/`_v3` 静态修正定义、旧事件定义（如 `.170–.179`）与存档变量定义；旧对象设为休眠/不再新派发，并由幂等迁移 `ffpa_migrate_tur_byz_refinement_v3` 统一把旧版零散修正切换至新公共成长修正。
8. **全局 2050 架空未来近现代政经语境红线**：
   - 本 Mod 设定为 **2050 大崩溃后近未来重建**。所有本次新增及改写的日志名、按钮名、修正名、事件标题/选项/正文，一律使用现代通用的宪政、行政、能源、航运、防务、社群治理词汇，严禁堆砌过偏十九世纪的古风专有名词（详单见 **R7**）。
9. **双语编码与实机纪律**：
   - 全部 `.yml` 维持 **UTF-8 BOM**、英文与简中键集合 100% 严格对称、单行 `\n\n`；
   - 禁止修改 `common/prestige_goods/` 超出 `1.15.3` 每种 `base_good` 3 槽上限；禁止调用 `create_power_bloc` 违反 `unlocking_identity` / `primary_for_identity`；
   - 施工期间不启动本地 Victoria 3 游戏进程；交付报告严格区分已静态验证项与待游戏内实机验收项。

---

## 1. 工作流拓扑与并行施工编排（Single-Model Parallel Lanes）

本次改造拆分为 **8 个模块化施工单元（R1–R8）**，按 **Phase 0 → Wave 1（3 路并行）→ Sync Gate 1 → Wave 2（3 路并行）→ Sync Gate 2 → Wave 3（2 阶段总装与验收）** 推进。同一波次内的各条 Lane 严格遵守**文件所有权隔离**，可直接并行执行并在 Sync Gate 统一合流校验。

```mermaid
flowchart TD
    P0["Phase 0: 基线检查与契约冻结 (git status / 路径 / ID表)"]
    
    subgraph W1["Wave 1: 解耦基础设施与 BYZ 线 (3 路并行, 文件零重叠)"]
        L1A["Lane 1A (R1)<br/>冗余 status_desc 清扫<br/>全仓 |D 动态单位格式化"]
        L1B["Lane 1B (R2)<br/>ffpa_ottoman 文化3传统<br/>公共成长修正生成器 tools/"]
        L1C["Lane 1C (R3)<br/>BYZ 前中期日志提难<br/>再加冕/复兴新罗马/共同体"]
    end

    G1["Sync Gate 1: 生成器 --check + 静态/本地化/可见变量校验"]

    subgraph W2["Wave 2: TUR 核心体验重铸 (3 路并行, 按子域隔离)"]
        L2A["Lane 2A (R4)<br/>TUR 10 前线一地一案单弹窗<br/>三路线分化动员 + 接入公共修正"]
        L2B["Lane 2B (R5)<br/>TUR 新奥斯曼共同体重构<br/>共识+阻力双条/4按钮/故土转化"]
        L2C["Lane 2C (R6)<br/>TUR 六矢硬核重做 + 前期/陆桥提难<br/>接入剩余公共修正 + v3 幂等迁移"]
    end

    G2["Sync Gate 2: 共享接缝合流 (progress_bars / CMF GUI / forecasts / ensure)"]

    subgraph W3["Wave 3: 全仓语境收口与全套回归 (串行收口)"]
        R7["Stage 3A (R7)<br/>全仓东地中海 2050 架空未来<br/>去古风排查与双语清扫"]
        R8["Stage 3B (R8)<br/>全量测试升级 + 新增 refinement_v3 检查<br/>文档更新 + 最终门禁验收"]
    end

    P0 --> L1A & L1B & L1C
    L1A & L1B & L1C --> G1
    G1 --> L2A & L2B & L2C
    L2A & L2B & L2C --> G2
    G2 --> R7 --> R8
```

### 1.1 并行波次文件所有权隔离矩阵（防合并冲突）

| 波次 / Lane | 独占创建或主改文件 | 共享接缝处理规则（仅在 Sync Gate 合流或按切片严格分区） |
|---|---|---|
| **Wave 1 · Lane 1A (R1)** | `localization/*/ffpa_journal_ui_l_*.yml`（GDP 键）、`localization/*/ffpa_north_american_*_l_*.yml`、`localization/*/ffpa_usa_journal_presentation_l_*.yml`、`localization/*/ffpa_l_simp_chinese.yml`（BYZ 安置费用文案修复） | `ffpa_eastern_mediterranean_journal_entries.txt` 仅删 L16/L366 `status_desc`；`ffpa_turkish_route_pillars.txt` 仅删 3 处 `status_desc` |
| **Wave 1 · Lane 1B (R2)** | `common/cultures/ffpa_imperial_cultures.txt`、**新增** `tools/generate_consolidated_modifiers.py`、**生成产物** `common/static_modifiers/ffpa_consolidated_modifiers_gen.txt`、`common/scripted_effects/ffpa_consolidated_modifiers_gen.txt`、`localization/*/ffpa_consolidated_modifiers_gen_l_*.yml` | 不改任何既有事件/日志；仅导出稳定刷新 API `ffpa_sync_*_consolidated_v3` 供 Lane 1C 与 Wave 2 调用 |
| **Wave 1 · Lane 1C (R3)** | `common/scripted_buttons/ffpa_byzantine_restoration_buttons.txt`（或新增 `ffpa_byzantine_commonwealth_buttons.txt`）、`events/ffpa_eastern_mediterranean_events.txt`（仅 BYZ 区块）、`common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`（仅 L442–800 BYZ 区块） | 新增 BYZ 巩固条暂写独立尾段并在 Sync Gate 1 合入 `ffpa_eastern_mediterranean_progress_bars.txt`；在 Sync Gate 1 后接入 Lane 1B 的 BYZ 公共修正刷新 |
| **Wave 2 · Lane 2A (R4)** | `common/scripted_effects/ffpa_turkish_flavor_effects.txt`（前线区块）、`events/ffpa_turkish_flavor_events.txt`（`.61–.68/.161–.162/.170–.179` 区块）、`common/static_modifiers/ffpa_turkish_flavor_modifiers.txt`（前线与三线动员区块） | 消费 R2 的 `ffpa_sync_tur_frontier_hegemony_v3`；调用 R5 导出的共同体共识/阻力微调接口（约定名称见 §3.3） |
| **Wave 2 · Lane 2B (R5)** | `common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`（仅 L106–241 共同体区块）、**新增** `common/scripted_buttons/ffpa_turkish_commonwealth_buttons.txt`、`events/ffpa_eastern_mediterranean_events.txt`（仅 `.3/.13–.15` 区块）+ `events/ffpa_turkish_flavor_events.txt`（新增 `.180` 反扑事件） | 导出 `ffpa_tur_commonwealth_adjust_consensus_v3` / `ffpa_tur_commonwealth_adjust_backlash_v3` 稳定接口供 R4 调用；进度条在 Sync Gate 2 统一合流 |
| **Wave 2 · Lane 2C (R6)** | `common/journal_entries/ffpa_turkish_route_pillars.txt`、`common/scripted_buttons/ffpa_turkish_route_pillar_buttons.txt`、`common/scripted_triggers/ffpa_turkish_route_pillars.txt`、`common/scripted_effects/ffpa_turkish_route_pillars.txt`、`common/journal_entries/ffpa_turkish_reconstruction_programs.txt`、`common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`（仅 L1–105, L243–349 重建与两洲之门区块）、`events/ffpa_turkish_flavor_events.txt`（新增 `.181–.188`）、`common/scripted_effects/ffpa_permanent_governance_effects.txt`（中枢/首都公共修正接入） | 统一编写并挂载总迁移入口 `ffpa_migrate_tur_byz_refinement_v3`；GUI/预测悬浮在 Sync Gate 2 统一合流 |
| **Wave 3 · Stage 3A–3B (R7–R8)** | 全部 `localization/{english,simp_chinese}/ffpa_*_l_*.yml`、`tests/*.py`、`docs/development/eastern-mediterranean.md`、`docs/journal-regression.md` | 串行收口，确保零双语漂移与全测试通过 |

---

## 2. 分模块详细施工规格（R1–R8）

### Phase 0：基线检查与契约冻结（开工前必做）

1. 执行 `git status --short --branch`，记录现有工作树状态（严禁覆盖无关修改）。
2. 核对本地 Victoria 3 游戏根目录与完整 playset `content_load.json` 路径（用于最终运行 `tests/check_playset_guardrails.py`、`check_tur_overhaul_v2.py`、`check_byz_overhaul_v2.py`）。
3. 确认本文档 §3 的事件 ID、变量、进度条与公共修正命名表在仓库内零冲突后再动工。

---

### R1（Wave 1 · Lane 1A）：日志冗余 `status_desc` 清扫 & 全仓动态 `K/M/B`（`|D`）单位格式化

**目标**：彻底解决图 4 的文本重复与个位大数字问题，并一次性收口全仓同类问题与 BYZ 战后费用文案误差。

1. **移除 5 处冗余 / 静态 `status_desc`**：
   - `common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`：
     - 删除 `je_ffpa_tur_rebuild_anatolia` 的 `status_desc = { first_valid = { desc = ffpa_tur_rebuild_anatolia_growth_status } }`；
     - 删除 `je_ffpa_gre_islands_and_mainland` 的 `status_desc = { first_valid = { desc = ffpa_gre_islands_and_mainland_growth_status } }`。
   - `common/journal_entries/ffpa_turkish_route_pillars.txt`：
     - 删除 `je_ffpa_tur_republic_modernization_v2`、`je_ffpa_tur_republic_regional_pact_v2`、`je_ffpa_tur_directorate_landbridge_v2` 顶部的静态规则 `status_desc`（必要规则说明移入进度条/按钮/阶段格悬浮）。
   - `common/scripted_progress_bars/ffpa_eastern_mediterranean_progress_bars.txt`：
     - 将 BYZ 7 条战区红条中重复挂载的 `ffpa_byz_campaign_deferred_v2`（已在 JE 动态 `status_desc` 显示）移出 `monthly_progress`（与 TUR 10 条前线保持一致）；
     - 保留 `ffpa_tur_rebuild_anatolia_growth_bar` 与 `ffpa_gre_islands_and_mainland_growth_bar` 的 `monthly_progress` 悬停详情键（使其成为单处动态明细来源，不再与顶部 `status_desc` 重复）。
2. **修复“完成 X%”与进度条百分比打架的 Bug，全仓升级原生 `@money![...|D]`**：
   - `localization/{simp_chinese,english}/ffpa_journal_ui_l_*.yml`：
     - **进度条条面**（`ffpa_tur_rebuild_anatolia_growth_bar_caption`、`ffpa_gre_islands_and_mainland_growth_bar_caption`）：保留 `|0]%#!`（符合 `check_cmf_presentation.py:449` 断言），将 `baseline`、`target` 及补充显示的 `current_gdp` 改为 `@money![...|D]`，并注意将 TUR 目标文案同步调整为 `+20%`（与 R6 对齐）：
       - 例（简中）：`$ffpa_tur_rebuild_anatolia_growth_bar$   #v [JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)|0]%#!（当前 @money!#v [JournalEntry.GetCountry.MakeScope.ScriptValue('ffpa_growth_current_gdp')|D]#! / 目标 @money!#v [JournalEntry.GetCountry.MakeScope.ScriptValue('ffpa_tur_rebuild_anatolia_target')|D]#!）`
     - **进度条悬浮详情**（`ffpa_tur_rebuild_anatolia_growth_status`、`ffpa_gre_islands_and_mainland_growth_status`）：将所有 GDP 基准/当前/目标改用 `@money![...|D]`，将错误标签 `完成 X%` / `X% complete` 修正为 **`已增长 +X%`** / **`+X% growth`**（或同步展示涨幅与目标达成率）。
     - **完成条件 tooltip**（`ffpa_ui_gdp_growth_15_tt` → 视 R6 改为 `+20%` 文案、`ffpa_ui_gdp_growth_20_tt`）：所有 `baseline` / `current` / `target` 改用 `@money![...|D]`。
   - **全仓其他大额金额一并升级 `|D`**：
     - `localization/{simp_chinese,english}/ffpa_north_american_economy_l_*.yml`（`ffpa_usa_grant_cost_hover_tt`）；
     - `localization/{simp_chinese,english}/ffpa_usa_journal_presentation_l_*.yml`（`ffpa_usa_ui_grants`）；
     - `localization/{simp_chinese,english}/ffpa_north_american_governance_l_*.yml`（`ffpa_usa_gov_costs_v1`、`ffpa_usa_gov_{conference,credit_line,relief}_effects_v1`），同时将 `ffpa_usa_gov_industry_inputs_v1` 中生活水平 `|0` 修正为 `|1` 避免截断小数；
     - 排查全仓所有涉及 `gdp` / `weekly_grant` / `total_cost` / `expenses` 的 `|0` 格式，统一改为 `|D`。
3. **顺手修复 BYZ 战后安置文案误差**：
   - `localization/{simp_chinese,english}/ffpa_l_*.yml`：`ffpa_byz_restoration_postwar_{weak,medium,strong}_tt` 中将误写的“每周 GDP 的 `0.025% / 0.05% / 0.1%`”修正为与 `ffpa_fiscal_weekly_{small,medium,large}_v1` 一致的“年化 GDP 的 `0.25% / 0.50% / 0.75%`（按周扣除）”。

---

### R2（Wave 1 · Lane 1B）：`ffpa_ottoman` 文化重构 & 公共成长修正确定性生成器

**目标**：彻底赋予 `ffpa_ottoman` 真实的跨帝国机械身份，并搭建 Python 生成器将 TUR/BYZ 20 格级零散永久修正压缩为 **5–6 格动态成长的公共修正**。

#### 2.1 `ffpa_ottoman` 文化重构（`common/cultures/ffpa_imperial_cultures.txt`）

- 保持不改动 Firefall 上游 `turkish` 文化；
- 修改 `ffpa_ottoman` 定义：
  - `religion = sunni`、`heritage = heritage_anatolian`、`language = language_oghuz`（保持历史与语言延续）；
  - **`traditions` 扩容为 3 项帝国传统**：
    ```pdx
    traditions = {
        tradition_rumelian
        arab_cultural_sphere
        tradition_persianate
    }
    ```
    *(全部 3 项已核实存在于 Firefall `02_traditions.txt`；在 `law_cultural_exclusion` / `law_subjecthood` 下可直接为巴尔干、黎凡特、两河、埃及、马格里布、汉志、库尔德、阿塞拜疆、波斯系文化提供原生 `+25` 接纳度桥梁，彻底区分于 `turkish` 仅有的 `tradition_rumelian`。)*
  - **`obsessions` 差异化调整**：改为 `{ coffee tobacco }`（区别于 Firefall `turkish` 的 `{ coffee tea }`）。
- 同步更新 `ffpa_ottoman` 相关的百科/风味说明本地化，准确反映其跨巴尔干—阿拉伯—高原三传统的现代帝国公民身份。

#### 2.2 确定性 Python 生成器：`tools/generate_consolidated_modifiers.py`

导入 `tools/ffpa_script.py`（禁止从 `tests/` 导入），支持 `--check` 校验模式，自动生成以下 4 份纳入版本管理的产物：
- `common/static_modifiers/ffpa_consolidated_modifiers_gen.txt`
- `common/scripted_effects/ffpa_consolidated_modifiers_gen.txt`
- `localization/english/ffpa_consolidated_modifiers_gen_l_english.yml`（UTF-8 BOM）
- `localization/simp_chinese/ffpa_consolidated_modifiers_gen_l_simp_chinese.yml`（UTF-8 BOM）

**核心工程机制**：
- 每组公共成长修正对外只使用**一个固定的玩家可见名称与说明**（所有组合子键的本地化通过 `$ffpa_cons_<group>_name$` 与 `$ffpa_cons_<group>_desc$` 复用，双语总行数精简且零冗余）；
- 每个 `ffpa_sync_<group>_v3` scripted effect 先清除该组所有旧子键（以及对应的旧版零散 `_v1`/`_v2` 修正），再根据当前已完成的存档变量组合计算精确的聚合子键并挂载——**在玩家修正栏中永远只占 1 个槽位，每完成一条前线/一项改革/一场辩论，该唯一修正的词条列表便实时无损追加新词条**；
- 生成器内部执行**词条去重相加**（相同 modifier_type 的浮点值按四舍五入至 4 位小数求和，求和为 `0` 的条目自动省略），并输出精确汇总统计供评审与测试断言。

#### 2.3 10 组公共成长修正精确归组矩阵（TUR 压至 ~6 格、BYZ 压至 ~6 格）

| # | 阵营 | 公共修正显示名（2050 现代语境） | 刷新 Effect API | 吸收的既有零散来源 | 组合结构与预估定义数 | 特殊规则 |
|---|---|---|---|---|---|---|
| 1 | TUR 高门 | 《高门宪政体制》 | `ffpa_sync_tur_porte_constitution_v3` | 建国初政 `federal_reunion_v2` + `.10`（2选）+ `.11`（3选）+ `.12`（3选）+ `.13` 终局宪章（3选） | 阶段递进 + 组合（含中间态约 80 个） | `ffpa_ottoman_civic_compact`（10 文化接纳表）独立保 1 格 |
| 2 | TUR 共和国 | 《安卡拉宪政体制》 | `ffpa_sync_tur_republic_constitution_v3` | 建国初政 `federal_reunion_v2` + `.20`（2选）+ `.21`（2选）+ `.22`（2选）+ `.23` 终局奠基（3选） | 阶段递进 + 组合（约 38 个） | `ffpa_tur_anatolian_citizenship`（10 文化接纳表）独立保 1 格 |
| 3 | TUR 重建总署 | 《国家重建总署纲领》 | `ffpa_sync_tur_directorate_constitution_v3` | 建国初政 `federal_reunion_v2` + `.30`（2选）+ `.31`（3选）+ `.32`（3选）+ `.33` 终局总纲（3选） | 阶段递进 + 组合（约 80 个） | — |
| 4 | TUR 三线共用 | 《边疆整合伟业》（按路线显式定名：两海边疆伟业 / 共和国边疆安全体系 / 欧亚走廊边疆体系） | `ffpa_sync_tur_frontier_hegemony_v3` | 高门 7 前线国家永久奖 + `.139` 终局；总署 4 前线国家永久奖；共和国 2 前线国家永久奖 + `.119` 终局（含吸收原 20 年 `pact_legacy_v2` 精华） | 高门 7-bit + 终局（128 个）；总署 4-bit（15 个）；共和国 2-bit + 协约/终局（7 个） | 各前线**永久州修正**保持独立不变 |
| 5 | TUR 共和国 | 《六矢现代法典》 | `ffpa_sync_tur_six_arrows_codex_v3` | 6 项现代改革永久奖励（含国防双分支 `.22` 联动）+ 完成 6/6 时吸收原 20 年 `modernization_legacy_v2` 精华（不再发 20 年重复修正） | 5-bit × 国防 3 态（0/文官/军工）= 95 个 | 施工期改用单矢阵痛修正，取消旧 `reform_momentum_v2` |
| 6 | TUR 重建总署 | 《欧亚大陆陆桥总纲》 | `ffpa_sync_tur_landbridge_master_v3` | 阶段 1 → 阶段 2 → 阶段 3（国资/外投双选）→ 阶段 4 终局（吸收原 20 年 `landbridge_legacy_v2` 与 `.129` 永久公司奖励） | 纯线性进阶（**6 个**） | 彻底消灭阶段 4 同一天发 2 个近名修正的臃肿现象 |
| 7 | TUR 共用 | 《国家现代行政体制》 | `ffpa_sync_tur_center_administration_v3` | 《中枢与行省》阶段 1（税籍）→ 阶段 2（审计院）→ 阶段 3 终局大典 `.145`（6 种路线遗产） | 纯线性进阶（**8 个**） | 完成后 3 格变 1 格 |
| 8 | TUR 共用 | 《安纳托利亚与海峡国策》 | `ffpa_sync_tur_anatolia_straits_policy_v3` | 安纳托利亚规划大会 `.40`（3选） × 新海峡公约 `.41`（3选） | 4×4 − 1 = **15 个** | 州修正留在东色雷斯，国家层 2 格变 1 格 |
| 9 | BYZ | 《东罗马光复伟业》 | `ffpa_sync_byz_restoration_hegemony_v3` | 七大战区国家永久奖励（`balkans`..`spania`）+ 全七战区终局 `ffpa_byz_renovatio_imperii_v1` | 7-bit + 终局（128 个） | 8 格变 1 格；各战区州修正保持独立 |
| 10a | BYZ | 《西方行省财税与基建协定》 | `ffpa_sync_byz_western_fiscal_v3` | 西方整合 `.30`（3选） × `.31`（3选）国家永久修正 | 4×4 − 1 = **15 个** | 拆分 10a/10b 避免 200+ 组合爆炸，4 格压为 2 格 |
| 10b | BYZ | 《西方行省公民与代议宪章》 | `ffpa_sync_byz_western_civic_v3` | 西方整合 `.32`（3选） × `.33`（4选）国家永久修正 | 4×5 − 1 = **19 个** | 同上 |
| 11 | BYZ | 《东罗马公共体稳态》 | `ffpa_sync_byz_public_polity_intact_v3` | 法统完好 × 福祉完好 × 认同完好 3 个独立健康修正 | 3-bit（**7 个**） | 3 格压为 1 格；由 `ffpa_refresh_byz_public_polity_tier_modifier_v1` 调用 |

**额外非生成单格合并（手写修改 `ffpa_permanent_governance_modifiers.txt` & `effects`）**：
- **TUR《面包与首都》储备 ≥80 档**：移除单独的 `ffpa_tur_capital_supply_expenses_v2` 调用，将其财政维护成本以固定百分比方式直接内嵌进 `ffpa_tur_capital_supply_secure_v1`（`country_government_wages_mult = 0.06`、`country_bureaucracy_mult = -0.03`，已核实 `1.15` 合法），确保《面包与首都》国家层常驻最多仅占 **1 格**；
- **稳态总槽位验证**：改造后 TUR 后期永久国家修正稳定在 **5–6 格**（宪制总纲 + 边疆伟业 + 支柱纲领 + 行政体制 + 本土海峡国策 + 公民协议/首都状态），BYZ 稳定在 **6 格**（政体路线 + 罗马共同体 + 光复伟业 + 西方财税 + 西方公民 + 公共体稳态/军制遗产），较此前 **20–22 / 18 格** 减负超 **70%**！

**调度性能约束**：
- 所有 `ffpa_sync_*_v3` **仅在对应事件选项、阶段完成、tag 变更、以及一次性的 `ffpa_migrate_tur_byz_refinement_v3`（与轻量 `ensure` 缺项补发）中调用**，禁止在月度 pulse 中无条件 remove/add 刷新（除非确实缺失或状态变化，如公共体三支柱变化时才重算）；
- 7-bit 掩码路由使用生成器的二叉树 `if/else`（最大深度仅 7 次 trigger 判定）或分段 `if/else_if`（按 `bit6..bit0` 逐位二分），在 Vic3 脚本引擎中耗时微秒级且零临时变量污染。

---

### R3（Wave 1 · Lane 1C）：BYZ 前中期日志提难、防秒通与公共修正接入

**目标**：消除 BYZ《新罗马再加冕》建国秒通、《复兴新罗马》无代价施工 buff、《罗马人的共同体》纯挂机三大短板，并全面接入 R2 生成的 BYZ 公共成长修正。

1. **《新罗马再加冕》（`je_ffpa_byz_new_rome`）防秒通重做**：
   - **期间持续 Debuff**（`modifiers_while_active = { ffpa_byz_new_rome_consolidation_strain_v3 }`）：
     - `country_bureaucracy_mult = -0.10`、`state_tax_capacity_mult = -0.08`、`country_infamy_decay_mult = -0.15`（体现新生多民族帝国的行政磨合与周边戒备）；
   - **新增 `0–24` 稳态巩固进度条**（`ffpa_byz_new_rome_consolidation_bar_v3`，`default_green = yes`）：
     - 满足既有稳态条件（首都东色雷斯、合法性 ≥ 55、官僚 ≥ 0、未违约、无起义、≥6 核心州接入 ≥ 80% 动乱 < 15% 荒废 < 10%）时每月 **`+1.0`**；不达标每月 `-0.5`；
     - 达标且和平 + 合法性 ≥ 75 时额外加速 **`+0.5/月`**（最快 16 个月完成，杜绝建国次月秒通）；
   - **新增 1 枚主动互动按钮**（`ffpa_byz_new_rome_inspection_button_v3`，「中央特派巡视与行省整顿」）：
     - 冷却 18 个月，耗 12 个月 `ffpa_fiscal_weekly_small_v1` 财政 + `-50` 权威，立即推进巩固进度 **`+4`** 并压降核心区短期动乱影响 `-10%`（12 月）；
   - 完成条件改为 `scripted_bar_progress(ffpa_byz_new_rome_consolidation_bar_v3) >= 24` + 既有稳态条件，完工撤除阵痛并触发 `ffpa_flavor.6`。
2. **《复兴新罗马》（`je_ffpa_byz_restore_new_rome`）施工期国家负担**：
   - 保留东色雷斯的 `ffpa_byz_new_rome_construction_drive` 局部加速；
   - 同步为国家挂载 **`modifiers_while_active = { ffpa_byz_new_rome_works_burden_v3 }`**（`country_bureaucracy_mult = -0.08`、`country_government_wages_mult = 0.08` 或等价 `ffpa_byz_new_rome_works_expenses_v3` 周度 `medium` 财政支出——**推荐直接在 `modifiers_while_active` 中写 `country_bureaucracy_mult = -0.08`、`country_government_wages_mult = 0.10`、`country_authority_add = -50`**，静态单格不依赖动态 GDP 乘数、切 tag/完工自动卸载零泄漏！）。
3. **《罗马人的共同体》（`je_ffpa_byz_rhomaic_commonwealth_v2`）提门槛、加成本与互动按钮**：
   - 保留与高门完全不同的**三轴温和法治融合**定位；
   - 新增 **`modifiers_while_active = { ffpa_byz_commonwealth_admin_cost_v3 }`**（`country_bureaucracy_mult = -0.08`、`country_authority_add = -75`）；
   - 适度抬高三轴达标线（`ffpa_eastern_mediterranean_triggers.txt`）：
     - 行政轴：≥ 7 核心州市场接入由 `0.75` 提至 **`0.80`**，合法性 ≥ **`55`**；
     - 公民轴：5 个周边族群达三级接纳由 `>= 3` 提至 **`>= 4`**；
     - 稳定轴：≥ 7 核心州动乱由 `< 0.18` 收紧至 **`< 0.15`**；
   - 新增 **3 枚对应三轴的温和互动按钮**（新建 `common/scripted_buttons/ffpa_byzantine_commonwealth_buttons.txt`，24 月冷却，仅在对应轴 `< 60` 且未违约时可用）：
     1. 「行政法典与行省公署整编」：12 月 `small` 财政 + `-5%` 官僚 → 行政轴 **`+6`**；
     2. 「行省公民归化与双语教育法案」：12 月 `-75` 权威 + `small` 财政 → 公民轴 **`+6`**；
     3. 「跨地区公共基金与市政协调」：12 月 `small` 财政 → 稳定轴 **`+6`** 与短期动乱影响 `-10%`。
4. **BYZ 公共修正接入**：
   - 7 大战区完成与 `.65` 终局改调 `ffpa_sync_byz_restoration_hegemony_v3`（不再各自独立挂 `ffpa_byz_*_restored_v2` 和 `ffpa_byz_renovatio_imperii_v1`）；
   - 西方整合 `.30–.33` 改调 `ffpa_sync_byz_western_fiscal_v3` 与 `ffpa_sync_byz_western_civic_v3`；
   - 公共体 `ffpa_refresh_byz_public_polity_tier_modifier_v1` 改调 `ffpa_sync_byz_public_polity_intact_v3`。

---

### R4（Wave 2 · Lane 2A）：TUR 边疆收复“一地一案”单弹窗重构 & 三路线分化动员

**目标**：彻底根除图 1 的套模板感，使 TUR 10 条前线的开线动员与收复结算在结构与机制上全面脱离 BYZ。

1. **停用通用三档花钱安置二弹窗（`.170–.179`）**：
   - `ffpa_tur_flavor.61–.68`、`.161–.162` 全部移除 `trigger_event = { id = ffpa_tur_flavor.17X }` 调用，并直接清理 `ffpa_tur_front_<front>_predecessor_tracking_v1` 与 `ffpa_tur_<front>_postwar_target_v2`；
   - `.170–.179` 事件定义、旧 `ffpa_tur_postwar_*` 修正定义保留在文件中作为休眠旧档兼容（绝不删除），在 `ffpa_migrate_tur_byz_refinement_v3` 中清理可能残留的 `ffpa_tur_front_*_settlement_pending_v2`。
2. **三路线差异化开线动员修正（替代原先照搬 BYZ 的单一 `ffpa_tur_frontier_mobilization_v2`）**：
   - 按 `ffpa_tur_state_project_v1`（1/2/3）分别授予 8 年专属动员修正：
     - **高门**（`ffpa_tur_frontier_mobilization_porte_v3`，「帝国行省征召体系」）：`state_conscription_rate_mult = 0.20`、`unit_morale_recovery_mult = 0.12`、`country_authority_add = 100`；
     - **共和国**（`ffpa_tur_frontier_mobilization_republic_v3`，「国民边防动员令」）：`unit_army_defense_mult = 0.08`、`building_training_rate_mult = 0.15`、`country_infamy_generation_mult = -0.10`；
     - **重建总署**（`ffpa_tur_frontier_mobilization_directorate_v3`，「战时后勤与工程兵团」）：`country_military_goods_cost_mult = -0.12`、`building_group_bg_infrastructure_construction_efficiency_add = 0.12`、`unit_army_defense_mult = 0.05`。
3. **10 条前线“一地一案”单弹窗专属机制矩阵（全部使用 2050 现代政经命名，且内置新附州 10 年整合扶持）**：
   - 每个事件（`.61–.68`、`.161–.162`）直接提供 **2–3 个该地区专属选项**（对于高门/总署共享的鲁米利亚、黎凡特、美索不达米亚 3 条前线，可设 2 个通用地缘选项 + 1 个路线专属第三选项，或按路线分化具体联动效果！）：

| 事件 ID | 前线 | 专属选项 A（重整合 / 中央 / 工程投入型） | 专属选项 B（地方协商 / 商贸自治 / 外交减压型） | 跨系统钩子 & 故土衔接 |
|---|---|---|---|---|
| `.61` | 西部国民誓约（共和国） | **「色雷斯边防与实业整固」**：新附州 10 年强整合/基建/防御，中枢 `+5`，短期小额预算 | **「色雷斯跨国睦邻边界条约」**：5 年恶名衰减 `+35%` + 巴尔干周边国家关系 `+20` + 外交影响力 `+12%`，中枢 `-3` | 选项 B 直接助力《两海与近东和平协约》巴尔干方向 |
| `.62` | 摩苏尔问题（共和国） | **「摩苏尔能源国营直辖区」**：新附州 10 年强整合 + 油矿/铁路吞吐，中枢 `+5`，短期官僚 `-5%` | **「摩苏尔能源特区与地方协定」**：新附州 10 年降动乱/移民/温和整合 + 库尔德接纳稳态 + 恶名衰减 `+30%`，中枢 `-4` | 能源/财税联动 |
| `.63` | 鲁米利亚（高门/总署） | **「巴尔干铁路与中央直辖行省」**：新附州 10 年强整合 `+40%` + 基建/征兵，短期官僚 `-6%` + 预算 `small`，中枢 `+7` | **「巴尔干联合省议会协定」**：新附州 10 年降激进 `-35%` / 温和整合 `+25%` + 恶名衰减 `+30%`，中枢 `-5` | **高门选 B**：若共同体未完成，共识 **`+12`** 且守旧阻力 **`-10`**；若已完成，给 `STATE_MACEDONIA`、`STATE_BULGARIA` 补挂 `ffpa_ottoman` 故土 |
| `.64` | 爱琴海与塞浦路斯（高门） | **「东地中海海峡纵深军港网」**：新附州 10 年海军/海防 + 强整合，短期预算 `small`，中枢 `+6` | **「爱琴海自由岛埠航运协定」**：新附州 10 年贸易/港口/温和整合 + 恶名衰减 `+30%`，中枢 `-4` | 若共同体已完成，给 `STATE_ATTICA`、`STATE_CYPRUS` 补挂 `ffpa_ottoman` 故土 |
| `.65` | 黎凡特（高门/总署） | **高门：「大马士革跨社群省政署」** / **总署：「东地中海陆海转运枢轴」**：新附州 10 年强整合 `+40%` + 行政/基建投入（官僚 `-6%`），中枢 `+6` | **「阿勒颇—贝鲁特自由贸易港」**：新附州 10 年贸易/移民/降激进 `-35%` + 短期征税能力 `-4%`（5 年）换恶名衰减 `+30%`，中枢 `-5` | **高门选 A/B 均推进共同体**（A：共识 `+15`；B：共识 `+10` 且守旧阻力 **`-12`**）；若已完成，给 `STATE_SYRIA`、`STATE_LEBANON` 补挂故土 |
| `.66` | 美索不达米亚（高门/总署） | **「两河能源与水利直管总局」**：新附州 10 年强整合 + 油田/水利产出，短期 `small` 预算 + 官僚 `-6%`，中枢 `+6` | **「巴格达—巴士拉商埠与地方协理」**：新附州 10 年农业/贸易/降动乱 + 恶名衰减 `+30%`，中枢 `-5` | 总署选 A 额外强化两河油气/建造协同；若共同体已完成，给 `STATE_BAGHDAD`、`STATE_MOSUL` 补挂故土 |
| `.67` | 埃及（高门） | **「尼罗河粮仓直供首都协定」**：**直接向《面包与首都》储备 `+25`** + 永久标志 `ffpa_tur_egypt_grain_corridor_v3`（首都补给月度入库 `+1`），代价为埃及 10 年短期税负让利（新州税能 `-8%`）与整合 `+30%`，中枢 `+4` | **「苏伊士特别港务区与自治协定」**：新附州 10 年大额港口贸易/移民/降激进 `-35%` + 恶名衰减 `+35%`，中枢 `-6` | 选项 A 深度打通《面包与首都》；若共同体已完成，给 `STATE_LOWER_EGYPT` 补挂故土 |
| `.68` | 伊弗里基亚（高门） | **「西地中海前进舰队基地」**：新附州 10 年海军/船厂/强整合，短期预算 `small`，中枢 `+5` | **「北非海运商站自治协定」**：低成本、新附州 10 年贸易/降激进 + 恶名衰减 `+35%`，中枢 `-5` | 若共同体已完成，给 `STATE_TUNISIA`、`STATE_TRIPOLI` 补挂故土 |
| `.161` | 高加索能源走廊（总署） | **「巴库—特拉布宗国家管线总署」**：新附州 10 年强整合 + 高油气/重工吞吐，短期 `small` 财政 + 官僚 `-6%`，中枢 `+6` | **「外高加索多族群联合开发区」**：新附州 10 年资质/温和整合/降激进 `-35%` + 恶名衰减 `+25%`，中枢 `-4` | 选 A 与总署《欧亚大陆陆桥》及能源公司形成叙事与产能协同 |
| `.162` | 汉志与红海护卫（高门） | **「红海铁路与港务直辖干线」**：新附州 10 年强整合 + 港口/基建，短期官僚 `-5%`，中枢 `+6` | **「汉志圣城公共保障与公益基金」**：短期 `small` 财政（5 年）换 10 年高威望/权威/虔信者赞同 + 新附州降动乱 + 共同体共识 **`+12`** / 阻力 **`-12`**，中枢 `-4` | 若共同体已完成，给 `STATE_HEDJAZ` 补挂故土 |

4. **公共修正接入**：每条前线完成效果 `ffpa_complete_tur_front_<front>_v1` 改为调用 `ffpa_sync_tur_frontier_hegemony_v3`（不再独立挂载 `ffpa_tur_front_<front>_country_v2`），永久州修正 `ffpa_tur_front_<front>_state_v2` 保持不变。

---

### R5（Wave 2 · Lane 2B）：TUR《新奥斯曼共同体整合》彻底重构

**目标**：彻底与 BYZ《罗马人的共同体》脱钩，打造带持续阵痛、跨区实证、无损减压与多因子回落平衡的高门专属高难度核心机制，并按放宽口径落地 `ffpa_ottoman` 文化。

1. **重命名与双进度条架构**（保留 JE 技术 ID `je_ffpa_tur_ottoman_commonwealth` 保存档兼容，显示名升级为**《新奥斯曼共同体整合》 / *New Ottoman Commonwealth Integration***）：
   - **移除旧 3 条绿条**（旧条定义保留或标记废弃但不再挂在 JE 上，同步更新 `check_cmf_presentation.py` 的 `bar_modes`）；
   - **挂载 2 条全新专属进度条**：
     1. **主绿条：`ffpa_tur_commonwealth_consensus_bar_v3`**（**「帝国公民共识」**，`0–100`，`default_green = yes`）：
        - 镜像变量 `ffpa_tur_commonwealth_consensus_v3`（`0..100`）；
        - **基础月度变动**（拒绝无脑挂机秒过！）：同时满足【君主立宪/君主制 + 文化排斥或多元文化 + 信仰自由或政教分离 + 合法性 ≥ 60 + 官僚 ≥ 0 + 无起义】时，基础仅 **`+0.5/月`**；若同时满足【和平 + 至少 4 个周边族群达三级接纳 + 核心 6 州动乱 < 12%】，额外 **`+0.5/月`**（纯挂机最高 `+1.0/月`，需 8 年以上，真正主力推进来自 4 枚互动按钮、3 场高门专属事件与前线联动！）；若核心前提缺失，每月 **`-0.5`**。
     2. **警告红条：`ffpa_tur_commonwealth_backlash_bar_v3`**（**「守旧抵制与整合阻力」**，`0–100`，`default_bad = yes`，`is_inverted = yes`，注意命名严禁含 `_crisis_bar`！）：
        - 镜像变量 `ffpa_tur_commonwealth_backlash_v3`（`0..100`）；
        - **多因子自然月度回落（保障健康治国可安全消化阻力！）**：
          - 增长项：推行 `law_multicultural` 或 `law_total_separation` 时若地主或虔信者处于不满（赞同 `< 0`），每月 `+0.75`；政府合法性 `< 45` 时每月 `+1.0`；存在激进度 ≥ 50 的保守/分离政治运动时每月 `+0.75`；
          - **自然安全回落项**：
            - 和平且无起义性运动：基础 **`-1.0/月`**；
            - 政府合法性 ≥ 75：额外 **`-0.5/月`**；
            - 核心区 ≥ 6 州动乱 `< 10%`：额外 **`-0.5/月`**；
            - 保守派主要集团（地主或虔信者）非愤怒（赞同 ≥ 0）或警察/内政机构（`institution_police` / `institution_home_affairs`）等级 ≥ 3：额外 **`-0.5/月`**；
            - *(健康治理下净自然回落可达 **`-2.0 ~ -2.5/月`**，点一次 `+12` 阻力的按钮约 5–6 个月自动消化归零！)*
        - **阻力分档反馈（通过顶栏 CMF 图标或动态修正体现）**：
          - `0–34`：阻力受控（无额外惩罚）；
          - `35–69`：中度阻力（`ffpa_tur_commonwealth_backlash_mid_v3`：官僚 `-5%`、合法性 `-4`、地主/虔信者 `-1`）；
          - `70–99`：高压警戒（`ffpa_tur_commonwealth_backlash_high_v3`：官僚 `-12%`、合法性 `-8`、地主/虔信者 `-3`、政治运动激进 `+15%`，同时解锁减压按钮的应急双倍压制模式）；
          - **`= 100`（可挫败不毁档事件 `ffpa_tur_flavor.180`：《保守派政潮反扑》）**：倒扣共识 **`-25`**（底限 0）、施加 5 年 `ffpa_tur_commonwealth_setback_v3`（合法性 `-5`、立法速度 `-10%`、权威 `-75`）、阻力回落至 **`40`** 后可继续攻坚。
2. **期间持续 Debuff**（`modifiers_while_active = { ffpa_tur_commonwealth_transition_strain_v3 }`）：
   - `country_bureaucracy_mult = -0.10`、`interest_group_ig_landowners_approval_add = -2`、`interest_group_ig_devout_approval_add = -2`（体现跨族群制度转型期的既得利益摩擦，完工立即撤销）。
3. **4 枚 2050 现代政经互动按钮**（新建 `common/scripted_buttons/ffpa_turkish_commonwealth_buttons.txt`，均遵守 `冷却 > 持续`）：
   - **① 「召开跨族群社区代表大会」**（冷却 24 月）：条件 `bureaucracy >= 0`、`in_default = no` → 12 月 `small` 财政 + `-75` 权威，共识 **`+12`**、阻力 **`+12`**；
   - **② 「推行统一公民兵役制」**（冷却 30 月）：条件非农民征召、`in_default = no` → 12 月军方/地主 `-2` + 训练率 `-10%`，共识 **`+15`**、阻力 **`+15`**；
   - **③ 「扩建多语公共教育与行政网」**（冷却 24 月）：条件全国大学 ≥ 8 且 `institution_schools` ≥ 2 级、`in_default = no` → 12 月 `small` 财政 + `-6%` 官僚，共识 **`+12`**、阻力 **`+8`**；
   - **④ 「社会协商与公共缓冲」（无损安全减压阀，不扣任何共识！）**（冷却 18 月）：条件阻力 `> 0`、`in_default = no` →
     - 常规态（阻力 `< 70`）：12 月 `small` 财政 + `-75` 权威 → 阻力 **`-25`**（**不扣共识**）；
     - 高危应急态（阻力 `>= 70`）：12 月 `medium` 财政 + `-125` 权威 → 阻力 **`-40`**（**同样不扣共识**，且立即拉离爆表红线）。
4. **跨区多民族硬实证完成门槛**（`je_ffpa_tur_ottoman_commonwealth` 完成 `outcome`）：
   - 共识条达到 **`100`**；
   - 守旧阻力 `< 70`（不能在崩溃边缘草率结案）；
   - 包容法律达标（`cultural_exclusion`/`multicultural` + `freedom_of_conscience`/`total_separation`）+ 至少 **4/5** 周边族群达三级接纳；
   - **跨区版图硬实证**（必须走出安纳托利亚！）：**已完成至少 1 条外围帝国前线**（`rumelia` / `aegean_cyprus` / `levant` / `mesopotamia` / `egypt` / `ifriqiya` / `hejaz_red_sea` 任一满足 `ffpa_tur_front_prereq_*_satisfied_v2`）**OR 当前完整持有并已整合 ≥ 3 个非安纳托利亚前线目标州且动乱 `< 15%`**。
5. **重写 3 场高门专属中段冲突事件（`ffpa_flavor.13` / `.14` / `.15`）**：
   - 触发节点改为共识达 `25 / 55 / 80`（6 月冷却，设 `immediate` 防重入锁）；
   - **彻底弃用 BYZ 共享的 `ffpa_imperial_*` 6 个静态修正**，改用 6 个高门专属 2050 现代政经 6 年修正（`ffpa_tur_cw_event_*_v3`）：
     - `.13`《官方语言与多语政务法》：强推多语平权（共识 `+10`、阻力 `+10`、6 年资质/同化/教育加成） vs 渐进双语试点（共识 `+6`、阻力 **`-10`**、6 年官僚/稳态加成）；
     - `.14`《行省公共基金与自治权限》：跨社群地方议会共管（共识 `+12`、阻力 `+8`、6 年移民/动乱压降） vs 中央财政审计协调（共识 `+6`、阻力 **`-12`**、6 年税能/基建加成）；
     - `.15`《现代联合军官团与兵役平权》：彻底打破族群编组壁垒（共识 `+12`、阻力 `+12`、6 年陆军士气/训练加成） vs 地区防卫旅渐进混编（共识 `+6`、阻力 **`-12`**、6 年稳定/军费减免）。
6. **`ffpa_flavor.3` 完成落地（按 Q14 放宽范围！）**：
   - 保留 `add_primary_culture = cu:ffpa_ottoman`、`ffpa_ottoman_civic_compact`（独立 1 格）、高门利益集团身份与知识分子立宪转向；
   - **新增放宽口径故土与人口转化落地**：遍历本国所有满足 `is_incorporated = yes` 且属于【**安纳托利亚 11 个本土核心州** OR **全部外围帝国前线目标州且 `turmoil < 0.25`**】的完整持有州：
     - `state_region = { if = { limit = { NOT = { is_homeland = cu:ffpa_ottoman } } add_homeland = cu:ffpa_ottoman } }`
     - 对该州内 `pop_acceptance >= acceptance_status_3` 且非 `cu:ffpa_ottoman` 的人口执行 `change_pop_culture = { target = cu:ffpa_ottoman value = 0.20 }`；
   - 清除所有共同体运行时阻力修正与变量。

---

### R6（Wave 2 · Lane 2C）：TUR《六矢纲领》硬核重做、前期/陆桥/建国提难与总迁移入口

**目标**：根治 Firefall 2050 开局《六矢纲领》秒通与零互动问题，全面为 TUR 前中期日志注入“主动承担阵痛 → 博弈攻坚 → 公共成长回报”的策略张力，并完成全线公共成长修正接入与 v3 幂等迁移。

#### 2.6.1 TUR《六矢纲领》（`je_ffpa_tur_republic_modernization_v2`）硬核重做

1. **彻底废除自动秒通**：
   - 删除 `ffpa_tur_monthly_modernization_v2` 中“满足 `*_ready_v2` 直接把 `months = 12` 秒通”的分支！**全部 6 矢必须由玩家点击对应按钮手动启动，且每矢基础施工周期延长至 `18` 个月**（`in_default = yes` 或前提法律失效时暂停推进）。
2. **并发上限 = 最多同时施工 2 项**：
   - 新增辅助 `script_value` `ffpa_tur_modernization_active_count_v3`（统计当前处于 `*_active_v2` 的改革数，范围 `0..2`）；
   - 6 枚启动按钮统一增加可见前置 `custom_tooltip` 限制 `ffpa_tur_modernization_active_count_v3 < 2`；
   - 玩家可在“稳扎稳打单线推（约 9 年，仅扛 1 套阵痛）”与“双线强推（约 4.5 年，同时叠加 2 套高烈度阵痛）”之间做真实战略权衡。
3. **2050 适配高门槛（严防开局白嫖，取消软/硬双套门槛，合并为一套真实启动门槛）**：
   - **世俗民法**（`civil_code`）：`has_law_or_variant = law_type:law_total_separation`（不再接受低档信仰自由）+ 全国大学总等级 ≥ **15** + `bureaucracy >= 0`；
   - **国民扫盲**（`literacy`）：`literacy_rate >= 0.65` + 公/私立学校 + `institution_investment_level = { institution = institution_schools value >= 3 }` + ≥ 6 核心州拥有大学或行政楼；
   - **妇女平权**（`equality`）：`law_womens_suffrage` 或 `law_women_in_the_workplace` + `law_worker_protections` 或 `law_regulatory_bodies` + `OR = { institution_investment_level = { institution = institution_workplace_safety value >= 2 } institution_investment_level = { institution = institution_social_security value >= 2 } }`；
   - **文官国防**（`defense`）：`law_professional_army` 或 `law_mass_conscription` + (`army_size >= 100` OR `ffpa_tur_arms_industry_levels_v2 >= 20`)；
   - **自主财税**（`tax`）：`law_proportional_taxation` 或 `law_graduated_taxation` + `gold_reserves > 0` + `ffpa_tur_tax_waste_fraction_v2 < 0.10` + `bureaucracy >= 150`；
   - **共和宪政**（`republicanism`）：`law_parliamentary_republic` 或 `law_presidential_republic` + (`law_census_voting` / `law_universal_suffrage` / `law_labour_suffrage`，明确排除寡头/土地/财阀选举！) + `government_legitimacy >= 70`。
4. **日志基础摩擦 + 6 套单矢施工期专属阵痛 + 6 场中段改革冲突事件（`ffpa_tur_flavor.181–.186`）**：
   - `modifiers_while_active = { ffpa_tur_modernization_active_v2 }` 调整为温和底座（`country_bureaucracy_mult = -0.06`），删除旧 `ffpa_tur_reform_momentum_v2`（避免抵消阵痛且多占格）；
   - 点击任意一矢按钮即挂上该矢对应的施工期持续阵痛修正（由月度脉冲维护，完工或日志失效自动卸载）：
     - 世俗民法（`ffpa_tur_reform_civil_code_strain_v3`）：官僚 `-8%`、虔信者赞同 `-5`、政治运动激进 `+15%`；
     - 国民扫盲（`ffpa_tur_reform_literacy_strain_v3`）：`country_government_wages_mult = 0.10`、官僚 `-6%`；
     - 妇女平权（`ffpa_tur_reform_equality_strain_v3`）：地主赞同 `-5`、权威 `-100`；
     - 文官国防（`ffpa_tur_reform_defense_strain_v3`）：军方赞同 `-5`、训练率 `-15%`；
     - 自主财税（`ffpa_tur_reform_tax_strain_v3`）：税能 `-8%`、实业家与地主赞同各 `-3`；
     - 共和宪政（`ffpa_tur_reform_republicanism_strain_v3`）：权威 `-100`、合法性 `-10`。
   - **6 场中段冲突事件**（每矢施工进度 `months >= 8` 时各触发一次，设 `*_mid_fired_v3` 防重入）：
     - `ffpa_tur_flavor.181`（世俗法典听证僵局）、`.182`（乡村学区预算超支）、`.183`（职场平权法案劳资拉锯）、`.184`（国防部文官审计风波）、`.185`（现代税籍清算抗税潮）、`.186`（大国民议会选区重划之争）；
     - 每场提供 2 选 1 博弈：**强硬推进**（承担 24 月短期激进/成本代价，施工进度直接 `+4` 月并给小额现代派忠诚） vs **议会缓冲妥协**（减轻当下阵痛压力，但进度 `-2` 月或短期效率小降）。
   - **完工加码并入公共修正**：每矢完工立刻撤除对应 `*_strain_v3`，并在 `ffpa_tur_flavor.110–.114/.127` 中将较旧版适度强化约 `+15%–25%` 的实质奖励统一通过 **`ffpa_sync_tur_six_arrows_codex_v3`** 写入唯一的《六矢现代法典》公共成长修正；完成 6/6 时 `.130` 不再发 20 年 `ffpa_tur_modernization_legacy_v2`，改由 `ffpa_sync_tur_six_arrows_codex_v3` 直接点亮满编完成态额外加成（合法性 `+5`、官僚 `+8%`、教育 `+5%`）！

#### 2.6.2 TUR 其他前中期与支柱日志提难与期间 Debuff

1. **《重建安纳托利亚》（`je_ffpa_tur_rebuild_anatolia`）**：
   - 新增 `modifiers_while_active = { ffpa_tur_anatolia_postwar_disorder_v3 }`（「战后高原行政失序」：官僚 `-10%`、征税能力 `-8%`、动乱影响 `+15%`）；
   - GDP 增长目标由 `+15%` 统一抬升至 **`+20%`**（与 GRE 对齐；同步更新 `ffpa_tur_rebuild_anatolia_target`、`ffpa_tur_rebuild_anatolia_progress` 及 `ffpa_flavor.10` 中段触发点为 `+12%`）；
   - 新增 **2 枚前期互动按钮**（新建或并入 `ffpa_turkish_route_pillar_buttons.txt`，24 月冷却）：
     - 「干线紧急抢修令」：12 月 `small` 财政支出 → 12 月基建建造效率 `+15%`、全州市场接入/基建助力；
     - 「省政临时整编令」：12 月 `-100` 权威 → 12 月动乱影响 `-20%`、官僚 `+6%`；
   - 完成后撤销失序 debuff 进入 `ffpa_flavor.2` 三线抉择。
2. **TUR 三线建国日志**（`je_ffpa_tur_charter_of_the_porte`、`je_ffpa_tur_second_foundation_of_ankara`、`je_ffpa_tur_reconstruction_directorate`）：
   - 强化现有 `modifiers_while_active` 制宪阵痛：高门 `-8%` 官僚 + `-50` 权威；共和国 `-150` 权威 + `-5%` 官僚；总署 `-8%` 官僚 + `country_government_wages_mult = 0.05`（保留原有微幅主题加成）；
   - 将共和国与总署的验收识字率门槛从 `0.25` 抬升至适配 2050 的 **`0.50`**；
   - 3 场辩论（`.10–.12`/`.20–.22`/`.30–.32`）与终局（`.13`/`.23`/`.33`）全部改调对应路线的 `ffpa_sync_tur_*_constitution_v3` 写入唯一《建国宪制总纲》公共修正（同时吸收 `ffpa_tur_federal_reunion_v2`）。
3. **《两洲之门》（`je_ffpa_tur_gate_of_two_continents`）**：
   - 保留东色雷斯的 `ffpa_tur_straits_construction_drive`；
   - 同步为国家挂载 **`modifiers_while_active = { ffpa_tur_straits_works_burden_v3 }`**（`country_bureaucracy_mult = -0.06`、`country_government_wages_mult = 0.06`），完工自动撤销。
4. **总署《欧亚大陆陆桥总纲》（`je_ffpa_tur_directorate_landbridge_v2`）**：
   - 4 个阶段按钮由“0 成本一键领奖”全面改为 **12 个月工程施工期**（与《六矢纲领》同套状态机：`*_stageN_active_v3` + `*_stageN_months_v3` 逐月累加至 12，`in_default = yes` 暂停，串行推进）；
   - 施工期间自动挂载阶段工程负担 `ffpa_tur_landbridge_stage_works_v3`（`country_bureaucracy_mult = -0.08`、`country_government_wages_mult = 0.08`）；
   - 新增 **2 场总署工程瓶颈事件**：阶段 2 施工满 6 月触发 **`ffpa_tur_flavor.187`**（《海峡与两河物流调度听证》），阶段 3 施工满 6 月触发 **`ffpa_tur_flavor.188`**（《跨国能源标准与设备供应链攻坚》），各提供“加大预算保工期 vs 调整标准控成本”二选一；
   - 每阶段完工撤除施工负担、解锁对应公司并调用 **`ffpa_sync_tur_landbridge_master_v3`** 线性进阶升级唯一公共修正；阶段 4 完成触发 `.129` 终局超事件时直接将公司上限/吞吐与原 20 年 `landbridge_legacy_v2` 精华整合进满级《欧亚大陆陆桥总纲》，不再多发重复修正！
5. **其余 TUR 公共修正接入**：
   - `ffpa_tur_flavor.40` & `.41` 改调 `ffpa_sync_tur_anatolia_straits_policy_v3`；
   - 《中枢与行省》阶段 1/2/3 与 `.145` 改调 `ffpa_sync_tur_center_administration_v3`；
   - 《面包与首都》`ffpa_tur_refresh_capital_country_tiers_v2` 移除独立 `ffpa_tur_capital_supply_expenses_v2` 调用，统一由内嵌维护费的 `ffpa_tur_capital_supply_secure_v1` 占单格；
   - 共和国《两海与近东和平协约》完成（`.131`）不再额外发 20 年 `ffpa_tur_pact_legacy_v2`，改由 `ffpa_sync_tur_frontier_hegemony_v3` 吸收其精华词条。

#### 2.6.3 Sync Gate 2：共享接缝统一合流

在 Wave 2 三路完成后，集中合流以下共享文件（确保零冲突、零残框）：
- `common/scripted_progress_bars/ffpa_eastern_mediterranean_progress_bars.txt`：合入 R3 `ffpa_byz_new_rome_consolidation_bar_v3` 与 R5 `ffpa_tur_commonwealth_consensus_bar_v3`、`ffpa_tur_commonwealth_backlash_bar_v3`；
- `common/script_values/ffpa_journal_forecasts.txt` & `common/scripted_guis/ffpa_journal_forecasts.txt` & `localization/*/ffpa_journal_forecasts_l_*.yml`：补齐上述 3 条新进度条的逐行预测悬浮（含反扑条的自然回落/增长逐行明细，让玩家一眼看清每月为何涨/为何降！）；
- `gui/ffpa_eastern_mediterranean_cmf.gui` & `gui/ffpa_turkish_route_pillars.gui`：更新《新奥斯曼共同体整合》顶栏图标（挂载期间阻力分档与挫败修正）、更新《六矢纲领》与《欧亚大陆陆桥》阶段格显示当前正在施工的月数（`X/18月`、`X/12月`）；
- `common/on_actions/ffpa_eastern_mediterranean_on_actions.txt` & `ensure` 入口：统一挂载幂等迁移 `ffpa_migrate_tur_byz_refinement_v3`（详见 §4）。

---

### R7（Wave 3 · Stage 3A）：全仓东地中海 2050 架空未来近现代政经语境排查与去古风清扫

**目标**：全面落实用户要求（“游戏 mod 背景毕竟还是架空未来，可以换成通用一些的表述，包括其他地方也要考虑到这一点”），对全仓东地中海所有中英文双语本地化文件执行一次彻底的去古风清扫。

#### 2.7.1 代码库实测既有古风命中清单（必查热点）

经全仓扫描，当前东地中海简中本地化存在以下明确过偏十九世纪历史古风的高频词：

| 过旧古风词 | 当前命中文件与频次 | 推荐 2050 近未来现代通用替代词 | 处理分级 |
|---|---|---|---|
| `维拉耶特` | `ffpa_turkish_flavor` (1) | `行省` / `大区行省` | **L1 必清** |
| `瓦克夫` | `ffpa_journal_ui` (1), `ffpa_turkish_flavor` (1) | `宗教公益基金` / `公共慈善资产` | **L1 必清** |
| `坦志麦特` | `ffpa_l` (3) | `新宪政改革` / `现代行政改革` | **L1 必清** |
| `米勒特` | （任何新增/残留） | `跨族群社群` / `地方社群自治体系` | **L1 必清** |
| `钦差` / `御前` | `ffpa_l` (12), `ffpa_turkish_flavor` (2) | `中央特派员` / `帝国最高国务会议` / `最高国防与外交委员会` | **L1 必清** |
| `化武功为文治` | `ffpa_l` (1) | `战后行省整编与善后方案` | **L1 必清** |
| `帕夏` | `ffpa_permanent_governance` (1) | `行省长官` / `高级专员` | **L1 必清** |
| `赫迪夫` / `诏书` / `奏报` / `廷议` / `皇室巡幸` | 新增严禁 + 排查既有 | `行省自治政府` / `国务令` / `行省简报` / `国务会议` / `中央巡视` | **L1 必清** |
| `朝觐`（作税/善款名） | `ffpa_turkish_flavor` (7) | 涉及汉志日常行政与财政条款时改为 `宗教文化保障` / `圣城公共服务`（仅保留极少必要地名/人文语境） | **L2 语境降古** |
| `枢密院` | `ffpa_l` (15), `ffpa_permanent_governance` (2) | `国务委员会` / `帝国枢要院` → 统一降古为 `最高国务会议` / `帝国国务委员会` | **L2 语境降古** |
| `地契` / `簿册` / `田产清丈` | `ffpa_l` (4), `ffpa_permanent_governance` (2), `ffpa_eastern_mediterranean_cmf` (3), `ffpa_journal_forecasts` (2) | `土地产权登记` / `国家行政与税籍体系` / `不动产与土地核查` | **L2 语境降古** |
| `总督府` / `皇室` / `苏丹` | `ffpa_l` (14) | 仅在确为君主制/高门语境下节制保留 `王室` / `帝国元首`；泛行政岗位改为 `行省专员署` / `大区行政总署`；非君主兼容文案严禁假设存在“苏丹/皇室” | **L2 语境降古** |
| `权门` / `军役户` / `紫袍与牧首座` / `高门` | 高频结构锚点（BYZ 既有核心日志名 `军役户与权门`、高门路线名） | **L3 谨慎保留核心辨识锚点**：`高门`（作为立宪帝国路线简称可留）、BYZ 路线名与常驻日志标题若保留古典风味锚点，须确保**正文、按钮与事件选项说明全部用现代国防/地方财阀与军政寡头/现代军制语言诠释**（例如将“权门”在正文说明里对应为“地方军政寡头与既得利益集团”，避免通篇文言腔） | **L3 锚点可控** |

#### 2.7.2 执行步骤

1. 使用脚本全量扫描 `localization/simp_chinese/` 与 `localization/english/` 下所有东地中海文件（`ffpa_l_*`、`ffpa_turkish_flavor_l_*`、`ffpa_turkish_route_pillars_l_*`、`ffpa_permanent_governance_l_*`、`ffpa_eastern_mediterranean_cmf_l_*`、`ffpa_journal_ui_l_*`、`ffpa_journal_forecasts_l_*`、`ffpa_consolidated_modifiers_gen_l_*`），输出全部 L1/L2 命中行清单；
2. 逐条按上表做自然流畅的 2050 近未来现代书面语改写，**英文版同步去古风**（如替换 `vilayet`、`waqf`、`Tanzimat`、`millet`、`Imperial Presence`、`Khedive`、`Pasha`、`firman`、`Privy Council` 等为 `provincial`、`public endowment`、`constitutional reform`、`community council`、`State Council`、`Governor-General` / `Regional Commissioner`）；
3. 将 L1 禁词表固化进 `tests/check_tur_byz_refinement_v3.py`，永久防回流。

---

### R8（Wave 3 · Stage 3B）：测试套件同步升级、新增回归脚本与文档更新

1. **更新既有回归测试**：
   - `tests/check_cmf_presentation.py`：更新 `bar_modes` 与 `native_journals`（新增 `ffpa_tur_commonwealth_consensus_bar_v3`、`ffpa_tur_commonwealth_backlash_bar_v3`、`ffpa_byz_new_rome_consolidation_bar_v3`，注销旧 3 条 TUR 共同体条），确认 `*_growth_bar` 与 `|D` 兼容；
   - `tests/check_tur_overhaul_v2.py`：同步更新对 TUR 共同体、前线单弹窗、六矢禁秒通、陆桥施工期、公共成长修正的断言；
   - `tests/check_byz_overhaul_v2.py` & `tests/check_eastern_accessibility.py`：同步更新对《新罗马再加冕》0–24 巩固条、《罗马人的共同体》新门槛与按钮、BYZ 公共成长修正的断言；
   - `tests/check_fiscal_costs.py`：核验所有新增/修改按钮与事件财政成本脚本值合法且 `冷却 > 持续`。
2. **新增专项回归脚本 `tests/check_tur_byz_refinement_v3.py`**，覆盖以下自动化断言：
   - 生成器一致性：`tools/generate_consolidated_modifiers.py --check` 通过；所有生成修正的词条类型均存在于本地 Victoria 3 `1.15` `modifier_type_definitions` 中；
   - 公共修正槽位压缩验证：模拟完整高门/共和国/总署与完整 BYZ 通关，断言稳态永久国家修正总数 **TUR ≤ 7、BYZ ≤ 7**，且 `ffpa_tur_capital_supply_expenses_v2` 与 3 个 20 年冗余遗产均不再挂载；
   - 文化验证：`ffpa_ottoman` 精确包含 `tradition_rumelian`、`arab_cultural_sphere`、`tradition_persianate` 与 `{ coffee tobacco }`，且 `ffpa_flavor.3` 包含宽口径 `add_homeland` 与 `change_pop_culture`；
   - 前线去模板验证：`.61–.68/.161–.162` 零引用 `.170–.179`、零复用通用 `ffpa_tur_frontier_settlement_{1..6}_v2_option`，三路线开线动员分别使用 3 个独立 `_v3` 修正；
   - 共同体平衡模拟：验证 `ffpa_tur_commonwealth_backlash_bar_v3` 在和平/高合法性/低动乱下净月度变化 ≤ `-2.0`，且「社会协商与公共缓冲」按钮绝不扣减 `ffpa_tur_commonwealth_consensus_v3`；验证跨区实证门控生效；
   - 六矢硬核验证：模拟 2050 开局法律下月度脉冲不会自动秒通任何一矢；并发数达到 2 时第 3 枚按钮 `possible` 返回 false；全部 6 矢施工期阵痛在完工与取消路径下均能正确清理；
   - UI 与格式化验证：5 条目标日志无冗余 `status_desc`；GDP 与大额金额键均含 `|D` 且零残留 `完成.*ffpa_.*_growth` 错误标签；
   - 2050 去古风黑名单验证：东地中海全量双语本地化对 L1 必清词命中数为 **0**；
   - 同版读档幂等迁移验证：连跑两次 `ffpa_migrate_tur_byz_refinement_v3` 结果完全一致，旧版零散修正全部清空并准确换挂新公共修正。
3. **文档同步更新**：
   - 更新 `docs/development/eastern-mediterranean.md`（登记新生成器、生成文件、`ffpa_ottoman` 3 传统、新共同体/六矢/前线/BYZ 机制与新存档 API）；
   - 更新 `docs/journal-regression.md`（更新新挂载横幅、新进度条与回归样本清单）。

---

## 3. 新增标识符与技术命名空间分配表（零冲突校验）

### 3.1 新增事件 ID 分配表（已核验当前最大 ID：`ffpa_tur_flavor.179`、`ffpa_flavor.106`）

| 事件 ID | 归属模块 | 触发场景与用途 | 窗口类型 |
|---|---|---|---|
| `ffpa_tur_flavor.180` | R5 新奥斯曼共同体 | 《保守派政潮反扑》（守旧阻力达到 `100` 时触发：共识 `-25`、5 年阻力惩罚、阻力重置至 `40`） | 原版默认窗 |
| `ffpa_tur_flavor.181` | R6 六矢纲领 | 世俗民法施工中段冲突事件（第 8 月触发） | 原版默认窗 |
| `ffpa_tur_flavor.182` | R6 六矢纲领 | 国民扫盲施工中段冲突事件（第 8 月触发） | 原版默认窗 |
| `ffpa_tur_flavor.183` | R6 六矢纲领 | 妇女平权施工中段冲突事件（第 8 月触发） | 原版默认窗 |
| `ffpa_tur_flavor.184` | R6 六矢纲领 | 文官国防施工中段冲突事件（第 8 月触发） | 原版默认窗 |
| `ffpa_tur_flavor.185` | R6 六矢纲领 | 自主财税施工中段冲突事件（第 8 月触发） | 原版默认窗 |
| `ffpa_tur_flavor.186` | R6 六矢纲领 | 共和宪政施工中段冲突事件（第 8 月触发） | 原版默认窗 |
| `ffpa_tur_flavor.187` | R6 欧亚大陆陆桥 | 阶段 2 施工中段工程听证事件（第 6 月触发） | 原版默认窗 |
| `ffpa_tur_flavor.188` | R6 欧亚大陆陆桥 | 阶段 3 施工中段能源标准与供应链事件（第 6 月触发） | 原版默认窗 |

*(注：TUR 10 条前线完成事件复用既有 `.61–.68/.161–.162`，高门共同体 3 场中段事件复用既有 `ffpa_flavor.13–.15`；本次不新增超事件或宽屏事件，全仓特殊窗计数不变。)*

### 3.2 新增进度条与按钮清单

| 类型 | 技术 ID | 挂载日志 | 样式 / 冷却规格 |
|---|---|---|---|
| 进度条 | `ffpa_tur_commonwealth_consensus_bar_v3` | `je_ffpa_tur_ottoman_commonwealth` | `default_green = yes`，`0–100` |
| 进度条 | `ffpa_tur_commonwealth_backlash_bar_v3` | `je_ffpa_tur_ottoman_commonwealth` | `default_bad = yes` + `is_inverted = yes`，`0–100` |
| 进度条 | `ffpa_byz_new_rome_consolidation_bar_v3` | `je_ffpa_byz_new_rome` | `default_green = yes`，`0–24` |
| 按钮（4） | `ffpa_tur_cw_{community_congress,civic_service,multilingual_schools,social_buffer}_button_v3` | `je_ffpa_tur_ottoman_commonwealth` | 冷却 `24 / 30 / 24 / 18` 月 |
| 按钮（2） | `ffpa_tur_rebuild_{rail_repair,provincial_order}_button_v3` | `je_ffpa_tur_rebuild_anatolia` | 冷却 `24 / 24` 月 |
| 按钮（1） | `ffpa_byz_new_rome_inspection_button_v3` | `je_ffpa_byz_new_rome` | 冷却 `18` 月 |
| 按钮（3） | `ffpa_byz_cw_{admin_code,civic_naturalization,regional_fund}_button_v3` | `je_ffpa_byz_rhomaic_commonwealth_v2` | 冷却 `24 / 24 / 24` 月 |

### 3.3 跨模块稳定接口契约（供 Wave 2 并行 Lane 互相调用）

- `ffpa_tur_commonwealth_adjust_consensus_v3`（传参或提供固定步长封装 `ffpa_tur_cw_add_consensus_10_v3` / `_12_v3` / `_15_v3`）：仅在 `has_journal_entry = je_ffpa_tur_ottoman_commonwealth` 时增加 `ffpa_tur_commonwealth_consensus_v3` 并钳位 `0..100` + 同步进度条；
- `ffpa_tur_commonwealth_reduce_backlash_v3`（提供固定封装 `ffpa_tur_cw_sub_backlash_10_v3` / `_12_v3`）：仅在共同体活动时安全扣减 `ffpa_tur_commonwealth_backlash_v3` 并钳位 `0..100` + 同步进度条与阻力档位修正；
- `ffpa_sync_*_v3`（全部 12 个公共成长修正刷新函数，定义于 `common/scripted_effects/ffpa_consolidated_modifiers_gen.txt`）：全部 country scope、绝对幂等、缺失前置选择时安全无操作。

---

## 4. 存档 API 边界与 `ffpa_migrate_tur_byz_refinement_v3` 幂等迁移矩阵

遵循 `AGENTS.md`：保留全部既有 `_v1`/`_v2` 变量与静态修正定义不删除；新增统一幂等入口 `ffpa_migrate_tur_byz_refinement_v3`（由 `ffpa_tur_byz_refinement_migrated_v3` 门控），挂入 `ffpa_ensure_tur_flavor_v1` 与 `ffpa_ensure_eastern_mediterranean_v2`：

1. **零散永久修正平滑聚合**：检测并移除旧版零散国家永久修正（建国辩论与终局、前线/战区 `_country_v2`/`_restored_v2`、六矢 6 项与旧 20 年遗产、陆桥 1–3 阶与旧 20 年遗产、中枢 1–2 阶与遗产、本土/海峡、西方整合 4 项、公共体 3 独立支柱、`ffpa_tur_capital_supply_expenses_v2`），并依据既有选择/完成变量一次性调用对应的 `ffpa_sync_*_v3` 换挂全新公共成长修正；
2. **进行中《新奥斯曼共同体整合》旧档兼容**：若旧档正在运行 `je_ffpa_tur_ottoman_commonwealth` 且存在旧三轴变量（`*_administration_v2`/`*_civic_v2`/`*_stability_v2`），按 `(admin + civic + stability) * 100 / 180` 折算初始化 `ffpa_tur_commonwealth_consensus_v3`，初始化 `ffpa_tur_commonwealth_backlash_v3 = 0` 并立即同步两条新进度条；
3. **进行中《六矢纲领》与《欧亚大陆陆桥》旧档兼容**：保留已完成项；正在进行中的改革保留月数进度并补挂对应的施工阵痛修正；清除残留的 `.170–.179` 待弹窗标记 `ffpa_tur_front_*_settlement_pending_v2`；
4. **进行中 BYZ《新罗马再加冕》旧档兼容**：若旧档仍挂着未完成的 `je_ffpa_byz_new_rome`，初始化 `ffpa_byz_new_rome_consolidation_v3 = 0` 并同步进度条，绝不静默跳过；
5. **幂等性保证**：对同一存档连续调用两次 `ffpa_migrate_tur_byz_refinement_v3`，修正列表、变量集合、事件队列保持完全一致。

---

## 5. 全量验证命令清单与交付门槛

施工完成后，按顺序执行以下全部静态与脚本回归校验（不得省略任何一项；命令中的 `GAME` 与 `CONTENT_LOAD` 替换为本机实际只读路径）：

```bash
# 1. 生成器一致性自检（全部生成产物 100% 匹配生成器）
python3 tools/generate_consolidated_modifiers.py --check
python3 tools/generate_tur_claims.py --check
python3 tools/generate_cmf_project_widgets.py --check

# 2. 本地化、可见变量、表现层与财政成本硬门禁
python3 tests/validate_localization.py
python3 tests/check_visible_variable_conditions.py
python3 tests/check_cmf_presentation.py --game-root "$GAME"
python3 tests/check_cmf_project_views.py
python3 tests/check_fiscal_costs.py
python3 tests/check_event_picture_sizes.py

# 3. 东地中海全套与本轮新增专项回归
python3 tests/check_tur_byz_refinement_v3.py --game-root "$GAME"
python3 tests/check_tur_overhaul_v2.py --game-root "$GAME" --firefall-root "$FIREFALL"
python3 tests/check_byz_overhaul_v2.py --game-root "$GAME"
python3 tests/check_eastern_accessibility.py
python3 tests/test_tur_route_interest_group_identity.py

# 4. Playset 完整加载栈守卫（含短文复核）
python3 tests/check_playset_guardrails.py --game-root "$GAME" --content-load "$CONTENT_LOAD" --list-prose

# 5. 元数据与空白检查
python3 -c "import json; json.load(open('.metadata/metadata.json', encoding='utf-8-sig')); print('metadata OK')"
git diff --check
git status --short --branch
```

### 5.1 实机必测清单（静态校验无法替代，交付报告须单列）

1. **图 1 对标验收**：高门/总署/共和国各完成 1–2 条代表前线（优先黎凡特、埃及、高加索、西部誓约），确认单弹窗直接结算、不再弹出 `.170–.179` 通用二弹窗，且埃及选粮仓直供后《面包与首都》储备立涨 `+25`；
2. **图 2 对标验收**：高门打开《新奥斯曼共同体整合》，验证双进度条（共识绿条 + 守旧阻力红条）显示正常、健康治国下阻力每月稳定回落、「社会协商与公共缓冲」无损降压、完成后 `ffpa_ottoman` 显示 3 传统与 `咖啡/烟草` 痴迷，且安纳托利亚 11 核州及已整合稳定前线州正确获得故土与 20% 人口转化；
3. **图 3 对标验收**：模拟/游玩至中后期打开国家修正栏，确认 TUR 常驻永久国家修正精简至 5–6 格、BYZ 精简至 6 格，每次完成新前线或新改革时对应公共修正悬浮词条实时增长，无双格维护费或 20 年重复遗产；
4. **图 4 对标验收**：打开 TUR《重建安纳托利亚》与 GRE《群岛与大陆》，确认顶部重复文本消失、进度条与条件提示全部以 `44.6M` / `51.3M` / `1.25B` 动态单位显示；
5. **难度与互动验收**：共和国开启《六矢纲领》确认 2050 开局不再当月秒通、双开上限与双倍阵痛体感清晰、第 8 月中段冲突事件正常弹出；BYZ 成立后确认《新罗马再加冕》不再次月秒通；
6. **2050 语境与读档验收**：抽查新增与清扫后的 TUR/BYZ 日志与事件，确认无生硬十九世纪古风词；同一局内保存并读档确认公共修正与进度条无重复派发。

### 5.2 Codex 交付报告格式要求

执行收尾时严格按 `AGENTS.md` 交付规范简要汇报：
- 改动涉及的模块、新增生成器与文件清单；
- 存档 API、公共修正接口与上游覆盖边界是否变动；
- 上述 5 组静态/生成器/回归验证的实际运行结果（逐条列明 PASS 摘要）；
- 需由玩家在游戏内实机复核的 6 项结论；
- 最终 Git 分支名与 `git status --short --branch` 状态。
