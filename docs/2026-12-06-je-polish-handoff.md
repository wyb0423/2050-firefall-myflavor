# 日志表现与冷却改造交接

## Opus · 日志挂载与样式入口

22 条日志原先使用 16 种图标组件。下表按实际挂点列出，七个战区共用同一横幅。

| 日志 | 技术 ID | 横幅组件或原生持续修正 | 第 4 槽危机组件 |
|---|---|---|---|
| 复归多瑙河与巴尔干 | `je_ffpa_byz_restore_balkans` | `ffpa_byz_restoration_cmf_icons` | — |
| 收复安纳托利亚 | `je_ffpa_byz_restore_anatolia` | `ffpa_byz_restoration_cmf_icons` | — |
| 重建东方大区 | `je_ffpa_byz_restore_oriens` | `ffpa_byz_restoration_cmf_icons` | — |
| 重返埃及行省 | `je_ffpa_byz_restore_aegyptus` | `ffpa_byz_restoration_cmf_icons` | — |
| 复归罗马阿非利加 | `je_ffpa_byz_restore_africa` | `ffpa_byz_restoration_cmf_icons` | — |
| 收复意大利 | `je_ffpa_byz_restore_italia` | `ffpa_byz_restoration_cmf_icons` | — |
| 远征西班尼亚 | `je_ffpa_byz_restore_spania` | `ffpa_byz_restoration_cmf_icons` | — |
| 两洲之门 | `je_ffpa_tur_gate_of_two_continents` | `ffpa_tur_gate_cmf_icons` | — |
| 复兴新罗马 | `je_ffpa_byz_restore_new_rome` | `ffpa_byz_restore_new_rome_cmf_icons` | — |
| 大陆市场 | `je_ffpa_usa_continental_market_v1` | `ffpa_usa_ui_market_effects` | — |
| 规模的力量 | `je_ffpa_usa_industrial_scale_v1` | `ffpa_usa_ui_industry_effects` | — |
| 联邦的承诺 | `je_ffpa_usa_federal_promise_v1` | `ffpa_usa_ui_governance_effects` | `ffpa_usa_federal_promise_v1_crisis_section` |
| 州界之间 | `je_ffpa_na_local_recovery_v1` | `ffpa_usa_ui_local_effects` | — |
| 一个更大的共同体 | `je_ffpa_na_union_agenda_v1` | `ffpa_usa_ui_union_effects` | — |
| 重新缔结联邦 | `je_ffpa_usa_federal_settlement_v1` | `ffpa_usa_ui_politics_effects` | — |
| 帝国簿册与行省中介 | `je_ffpa_tur_imperial_registers_v1` | `ffpa_tur_register_cmf_icons` | `ffpa_tur_imperial_registers_v1_crisis_section` |
| 面包与首都 | `je_ffpa_tur_bread_and_capital_v1` | `ffpa_tur_capital_cmf_icons` | `ffpa_tur_bread_and_capital_v1_crisis_section` |
| 罗马人的公共体 | `je_ffpa_byz_public_polity_v1` | `ffpa_byz_public_cmf_icons` | `ffpa_byz_public_polity_v1_crisis_section` |
| 军役户与权门 | `je_ffpa_byz_military_households_v1` | `ffpa_byz_pressure_cmf_icons` | `ffpa_byz_military_households_v1_crisis_section` |
| 高门宪章 | `je_ffpa_tur_charter_of_the_porte` | `ffpa_tur_porte_charter_deliberations_active`（原生） | — |
| 安卡拉的第二次建国 | `je_ffpa_tur_second_foundation_of_ankara` | `ffpa_tur_republic_foundation_convention_active`（原生） | — |
| 安纳托利亚重建总署 | `je_ffpa_tur_reconstruction_directorate` | `ffpa_tur_directorate_reconstruction_mobilization_active`（原生） | — |

模板尺寸、位置、渐变、危机分割线与红条文字对齐集中在 [共用 GUI](../gui/ffpa_journal_layout.gui)。三个新 type 为 `ffpa_journal_modifier_banner`、`ffpa_journal_crisis_section`、`ffpa_journal_crisis_bar`。

表中的 13 个横幅 type 和 5 个危机 type 按地区分别位于 [东地中海 GUI](../gui/ffpa_eastern_mediterranean_cmf.gui) 和 [北美 GUI](../gui/ffpa_usa_journal_presentation.gui)。TUR 三条建国日志移除的旧 type 为 `ffpa_tur_porte_charter_cmf_icons`、`ffpa_tur_second_foundation_cmf_icons`、`ffpa_tur_directorate_cmf_icons`。

## Gemini · 英中本地化键

以下是本次新增、移动或改过内容的全部现行键。两种语言逐键对应。生成的条面标题从 [生成器](../tools/generate_cmf_project_widgets.py) 更新。三条含有原生修正的日志沿用原名称和描述译文。

### 东地中海警告、危机和三支柱

[简中源文件](../localization/simp_chinese/ffpa_eastern_mediterranean_cmf_l_simp_chinese.yml) · [英文源文件](../localization/english/ffpa_eastern_mediterranean_cmf_l_english.yml)

- `ffpa_byz_cmf_deterioration_2`
- `ffpa_byz_cmf_deterioration_1`
- `ffpa_tur_register_low_crisis_bar_row`
- `ffpa_tur_register_low_crisis_bar_tt`
- `ffpa_tur_register_high_crisis_bar_row`
- `ffpa_tur_register_high_crisis_bar_tt`
- `ffpa_tur_capital_supply_crisis_bar_row`
- `ffpa_tur_capital_supply_crisis_bar_tt`
- `ffpa_tur_capital_famine_crisis_bar_row`
- `ffpa_tur_capital_famine_crisis_bar_tt`
- `ffpa_byz_public_all_broken_crisis_bar_row`
- `ffpa_byz_public_all_broken_crisis_bar_tt`
- `ffpa_byz_public_two_broken_crisis_bar_row`
- `ffpa_byz_public_two_broken_crisis_bar_tt`
- `ffpa_byz_dynatoi_at_max_crisis_bar_row`
- `ffpa_byz_dynatoi_at_max_crisis_bar_tt`
- `ffpa_byz_dynatoi_high_crisis_bar_row`
- `ffpa_byz_dynatoi_high_crisis_bar_tt`
- `ffpa_byz_campaign_elapsed`
- `ffpa_byz_campaign_month_tick`
- `ffpa_byz_balkans_campaign_elapsed_bar_caption`
- `ffpa_byz_anatolia_campaign_elapsed_bar_caption`
- `ffpa_byz_oriens_campaign_elapsed_bar_caption`
- `ffpa_byz_aegyptus_campaign_elapsed_bar_caption`
- `ffpa_byz_africa_campaign_elapsed_bar_caption`
- `ffpa_byz_italia_campaign_elapsed_bar_caption`
- `ffpa_byz_spania_campaign_elapsed_bar_caption`
- `ffpa_byz_public_law_warning_detail`
- `ffpa_byz_public_law_repair_detail`
- `ffpa_byz_public_law_pillar_bar_v1_caption`
- `ffpa_byz_public_welfare_warning_detail`
- `ffpa_byz_public_welfare_repair_detail`
- `ffpa_byz_public_welfare_pillar_bar_v1_caption`
- `ffpa_byz_public_recognition_warning_detail`
- `ffpa_byz_public_recognition_repair_detail`
- `ffpa_byz_public_recognition_pillar_bar_v1_caption`

### 危机分区标题

[简中源文件](../localization/simp_chinese/ffpa_journal_ui_l_simp_chinese.yml) · [英文源文件](../localization/english/ffpa_journal_ui_l_english.yml)

- `ffpa_ui_crisis_heading`

### 美国危机区

[简中源文件](../localization/simp_chinese/ffpa_usa_journal_presentation_l_simp_chinese.yml) · [英文源文件](../localization/english/ffpa_usa_journal_presentation_l_english.yml)

- `ffpa_usa_gov_credit_crisis_bar_row`
- `ffpa_usa_gov_credit_crisis_bar_tt`
- `ffpa_usa_gov_risk_crisis_bar_row`
- `ffpa_usa_gov_risk_crisis_bar_tt`

### TUR 原生持续修正别名

[简中源文件](../localization/simp_chinese/ffpa_turkish_flavor_l_simp_chinese.yml) · [英文源文件](../localization/english/ffpa_turkish_flavor_l_english.yml)

- `ffpa_tur_porte_charter_deliberations_active`
- `ffpa_tur_porte_charter_deliberations_active_desc`
- `ffpa_tur_republic_foundation_convention_active`
- `ffpa_tur_republic_foundation_convention_active_desc`
- `ffpa_tur_directorate_reconstruction_mobilization_active`
- `ffpa_tur_directorate_reconstruction_mobilization_active_desc`

### 东地中海治理冷却

[简中源文件](../localization/simp_chinese/ffpa_permanent_governance_l_simp_chinese.yml) · [英文源文件](../localization/english/ffpa_permanent_governance_l_english.yml)

- `ffpa_tur_register_audit_button_v1_desc`
- `ffpa_tur_register_provincial_roll_button_v1_desc`
- `ffpa_tur_register_dual_ledgers_button_v1_desc`
- `ffpa_tur_capital_purchase_button_v1_desc`
- `ffpa_tur_capital_granary_button_v1_desc`
- `ffpa_tur_capital_ration_button_v1_desc`
- `ffpa_byz_public_new_decree_button_v1_desc`
- `ffpa_byz_public_benefaction_button_v1_desc`
- `ffpa_byz_public_representation_button_v1_desc`
- `ffpa_byz_dynatoi_audit_button_v1_desc`
- `ffpa_byz_dynatoi_redemption_button_v1_desc`
- `ffpa_byz_dynatoi_allelengyon_button_v1_desc`

### USA 治理冷却

[简中源文件](../localization/simp_chinese/ffpa_north_american_governance_l_simp_chinese.yml) · [英文源文件](../localization/english/ffpa_north_american_governance_l_english.yml)

- `ffpa_usa_gov_conference_effects_v1`
- `ffpa_usa_gov_review_effects_v1`
- `ffpa_usa_gov_emergency_effects_v1`
- `ffpa_usa_gov_credit_line_effects_v1`
- `ffpa_usa_gov_procurement_effects_v1`
- `ffpa_usa_gov_relief_effects_v1`

### 生成的常规条面标题

[简中源文件](../localization/simp_chinese/ffpa_journal_forecasts_l_simp_chinese.yml) · [英文源文件](../localization/english/ffpa_journal_forecasts_l_english.yml)

- `ffpa_tur_commonwealth_administration_bar_caption`
- `ffpa_tur_commonwealth_civic_bar_caption`
- `ffpa_tur_commonwealth_stability_bar_caption`
- `ffpa_byz_commonwealth_administration_bar_caption`
- `ffpa_byz_commonwealth_civic_bar_caption`
- `ffpa_byz_commonwealth_stability_bar_caption`
- `ffpa_usa_market_months_bar_v1_caption`
- `ffpa_usa_industry_months_bar_v1_caption`
- `ffpa_na_local_months_bar_v1_caption`
- `ffpa_usa_political_months_bar_v1_caption`
- `ffpa_usa_gov_credit_bar_caption`
- `ffpa_usa_gov_risk_bar_caption`
- `ffpa_tur_register_balance_bar_v1_caption`
- `ffpa_tur_capital_reserve_bar_v1_caption`
- `ffpa_byz_dynatoi_pressure_bar_v1_caption`

### 已移除的常态状态文案

以下 18 个键已从两种语言移除。七个战区继续使用 `ffpa_byz_campaign_deferred_v2` 显示战时顺延。

- `ffpa_byz_aegyptus_campaign_status_v2`
- `ffpa_byz_africa_campaign_status_v2`
- `ffpa_byz_anatolia_campaign_status_v2`
- `ffpa_byz_balkans_campaign_status_v2`
- `ffpa_byz_italia_campaign_status_v2`
- `ffpa_byz_oriens_campaign_status_v2`
- `ffpa_byz_spania_campaign_status_v2`
- `je_ffpa_byz_rhomaic_commonwealth_status`
- `je_ffpa_gre_hellenic_destiny_v1_status`
- `je_ffpa_tur_ottoman_commonwealth_status`
- `je_ffpa_tur_front_aegean_cyprus_status`
- `je_ffpa_tur_front_egypt_status`
- `je_ffpa_tur_front_ifriqiya_status`
- `je_ffpa_tur_front_levant_status`
- `je_ffpa_tur_front_mesopotamia_status`
- `je_ffpa_tur_front_mosul_status`
- `je_ffpa_tur_front_rumelia_status`
- `je_ffpa_tur_front_western_pact_status`

## 验收范围

目标环境为 Victoria 3 1.15、Firefall、Tech & Res 与 CMF 1.68.1。验收覆盖脚本、阈值、旧战区计时的镜像入口、GUI 挂点、双语键与资源引用。实机待核对 120 px 横幅的图标换行、健康状态下第 4 槽的实际留白、悬浮作用域和旧档加载后的首帧表现。

## Opus · 样式阶段（已完成）

- 横幅：13 个 `ffpa_journal_modifier_banner` 的右侧图标区均以外层 `visible` 整体隐藏，渐变底框随之消失；已逐一核对外层条件覆盖每个图标的条件。日志中不再挂 `custom_widget_container_1`。
- 条面：常规条由生成器输出 `名称：#v 百分比#!（当前/上限）`，只有名称绑定预测悬浮，无下划线。七个战区为 `已过月数：#v 百分比#!（当前/上限）`。三支柱为 `名称：状态（计数）`，四态为 `#p 完好#!（100%）`、`#O 警告#!（稳固 X/上限）`、`#n 破裂#!（0%）`、`#v 修复中#!（X/6 个月）`，新增 `ffpa_byz_public_pillar_intact_detail`、`ffpa_byz_public_pillar_broken_detail`。
- 预测悬浮：前置条件行只显示已满足或未满足，不再附带 `+0`；金额行与每月合计不变。
- 危机分区：标题改用新样式 `#ffpa_crisis_header`，危机条单独成组、条间距 4；十条危机行改为 `名称：#v 百分比#!（当前/上限 个月）`。
- USA 治理六项效果提示的冷却时长统一为 `#v` 高亮。
- 请 Gemini 文本阶段复核：`ffpa_ui_crisis_heading`、十个 `*_crisis_bar_row`、七个战区条面与三支柱四态短标签的双语措辞。
