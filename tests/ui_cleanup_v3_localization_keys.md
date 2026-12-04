# Firefall 日志 UI 本地化交接

适用 Victoria 3 1.15.*。按工作树相对 HEAD 的简中、英文并集登记。生成的进度明细、地区与北美工程文本由 tools/generate_cmf_project_widgets.py 维护。修改这些系列时更新生成源，再运行 --check。

## 静态验证与实机观察

- 原生条体使用 CMF 的 GetPeriodicProgressBreakdown。本机原版 common/scripted_progress_bars/scripted_progress_bars.md 说明 progress_condition 会列出未达成的因子。原版合计位于默认明细顶部。条名另挂国家作用域悬浮，采用原版 russian_alignment_shares 的命名 tooltip 写法，用同一月度公式生成只读明细，未生效行显示 +0，最后一行列出合计。共同体与支柱的前置条件作为检查项，合取后的推进、倒退单独计分。
- 危机条与主指标读取国家已有计数。JE 月度结算后将计数写回条体。阶段、失败处理、事件票据及国家／州修正仍由原模块结算。近邻统一保留登记领土的实时已取得／所需数量。
- 动态效果使用靠近顶栏的 CMF 容器，右对齐展示 35×35 图标和 TimedModifier 提示。地区工程的 56 组州条件与北美工程的 16 行建筑定位保留。地区永久修正在原生完成效果中逐州预览。
- 已用本机游戏、CMF 与相应上游数据检查挂载、窗口、素材、公式、条件树、生成物和双语引用。本机未启动游戏。启动器最后运行的组合未包含本包。
- 实机核对条面当前值与上限，分别悬浮条体和条名，观察 +0、色彩、底行合计与跨月封顶、归零。在长州列表、窄窗口和不同 UI 缩放下检查图标、阶段格、按钮方位、事件标题嵌套悬浮与宽屏裁切。用活动中的旧档过一个月，核对新增危机条注册及保存重载。

## 事件窗口

下表逐项登记变更，随后列出当前保留的特殊窗口。默认指省略 gui_window 字段。

| 事件 | 之前 | 现在 |
| --- | --- | --- |
| `ffpa_flavor.2` | event_window_superevent_modern | event_window_widescreen_classic |
| `ffpa_flavor.3` | event_window_superevent_modern | 默认 |
| `ffpa_flavor.4` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.5` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.6` | event_window_superevent_modern | 默认 |
| `ffpa_flavor.7` | event_window_superevent_modern | 默认 |
| `ffpa_flavor.8` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.10` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.11` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.12` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.13` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.14` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.15` | com_event_window_letter_image | 默认 |
| `ffpa_flavor.20` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.21` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.22` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.23` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.24` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.25` | com_event_window_letter_image | 默认 |
| `ffpa_flavor.40` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.41` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.42` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.43` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.44` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.45` | event_window_superevent_modern | event_window_widescreen_classic |
| `ffpa_flavor.46` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.47` | com_event_window_telegram | 默认 |
| `ffpa_flavor.50` | com_event_window_telegram | 默认 |
| `ffpa_flavor.51` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.52` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.53` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.60` | event_window_widescreen_classic | 默认 |
| `ffpa_flavor.61` | event_window_superevent_modern | 默认 |
| `ffpa_flavor.64` | com_event_window_telegram | 默认 |
| `ffpa_flavor.66` | event_window_superevent_modern | 默认 |
| `ffpa_flavor.100` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.101` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.102` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.103` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.104` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.105` | com_event_window_letter_paper | 默认 |
| `ffpa_flavor.106` | com_event_window_letter_paper | 默认 |
| `ffpa_na_flavor.1` | com_event_window_letter_image | 默认 |
| `ffpa_na_flavor.2` | com_event_window_letter_image | 默认 |
| `ffpa_na_flavor.3` | com_event_window_letter_image | 默认 |
| `ffpa_na_flavor.4` | com_event_window_letter_image | 默认 |
| `ffpa_na_flavor.5` | com_event_window_letter_image | 默认 |
| `ffpa_tur_flavor.1` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.10` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.11` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.12` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.13` | event_window_superevent_modern | 默认 |
| `ffpa_tur_flavor.20` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.21` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.22` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.23` | event_window_superevent_modern | 默认 |
| `ffpa_tur_flavor.30` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.31` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.32` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.33` | event_window_superevent_modern | 默认 |
| `ffpa_tur_flavor.40` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.41` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.50` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.51` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.52` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.60` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.61` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.62` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.63` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.64` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.65` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.66` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.67` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.68` | event_window_widescreen_classic | 默认 |
| `ffpa_tur_flavor.69` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.70` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.71` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.72` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.73` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.74` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.75` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.76` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.77` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.78` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.79` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.80` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.81` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.82` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.83` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.84` | com_event_window_telegram | 默认 |
| `ffpa_tur_flavor.90` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.91` | com_event_window_letter_paper | 默认 |
| `ffpa_tur_flavor.92` | com_event_window_telegram | 默认 |
| `ffpa_usa_flavor.1` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.2` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.3` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.4` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.5` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.10` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.11` | event_window_widescreen_classic | 默认 |
| `ffpa_usa_flavor.12` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.13` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.14` | event_window_widescreen_classic | 默认 |
| `ffpa_usa_flavor.15` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.16` | event_window_widescreen_classic | 默认 |
| `ffpa_usa_flavor.30` | com_event_window_letter_paper | 默认 |
| `ffpa_usa_flavor.31` | com_event_window_letter_paper | 默认 |
| `ffpa_usa_flavor.40` | com_event_window_telegram | 默认 |
| `ffpa_usa_flavor.41` | com_event_window_telegram | 默认 |
| `ffpa_usa_flavor.43` | com_event_window_letter_image | 默认 |
| `ffpa_usa_flavor.44` | com_event_window_letter_image | 默认 |

event_window_1char_tabloid（1）

`meiji.1`

event_window_superevent_modern（2）

`ffpa_flavor.65`, `formation.3`

event_window_widescreen_classic（7）

`ffpa_flavor.2`, `ffpa_flavor.30`, `ffpa_flavor.31`, `ffpa_flavor.32`, `ffpa_flavor.33`, `ffpa_flavor.39`, `ffpa_flavor.45`

## 新增本地化键（639 个不同键）

### `ffpa_journal_forecasts`

- `ffpa_byz_commonwealth_administration_bar_breakdown` · `ffpa_byz_commonwealth_administration_bar_caption` · `ffpa_byz_commonwealth_administration_bar_delta_10_off` · `ffpa_byz_commonwealth_administration_bar_delta_10_on`
- `ffpa_byz_commonwealth_administration_bar_delta_11_off` · `ffpa_byz_commonwealth_administration_bar_delta_11_on` · `ffpa_byz_commonwealth_administration_bar_delta_9_off` · `ffpa_byz_commonwealth_administration_bar_delta_9_on`
- `ffpa_byz_commonwealth_administration_bar_monthly_total_off` · `ffpa_byz_commonwealth_administration_bar_monthly_total_on` · `ffpa_byz_commonwealth_administration_conditions_factor_1_status_no_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_1_status_yes_gate`
- `ffpa_byz_commonwealth_administration_conditions_factor_2_status_no_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_2_status_yes_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_3_status_no_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_3_status_yes_gate`
- `ffpa_byz_commonwealth_administration_conditions_factor_4_status_no_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_4_status_yes_gate` · `ffpa_byz_commonwealth_civic_bar_breakdown` · `ffpa_byz_commonwealth_civic_bar_caption`
- `ffpa_byz_commonwealth_civic_bar_delta_10_off` · `ffpa_byz_commonwealth_civic_bar_delta_10_on` · `ffpa_byz_commonwealth_civic_bar_delta_11_off` · `ffpa_byz_commonwealth_civic_bar_delta_11_on`
- `ffpa_byz_commonwealth_civic_bar_delta_9_off` · `ffpa_byz_commonwealth_civic_bar_delta_9_on` · `ffpa_byz_commonwealth_civic_bar_monthly_total_off` · `ffpa_byz_commonwealth_civic_bar_monthly_total_on`
- `ffpa_byz_commonwealth_civic_conditions_factor_1_status_no_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_1_status_yes_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_2_status_no_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_2_status_yes_gate`
- `ffpa_byz_commonwealth_civic_conditions_factor_3_status_no_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_3_status_yes_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_4_status_no_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_4_status_yes_gate`
- `ffpa_byz_commonwealth_stability_bar_breakdown` · `ffpa_byz_commonwealth_stability_bar_caption` · `ffpa_byz_commonwealth_stability_bar_delta_10_off` · `ffpa_byz_commonwealth_stability_bar_delta_10_on`
- `ffpa_byz_commonwealth_stability_bar_delta_11_off` · `ffpa_byz_commonwealth_stability_bar_delta_11_on` · `ffpa_byz_commonwealth_stability_bar_delta_9_off` · `ffpa_byz_commonwealth_stability_bar_delta_9_on`
- `ffpa_byz_commonwealth_stability_bar_monthly_total_off` · `ffpa_byz_commonwealth_stability_bar_monthly_total_on` · `ffpa_byz_commonwealth_stability_conditions_factor_1_status_no_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_1_status_yes_gate`
- `ffpa_byz_commonwealth_stability_conditions_factor_2_status_no_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_2_status_yes_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_3_status_no_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_3_status_yes_gate`
- `ffpa_byz_commonwealth_stability_conditions_factor_4_status_no_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_4_status_yes_gate` · `ffpa_byz_dynatoi_at_max_crisis_bar_breakdown` · `ffpa_byz_dynatoi_at_max_crisis_bar_caption`
- `ffpa_byz_dynatoi_at_max_crisis_bar_delta_1_off` · `ffpa_byz_dynatoi_at_max_crisis_bar_delta_1_on` · `ffpa_byz_dynatoi_at_max_crisis_bar_delta_2_off` · `ffpa_byz_dynatoi_at_max_crisis_bar_delta_2_on`
- `ffpa_byz_dynatoi_at_max_crisis_bar_monthly_total_off` · `ffpa_byz_dynatoi_at_max_crisis_bar_monthly_total_on` · `ffpa_byz_dynatoi_high_crisis_bar_breakdown` · `ffpa_byz_dynatoi_high_crisis_bar_caption`
- `ffpa_byz_dynatoi_high_crisis_bar_delta_1_off` · `ffpa_byz_dynatoi_high_crisis_bar_delta_1_on` · `ffpa_byz_dynatoi_high_crisis_bar_delta_2_off` · `ffpa_byz_dynatoi_high_crisis_bar_delta_2_on`
- `ffpa_byz_dynatoi_high_crisis_bar_monthly_total_off` · `ffpa_byz_dynatoi_high_crisis_bar_monthly_total_on` · `ffpa_byz_dynatoi_pressure_bar_v1_breakdown` · `ffpa_byz_dynatoi_pressure_bar_v1_caption`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_10_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_10_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_11_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_11_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_12_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_12_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_13_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_13_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_14_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_14_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_15_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_15_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_16_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_16_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_17_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_17_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_1_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_1_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_2_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_2_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_3_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_3_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_4_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_4_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_5_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_5_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_6_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_6_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_7_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_7_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_8_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_8_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_monthly_total_off` · `ffpa_byz_dynatoi_pressure_bar_v1_monthly_total_on` · `ffpa_byz_public_all_broken_crisis_bar_breakdown` · `ffpa_byz_public_all_broken_crisis_bar_caption`
- `ffpa_byz_public_all_broken_crisis_bar_delta_1_off` · `ffpa_byz_public_all_broken_crisis_bar_delta_1_on` · `ffpa_byz_public_all_broken_crisis_bar_delta_2_off` · `ffpa_byz_public_all_broken_crisis_bar_delta_2_on`
- `ffpa_byz_public_all_broken_crisis_bar_monthly_total_off` · `ffpa_byz_public_all_broken_crisis_bar_monthly_total_on` · `ffpa_byz_public_law_healthy_v1_factor_1_status_no_gate` · `ffpa_byz_public_law_healthy_v1_factor_1_status_yes_gate`
- `ffpa_byz_public_law_healthy_v1_factor_2_status_no_gate` · `ffpa_byz_public_law_healthy_v1_factor_2_status_yes_gate` · `ffpa_byz_public_law_healthy_v1_factor_3_status_no_gate` · `ffpa_byz_public_law_healthy_v1_factor_3_status_yes_gate`
- `ffpa_byz_public_law_pillar_bar_v1_breakdown` · `ffpa_byz_public_law_pillar_bar_v1_caption` · `ffpa_byz_public_law_pillar_bar_v1_delta_10_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_10_on`
- `ffpa_byz_public_law_pillar_bar_v1_delta_11_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_11_on` · `ffpa_byz_public_law_pillar_bar_v1_delta_7_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_7_on`
- `ffpa_byz_public_law_pillar_bar_v1_delta_8_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_8_on` · `ffpa_byz_public_law_pillar_bar_v1_delta_9_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_9_on`
- `ffpa_byz_public_law_pillar_bar_v1_monthly_total_off` · `ffpa_byz_public_law_pillar_bar_v1_monthly_total_on` · `ffpa_byz_public_recognition_healthy_v1_factor_1_status_no_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_1_status_yes_gate`
- `ffpa_byz_public_recognition_healthy_v1_factor_2_status_no_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_2_status_yes_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_3_status_no_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_3_status_yes_gate`
- `ffpa_byz_public_recognition_healthy_v1_factor_4_status_no_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_4_status_yes_gate` · `ffpa_byz_public_recognition_pillar_bar_v1_breakdown` · `ffpa_byz_public_recognition_pillar_bar_v1_caption`
- `ffpa_byz_public_recognition_pillar_bar_v1_delta_10_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_10_on` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_11_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_11_on`
- `ffpa_byz_public_recognition_pillar_bar_v1_delta_12_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_12_on` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_13_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_13_on`
- `ffpa_byz_public_recognition_pillar_bar_v1_delta_9_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_9_on` · `ffpa_byz_public_recognition_pillar_bar_v1_monthly_total_off` · `ffpa_byz_public_recognition_pillar_bar_v1_monthly_total_on`
- `ffpa_byz_public_two_broken_crisis_bar_breakdown` · `ffpa_byz_public_two_broken_crisis_bar_caption` · `ffpa_byz_public_two_broken_crisis_bar_delta_1_off` · `ffpa_byz_public_two_broken_crisis_bar_delta_1_on`
- `ffpa_byz_public_two_broken_crisis_bar_delta_2_off` · `ffpa_byz_public_two_broken_crisis_bar_delta_2_on` · `ffpa_byz_public_two_broken_crisis_bar_monthly_total_off` · `ffpa_byz_public_two_broken_crisis_bar_monthly_total_on`
- `ffpa_byz_public_welfare_healthy_v1_factor_1_status_no_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_1_status_yes_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_2_status_no_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_2_status_yes_gate`
- `ffpa_byz_public_welfare_healthy_v1_factor_3_status_no_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_3_status_yes_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_4_status_no_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_4_status_yes_gate`
- `ffpa_byz_public_welfare_pillar_bar_v1_breakdown` · `ffpa_byz_public_welfare_pillar_bar_v1_caption` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_10_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_10_on`
- `ffpa_byz_public_welfare_pillar_bar_v1_delta_11_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_11_on` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_12_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_12_on`
- `ffpa_byz_public_welfare_pillar_bar_v1_delta_13_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_13_on` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_9_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_9_on`
- `ffpa_byz_public_welfare_pillar_bar_v1_monthly_total_off` · `ffpa_byz_public_welfare_pillar_bar_v1_monthly_total_on` · `ffpa_na_local_months_bar_v1_breakdown` · `ffpa_na_local_months_bar_v1_caption`
- `ffpa_na_local_months_bar_v1_delta_1_off` · `ffpa_na_local_months_bar_v1_delta_1_on` · `ffpa_na_local_months_bar_v1_delta_2_off` · `ffpa_na_local_months_bar_v1_delta_2_on`
- `ffpa_na_local_months_bar_v1_monthly_total_off` · `ffpa_na_local_months_bar_v1_monthly_total_on` · `ffpa_tur_capital_famine_crisis_bar_breakdown` · `ffpa_tur_capital_famine_crisis_bar_caption`
- `ffpa_tur_capital_famine_crisis_bar_delta_1_off` · `ffpa_tur_capital_famine_crisis_bar_delta_1_on` · `ffpa_tur_capital_famine_crisis_bar_delta_2_off` · `ffpa_tur_capital_famine_crisis_bar_delta_2_on`
- `ffpa_tur_capital_famine_crisis_bar_monthly_total_off` · `ffpa_tur_capital_famine_crisis_bar_monthly_total_on` · `ffpa_tur_capital_reserve_bar_v1_breakdown` · `ffpa_tur_capital_reserve_bar_v1_caption`
- `ffpa_tur_capital_reserve_bar_v1_delta_1_off` · `ffpa_tur_capital_reserve_bar_v1_delta_1_on` · `ffpa_tur_capital_reserve_bar_v1_delta_2_off` · `ffpa_tur_capital_reserve_bar_v1_delta_2_on`
- `ffpa_tur_capital_reserve_bar_v1_delta_3_off` · `ffpa_tur_capital_reserve_bar_v1_delta_3_on` · `ffpa_tur_capital_reserve_bar_v1_delta_4_off` · `ffpa_tur_capital_reserve_bar_v1_delta_4_on`
- `ffpa_tur_capital_reserve_bar_v1_delta_5_off` · `ffpa_tur_capital_reserve_bar_v1_delta_5_on` · `ffpa_tur_capital_reserve_bar_v1_delta_6_off` · `ffpa_tur_capital_reserve_bar_v1_delta_6_on`
- `ffpa_tur_capital_reserve_bar_v1_monthly_total_off` · `ffpa_tur_capital_reserve_bar_v1_monthly_total_on` · `ffpa_tur_capital_supply_crisis_bar_breakdown` · `ffpa_tur_capital_supply_crisis_bar_caption`
- `ffpa_tur_capital_supply_crisis_bar_delta_1_off` · `ffpa_tur_capital_supply_crisis_bar_delta_1_on` · `ffpa_tur_capital_supply_crisis_bar_delta_2_off` · `ffpa_tur_capital_supply_crisis_bar_delta_2_on`
- `ffpa_tur_capital_supply_crisis_bar_monthly_total_off` · `ffpa_tur_capital_supply_crisis_bar_monthly_total_on` · `ffpa_tur_commonwealth_administration_bar_breakdown` · `ffpa_tur_commonwealth_administration_bar_caption`
- `ffpa_tur_commonwealth_administration_bar_delta_11_off` · `ffpa_tur_commonwealth_administration_bar_delta_11_on` · `ffpa_tur_commonwealth_administration_bar_delta_12_off` · `ffpa_tur_commonwealth_administration_bar_delta_12_on`
- `ffpa_tur_commonwealth_administration_bar_monthly_total_off` · `ffpa_tur_commonwealth_administration_bar_monthly_total_on` · `ffpa_tur_commonwealth_administration_conditions_factor_1_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_1_status_yes_gate`
- `ffpa_tur_commonwealth_administration_conditions_factor_2_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_2_status_yes_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_3_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_3_status_yes_gate`
- `ffpa_tur_commonwealth_administration_conditions_factor_4_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_4_status_yes_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_5_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_5_status_yes_gate`
- `ffpa_tur_commonwealth_civic_bar_breakdown` · `ffpa_tur_commonwealth_civic_bar_caption` · `ffpa_tur_commonwealth_civic_bar_delta_11_off` · `ffpa_tur_commonwealth_civic_bar_delta_11_on`
- `ffpa_tur_commonwealth_civic_bar_delta_12_off` · `ffpa_tur_commonwealth_civic_bar_delta_12_on` · `ffpa_tur_commonwealth_civic_bar_monthly_total_off` · `ffpa_tur_commonwealth_civic_bar_monthly_total_on`
- `ffpa_tur_commonwealth_civic_conditions_factor_1_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_1_status_yes_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_2_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_2_status_yes_gate`
- `ffpa_tur_commonwealth_civic_conditions_factor_3_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_3_status_yes_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_4_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_4_status_yes_gate`
- `ffpa_tur_commonwealth_civic_conditions_factor_5_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_5_status_yes_gate` · `ffpa_tur_commonwealth_stability_bar_breakdown` · `ffpa_tur_commonwealth_stability_bar_caption`
- `ffpa_tur_commonwealth_stability_bar_delta_11_off` · `ffpa_tur_commonwealth_stability_bar_delta_11_on` · `ffpa_tur_commonwealth_stability_bar_delta_12_off` · `ffpa_tur_commonwealth_stability_bar_delta_12_on`
- `ffpa_tur_commonwealth_stability_bar_monthly_total_off` · `ffpa_tur_commonwealth_stability_bar_monthly_total_on` · `ffpa_tur_commonwealth_stability_conditions_factor_1_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_1_status_yes_gate`
- `ffpa_tur_commonwealth_stability_conditions_factor_2_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_2_status_yes_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_3_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_3_status_yes_gate`
- `ffpa_tur_commonwealth_stability_conditions_factor_4_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_4_status_yes_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_5_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_5_status_yes_gate`
- `ffpa_tur_register_balance_bar_v1_breakdown` · `ffpa_tur_register_balance_bar_v1_caption` · `ffpa_tur_register_balance_bar_v1_delta_1_off` · `ffpa_tur_register_balance_bar_v1_delta_1_on`
- `ffpa_tur_register_balance_bar_v1_delta_1_upper` · `ffpa_tur_register_balance_bar_v1_delta_2_off` · `ffpa_tur_register_balance_bar_v1_delta_2_on` · `ffpa_tur_register_balance_bar_v1_delta_2_upper`
- `ffpa_tur_register_balance_bar_v1_delta_3_off` · `ffpa_tur_register_balance_bar_v1_delta_3_on` · `ffpa_tur_register_balance_bar_v1_delta_3_upper` · `ffpa_tur_register_balance_bar_v1_delta_4_off`
- `ffpa_tur_register_balance_bar_v1_delta_4_on` · `ffpa_tur_register_balance_bar_v1_delta_4_upper` · `ffpa_tur_register_balance_bar_v1_delta_5_off` · `ffpa_tur_register_balance_bar_v1_delta_5_on`
- `ffpa_tur_register_balance_bar_v1_delta_5_upper` · `ffpa_tur_register_balance_bar_v1_delta_6_off` · `ffpa_tur_register_balance_bar_v1_delta_6_on` · `ffpa_tur_register_balance_bar_v1_delta_6_upper`
- `ffpa_tur_register_balance_bar_v1_delta_7_off` · `ffpa_tur_register_balance_bar_v1_delta_7_on` · `ffpa_tur_register_balance_bar_v1_delta_7_upper` · `ffpa_tur_register_balance_bar_v1_monthly_total_off`
- `ffpa_tur_register_balance_bar_v1_monthly_total_on` · `ffpa_tur_register_balance_bar_v1_monthly_total_upper` · `ffpa_tur_register_high_crisis_bar_breakdown` · `ffpa_tur_register_high_crisis_bar_caption`
- `ffpa_tur_register_high_crisis_bar_delta_1_off` · `ffpa_tur_register_high_crisis_bar_delta_1_on` · `ffpa_tur_register_high_crisis_bar_delta_2_off` · `ffpa_tur_register_high_crisis_bar_delta_2_on`
- `ffpa_tur_register_high_crisis_bar_monthly_total_off` · `ffpa_tur_register_high_crisis_bar_monthly_total_on` · `ffpa_tur_register_low_crisis_bar_breakdown` · `ffpa_tur_register_low_crisis_bar_caption`
- `ffpa_tur_register_low_crisis_bar_delta_1_off` · `ffpa_tur_register_low_crisis_bar_delta_1_on` · `ffpa_tur_register_low_crisis_bar_delta_2_off` · `ffpa_tur_register_low_crisis_bar_delta_2_on`
- `ffpa_tur_register_low_crisis_bar_monthly_total_off` · `ffpa_tur_register_low_crisis_bar_monthly_total_on` · `ffpa_ui_halved` · `ffpa_ui_monthly_total`
- `ffpa_ui_unscaled` · `ffpa_usa_gov_credit_bar_breakdown` · `ffpa_usa_gov_credit_bar_caption` · `ffpa_usa_gov_credit_bar_delta_1_off`
- `ffpa_usa_gov_credit_bar_delta_1_on` · `ffpa_usa_gov_credit_bar_delta_2_off` · `ffpa_usa_gov_credit_bar_delta_2_on` · `ffpa_usa_gov_credit_bar_delta_3_off`
- `ffpa_usa_gov_credit_bar_delta_3_on` · `ffpa_usa_gov_credit_bar_delta_4_off` · `ffpa_usa_gov_credit_bar_delta_4_on` · `ffpa_usa_gov_credit_bar_delta_5_off`
- `ffpa_usa_gov_credit_bar_delta_5_on` · `ffpa_usa_gov_credit_bar_delta_8_off` · `ffpa_usa_gov_credit_bar_delta_8_on` · `ffpa_usa_gov_credit_bar_delta_9_off`
- `ffpa_usa_gov_credit_bar_delta_9_on` · `ffpa_usa_gov_credit_bar_monthly_total_off` · `ffpa_usa_gov_credit_bar_monthly_total_on` · `ffpa_usa_gov_credit_crisis_bar_breakdown`
- `ffpa_usa_gov_credit_crisis_bar_caption` · `ffpa_usa_gov_credit_crisis_bar_delta_1_off` · `ffpa_usa_gov_credit_crisis_bar_delta_1_on` · `ffpa_usa_gov_credit_crisis_bar_delta_2_off`
- `ffpa_usa_gov_credit_crisis_bar_delta_2_on` · `ffpa_usa_gov_credit_crisis_bar_monthly_total_off` · `ffpa_usa_gov_credit_crisis_bar_monthly_total_on` · `ffpa_usa_gov_risk_bar_breakdown`
- `ffpa_usa_gov_risk_bar_caption` · `ffpa_usa_gov_risk_bar_delta_1_off` · `ffpa_usa_gov_risk_bar_delta_1_on` · `ffpa_usa_gov_risk_bar_delta_2_off`
- `ffpa_usa_gov_risk_bar_delta_2_on` · `ffpa_usa_gov_risk_bar_delta_3_off` · `ffpa_usa_gov_risk_bar_delta_3_on` · `ffpa_usa_gov_risk_bar_delta_4_off`
- `ffpa_usa_gov_risk_bar_delta_4_on` · `ffpa_usa_gov_risk_bar_delta_5_off` · `ffpa_usa_gov_risk_bar_delta_5_on` · `ffpa_usa_gov_risk_bar_delta_6_off`
- `ffpa_usa_gov_risk_bar_delta_6_on` · `ffpa_usa_gov_risk_bar_delta_7_off` · `ffpa_usa_gov_risk_bar_delta_7_on` · `ffpa_usa_gov_risk_bar_monthly_total_off`
- `ffpa_usa_gov_risk_bar_monthly_total_on` · `ffpa_usa_gov_risk_crisis_bar_breakdown` · `ffpa_usa_gov_risk_crisis_bar_caption` · `ffpa_usa_gov_risk_crisis_bar_delta_1_off`
- `ffpa_usa_gov_risk_crisis_bar_delta_1_on` · `ffpa_usa_gov_risk_crisis_bar_delta_2_off` · `ffpa_usa_gov_risk_crisis_bar_delta_2_on` · `ffpa_usa_gov_risk_crisis_bar_monthly_total_off`
- `ffpa_usa_gov_risk_crisis_bar_monthly_total_on` · `ffpa_usa_industry_months_bar_v1_breakdown` · `ffpa_usa_industry_months_bar_v1_caption` · `ffpa_usa_industry_months_bar_v1_delta_1_off`
- `ffpa_usa_industry_months_bar_v1_delta_1_on` · `ffpa_usa_industry_months_bar_v1_delta_2_off` · `ffpa_usa_industry_months_bar_v1_delta_2_on` · `ffpa_usa_industry_months_bar_v1_monthly_total_off`
- `ffpa_usa_industry_months_bar_v1_monthly_total_on` · `ffpa_usa_market_months_bar_v1_breakdown` · `ffpa_usa_market_months_bar_v1_caption` · `ffpa_usa_market_months_bar_v1_delta_1_off`
- `ffpa_usa_market_months_bar_v1_delta_1_on` · `ffpa_usa_market_months_bar_v1_delta_2_off` · `ffpa_usa_market_months_bar_v1_delta_2_on` · `ffpa_usa_market_months_bar_v1_monthly_total_off`
- `ffpa_usa_market_months_bar_v1_monthly_total_on` · `ffpa_usa_political_months_bar_v1_breakdown` · `ffpa_usa_political_months_bar_v1_caption` · `ffpa_usa_political_months_bar_v1_delta_1_off`
- `ffpa_usa_political_months_bar_v1_delta_1_on` · `ffpa_usa_political_months_bar_v1_delta_2_off` · `ffpa_usa_political_months_bar_v1_delta_2_on` · `ffpa_usa_political_months_bar_v1_monthly_total_off`
- `ffpa_usa_political_months_bar_v1_monthly_total_on`

### `ffpa_journal_ui`

- `ffpa_byz_cmf_phase_1_tt` · `ffpa_byz_cmf_phase_2_tt` · `ffpa_byz_cmf_phase_3_tt` · `ffpa_byz_dynatoi_at_max_crisis_bar`
- `ffpa_byz_dynatoi_high_crisis_bar` · `ffpa_byz_public_all_broken_crisis_bar` · `ffpa_byz_public_two_broken_crisis_bar` · `ffpa_byz_reform_common_tt`
- `ffpa_byz_ui_phase_1_ready` · `ffpa_byz_ui_phase_1_wait` · `ffpa_byz_ui_phase_2_ready` · `ffpa_byz_ui_phase_2_wait`
- `ffpa_byz_ui_phase_3_ready` · `ffpa_byz_ui_phase_3_wait` · `ffpa_tur_capital_famine_crisis_bar` · `ffpa_tur_capital_supply_crisis_bar`
- `ffpa_tur_register_balance_bar_v1_range` · `ffpa_tur_register_high_crisis_bar` · `ffpa_tur_register_low_crisis_bar` · `ffpa_ui_acceleration`
- `ffpa_ui_byz_aegyptus_campaign_months_ge_120_tt` · `ffpa_ui_byz_aegyptus_restored_complete_v1_tt` · `ffpa_ui_byz_africa_campaign_months_ge_144_tt` · `ffpa_ui_byz_africa_restored_complete_v1_tt`
- `ffpa_ui_byz_anatolia_campaign_months_ge_144_tt` · `ffpa_ui_byz_anatolia_restored_complete_v1_tt` · `ffpa_ui_byz_balkans_campaign_months_ge_180_tt` · `ffpa_ui_byz_balkans_restored_complete_v1_tt`
- `ffpa_ui_byz_dynatoi_at_max_months_ge_6_tt` · `ffpa_ui_byz_dynatoi_high_months_ge_18_tt` · `ffpa_ui_byz_dynatoi_pressure_ge_70_tt` · `ffpa_ui_byz_dynatoi_pressure_ge_80_tt`
- `ffpa_ui_byz_dynatoi_pressure_ge_90_tt` · `ffpa_ui_byz_dynatoi_pressure_gt_0_tt` · `ffpa_ui_byz_dynatoi_pressure_lt_45_tt` · `ffpa_ui_byz_dynatoi_pressure_lt_60_tt`
- `ffpa_ui_byz_italia_campaign_months_ge_180_tt` · `ffpa_ui_byz_italia_restored_complete_v1_tt` · `ffpa_ui_byz_military_reform_complete_v2_tt` · `ffpa_ui_byz_military_reform_stage_eq_0_tt`
- `ffpa_ui_byz_military_reform_stage_eq_1_tt` · `ffpa_ui_byz_military_reform_stage_eq_2_tt` · `ffpa_ui_byz_military_reform_stage_lt_3_tt` · `ffpa_ui_byz_new_rome_complete_tt`
- `ffpa_ui_byz_oriens_campaign_months_ge_144_tt` · `ffpa_ui_byz_oriens_restored_complete_v1_tt` · `ffpa_ui_byz_polity_route_3_tt` · `ffpa_ui_byz_public_all_broken_months_ge_6_tt`
- `ffpa_ui_byz_public_law_state_0_tt` · `ffpa_ui_byz_public_law_state_1_tt` · `ffpa_ui_byz_public_law_state_2_tt` · `ffpa_ui_byz_public_recognition_state_0_tt`
- `ffpa_ui_byz_public_recognition_state_1_tt` · `ffpa_ui_byz_public_recognition_state_2_tt` · `ffpa_ui_byz_public_two_broken_months_ge_12_tt` · `ffpa_ui_byz_public_welfare_state_0_tt`
- `ffpa_ui_byz_public_welfare_state_1_tt` · `ffpa_ui_byz_public_welfare_state_2_tt` · `ffpa_ui_byz_rhomaic_commonwealth_complete_tt` · `ffpa_ui_byz_spania_campaign_months_ge_120_tt`
- `ffpa_ui_byz_spania_restored_complete_v1_tt` · `ffpa_ui_civil_military_tt` · `ffpa_ui_cooldown_tt` · `ffpa_ui_emergency_used_tt`
- `ffpa_ui_fatigue_tt` · `ffpa_ui_gdp_growth_15_tt` · `ffpa_ui_gdp_growth_20_tt` · `ffpa_ui_gre_islands_and_mainland_complete_tt`
- `ffpa_ui_gre_path_1_tt` · `ffpa_ui_na_local_months_ge_12_tt` · `ffpa_ui_na_local_target_v1_the_project_state_has_at_least_market_access_and_three_qualifying_levels_tt` · `ffpa_ui_na_local_target_v1_the_project_state_is_an_eligible_state_under_our_control_tt`
- `ffpa_ui_na_local_target_v1_the_project_state_qualifies_for_agricultural_processing_tt` · `ffpa_ui_na_local_target_v1_the_project_state_qualifies_for_basic_industry_tt` · `ffpa_ui_na_local_target_v1_the_project_state_qualifies_for_transport_tt` · `ffpa_ui_na_union_status_0_tt`
- `ffpa_ui_na_union_status_1_tt` · `ffpa_ui_na_union_status_2_tt` · `ffpa_ui_na_union_target_v1_the_selected_neighbor_remains_eligible_tt` · `ffpa_ui_observation`
- `ffpa_ui_pillar_broken` · `ffpa_ui_pillar_protected` · `ffpa_ui_pillar_repaired` · `ffpa_ui_pillar_stabilized`
- `ffpa_ui_pillar_warning` · `ffpa_ui_recede` · `ffpa_ui_reform_project_tt` · `ffpa_ui_reset`
- `ffpa_ui_technical_corps_tt` · `ffpa_ui_tur_capital_crisis_months_ge_6_tt` · `ffpa_ui_tur_capital_famine_months_ge_3_tt` · `ffpa_ui_tur_capital_reserve_ge_15_tt`
- `ffpa_ui_tur_capital_reserve_lt_100_tt` · `ffpa_ui_tur_gate_of_two_continents_complete_tt` · `ffpa_ui_tur_ottoman_commonwealth_complete_tt` · `ffpa_ui_tur_rebuild_anatolia_complete_tt`
- `ffpa_ui_tur_reconstruction_directorate_complete_v1_tt` · `ffpa_ui_tur_register_balance_ge_90_tt` · `ffpa_ui_tur_register_balance_gt_0_tt` · `ffpa_ui_tur_register_balance_gt_50_tt`
- `ffpa_ui_tur_register_balance_le_9_tt` · `ffpa_ui_tur_register_balance_lt_100_tt` · `ffpa_ui_tur_register_balance_lt_50_tt` · `ffpa_ui_tur_register_high_months_ge_24_tt`
- `ffpa_ui_tur_register_low_months_ge_24_tt` · `ffpa_ui_tur_state_project_1_tt` · `ffpa_ui_tur_state_project_2_tt` · `ffpa_ui_tur_state_project_3_tt`
- `ffpa_ui_usa_industry_complete_v1_tt` · `ffpa_ui_usa_market_complete_v1_tt` · `ffpa_ui_usa_political_complete_v1_tt` · `ffpa_ui_usa_political_months_ge_12_tt`
- `ffpa_ui_usa_political_stage_eq_4_tt` · `ffpa_ui_usa_political_stage_lt_4_tt` · `ffpa_ui_waqf_tt` · `ffpa_usa_gov_credit_bar`
- `ffpa_usa_gov_credit_crisis_bar` · `ffpa_usa_gov_credit_details_tt` · `ffpa_usa_gov_risk_bar` · `ffpa_usa_gov_risk_crisis_bar`
- `ffpa_usa_gov_risk_details_tt` · `je_ffpa_byz_military_households_v1_completion_details` · `je_ffpa_byz_military_households_v1_completion_preview` · `je_ffpa_byz_military_households_v1_failure_details`
- `je_ffpa_byz_military_households_v1_failure_preview` · `je_ffpa_byz_new_rome_completion_details` · `je_ffpa_byz_new_rome_completion_preview` · `je_ffpa_byz_public_polity_v1_failure_details`
- `je_ffpa_byz_public_polity_v1_failure_preview` · `je_ffpa_byz_restore_aegyptus_completion_details` · `je_ffpa_byz_restore_aegyptus_completion_preview` · `je_ffpa_byz_restore_aegyptus_failure_details`
- `je_ffpa_byz_restore_aegyptus_failure_preview` · `je_ffpa_byz_restore_aegyptus_pressure_tt` · `je_ffpa_byz_restore_africa_completion_details` · `je_ffpa_byz_restore_africa_completion_preview`
- `je_ffpa_byz_restore_africa_failure_details` · `je_ffpa_byz_restore_africa_failure_preview` · `je_ffpa_byz_restore_africa_pressure_tt` · `je_ffpa_byz_restore_anatolia_completion_details`
- `je_ffpa_byz_restore_anatolia_completion_preview` · `je_ffpa_byz_restore_anatolia_failure_details` · `je_ffpa_byz_restore_anatolia_failure_preview` · `je_ffpa_byz_restore_anatolia_pressure_tt`
- `je_ffpa_byz_restore_balkans_completion_details` · `je_ffpa_byz_restore_balkans_completion_preview` · `je_ffpa_byz_restore_balkans_failure_details` · `je_ffpa_byz_restore_balkans_failure_preview`
- `je_ffpa_byz_restore_balkans_pressure_tt` · `je_ffpa_byz_restore_italia_completion_details` · `je_ffpa_byz_restore_italia_completion_preview` · `je_ffpa_byz_restore_italia_failure_details`
- `je_ffpa_byz_restore_italia_failure_preview` · `je_ffpa_byz_restore_italia_pressure_tt` · `je_ffpa_byz_restore_new_rome_completion_details` · `je_ffpa_byz_restore_new_rome_completion_preview`
- `je_ffpa_byz_restore_oriens_completion_details` · `je_ffpa_byz_restore_oriens_completion_preview` · `je_ffpa_byz_restore_oriens_failure_details` · `je_ffpa_byz_restore_oriens_failure_preview`
- `je_ffpa_byz_restore_oriens_pressure_tt` · `je_ffpa_byz_restore_spania_completion_details` · `je_ffpa_byz_restore_spania_completion_preview` · `je_ffpa_byz_restore_spania_failure_details`
- `je_ffpa_byz_restore_spania_failure_preview` · `je_ffpa_byz_restore_spania_pressure_tt` · `je_ffpa_byz_rhomaic_commonwealth_v2_completion_details` · `je_ffpa_byz_rhomaic_commonwealth_v2_completion_preview`
- `je_ffpa_gre_hellenic_destiny_v1_completion_details` · `je_ffpa_gre_hellenic_destiny_v1_completion_preview` · `je_ffpa_gre_islands_and_mainland_completion_details` · `je_ffpa_gre_islands_and_mainland_completion_preview`
- `je_ffpa_na_local_recovery_v1_completion_details` · `je_ffpa_na_local_recovery_v1_completion_preview` · `je_ffpa_na_union_agenda_v1_completion_details` · `je_ffpa_na_union_agenda_v1_completion_preview`
- `je_ffpa_tur_black_sea_lifeline_completion_details` · `je_ffpa_tur_black_sea_lifeline_completion_preview` · `je_ffpa_tur_bread_and_capital_v1_failure_details` · `je_ffpa_tur_bread_and_capital_v1_failure_preview`
- `je_ffpa_tur_charter_of_the_porte_completion_details` · `je_ffpa_tur_charter_of_the_porte_completion_preview` · `je_ffpa_tur_cukurova_euphrates_works_completion_details` · `je_ffpa_tur_cukurova_euphrates_works_completion_preview`
- `je_ffpa_tur_eastern_highlands_survey_completion_details` · `je_ffpa_tur_eastern_highlands_survey_completion_preview` · `je_ffpa_tur_front_aegean_cyprus_completion_details` · `je_ffpa_tur_front_aegean_cyprus_completion_preview`
- `je_ffpa_tur_front_aegean_cyprus_failure_details` · `je_ffpa_tur_front_aegean_cyprus_failure_preview` · `je_ffpa_tur_front_egypt_completion_details` · `je_ffpa_tur_front_egypt_completion_preview`
- `je_ffpa_tur_front_egypt_failure_details` · `je_ffpa_tur_front_egypt_failure_preview` · `je_ffpa_tur_front_ifriqiya_completion_details` · `je_ffpa_tur_front_ifriqiya_completion_preview`
- `je_ffpa_tur_front_ifriqiya_failure_details` · `je_ffpa_tur_front_ifriqiya_failure_preview` · `je_ffpa_tur_front_levant_completion_details` · `je_ffpa_tur_front_levant_completion_preview`
- `je_ffpa_tur_front_levant_failure_details` · `je_ffpa_tur_front_levant_failure_preview` · `je_ffpa_tur_front_mesopotamia_completion_details` · `je_ffpa_tur_front_mesopotamia_completion_preview`
- `je_ffpa_tur_front_mesopotamia_failure_details` · `je_ffpa_tur_front_mesopotamia_failure_preview` · `je_ffpa_tur_front_mosul_completion_details` · `je_ffpa_tur_front_mosul_completion_preview`
- `je_ffpa_tur_front_mosul_failure_details` · `je_ffpa_tur_front_mosul_failure_preview` · `je_ffpa_tur_front_rumelia_completion_details` · `je_ffpa_tur_front_rumelia_completion_preview`
- `je_ffpa_tur_front_rumelia_failure_details` · `je_ffpa_tur_front_rumelia_failure_preview` · `je_ffpa_tur_front_western_pact_completion_details` · `je_ffpa_tur_front_western_pact_completion_preview`
- `je_ffpa_tur_front_western_pact_failure_details` · `je_ffpa_tur_front_western_pact_failure_preview` · `je_ffpa_tur_gate_of_two_continents_completion_details` · `je_ffpa_tur_gate_of_two_continents_completion_preview`
- `je_ffpa_tur_imperial_registers_v1_failure_details` · `je_ffpa_tur_imperial_registers_v1_failure_preview` · `je_ffpa_tur_new_straits_convention_completion_details` · `je_ffpa_tur_new_straits_convention_completion_preview`
- `je_ffpa_tur_ottoman_commonwealth_completion_details` · `je_ffpa_tur_ottoman_commonwealth_completion_preview` · `je_ffpa_tur_rebuild_anatolia_completion_details` · `je_ffpa_tur_rebuild_anatolia_completion_preview`
- `je_ffpa_tur_reconstruction_directorate_completion_details` · `je_ffpa_tur_reconstruction_directorate_completion_preview` · `je_ffpa_tur_second_foundation_of_ankara_completion_details` · `je_ffpa_tur_second_foundation_of_ankara_completion_preview`
- `je_ffpa_usa_continental_market_v1_completion_details` · `je_ffpa_usa_continental_market_v1_completion_preview` · `je_ffpa_usa_federal_settlement_v1_completion_details` · `je_ffpa_usa_federal_settlement_v1_completion_preview`
- `je_ffpa_usa_industrial_scale_v1_completion_details` · `je_ffpa_usa_industrial_scale_v1_completion_preview`


## 修改本地化键（43 个不同键）

### `ffpa`

- `ffpa_byz_aegyptus_withdraw_button_v2_desc` · `ffpa_byz_africa_withdraw_button_v2_desc` · `ffpa_byz_anatolia_withdraw_button_v2_desc` · `ffpa_byz_balkans_withdraw_button_v2_desc`
- `ffpa_byz_italia_withdraw_button_v2_desc` · `ffpa_byz_oriens_withdraw_button_v2_desc` · `ffpa_byz_spania_withdraw_button_v2_desc` · `je_ffpa_byz_restoration_campaign_status`

### `ffpa_eastern_mediterranean_cmf`

- `ffpa_byz_cmf_reform_project_1` · `ffpa_byz_cmf_reform_project_2` · `ffpa_byz_cmf_reform_project_3`

### `ffpa_north_american`

- `ffpa_na_local_choose_button_v1_desc` · `ffpa_na_local_next_state_button_v1_desc` · `ffpa_na_union_next_button_v1_desc` · `ffpa_na_union_propose_button_v1_desc`
- `ffpa_na_union_reopen_button_v2_desc` · `ffpa_na_union_withdraw_button_v1_desc` · `ffpa_usa_charter_button_v1_desc` · `ffpa_usa_political_convene_button_v1_desc`

### `ffpa_north_american_economy`

- `ffpa_usa_economy_retry_button_v1_desc`

### `ffpa_north_american_governance`

- `ffpa_usa_gov_credit_crisis_text_v1` · `ffpa_usa_gov_risk_crisis_text_v1`

### `ffpa_permanent_governance`

- `ffpa_byz_dynatoi_allelengyon_button_v1_desc` · `ffpa_byz_dynatoi_audit_button_v1_desc` · `ffpa_byz_dynatoi_redemption_button_v1_desc` · `ffpa_byz_land_tenure_reform_button_v1_desc`
- `ffpa_byz_military_register_reform_button_v1_desc` · `ffpa_byz_public_benefaction_button_v1_desc` · `ffpa_byz_public_new_decree_button_v1_desc` · `ffpa_byz_public_representation_button_v1_desc`
- `ffpa_byz_supply_veterans_reform_button_v1_desc` · `ffpa_tur_capital_granary_button_v1_desc` · `ffpa_tur_capital_purchase_button_v1_desc` · `ffpa_tur_capital_ration_button_v1_desc`
- `ffpa_tur_register_audit_button_v1_desc` · `ffpa_tur_register_dual_ledgers_button_v1_desc` · `ffpa_tur_register_provincial_roll_button_v1_desc`

### `ffpa_usa_journal_presentation`

- `ffpa_usa_ui_choice_oversight` · `ffpa_usa_ui_choice_representation` · `ffpa_usa_ui_choice_titles` · `ffpa_usa_ui_choice_works`
- `ffpa_usa_ui_politics_rules` · `ffpa_usa_ui_politics_status`


## 删除本地化键（21 个不同键）

### `ffpa_eastern_mediterranean_cmf`

- `ffpa_byz_pressure_cmf_crisis_counts` · `ffpa_byz_public_cmf_crisis_counts` · `ffpa_cmf_crisis_heading` · `ffpa_tur_capital_cmf_crisis_counts`
- `ffpa_tur_register_cmf_crisis_counts`

### `ffpa_regional_development_cmf`

- `ffpa_adriatic_arsenals_cmf_project_reward_body` · `ffpa_aegean_maritime_network_cmf_project_reward_body` · `ffpa_alexandria_sinai_axis_cmf_project_reward_body` · `ffpa_anatolian_trunk_lines_cmf_project_reward_body`
- `ffpa_danube_thrace_corridor_cmf_project_reward_body` · `ffpa_ifriqiya_coastal_network_cmf_project_reward_body` · `ffpa_italian_urban_axis_cmf_project_reward_body` · `ffpa_levant_trade_corridor_cmf_project_reward_body`
- `ffpa_mauretanian_coastal_road_cmf_project_reward_body` · `ffpa_mesopotamian_waterworks_cmf_project_reward_body` · `ffpa_nile_works_cmf_project_reward_body` · `ffpa_region_cmf_reward_heading`
- `ffpa_southern_italian_harbors_cmf_project_reward_body` · `ffpa_spanian_littoral_cmf_project_reward_body` · `ffpa_via_egnatia_cmf_project_reward_body` · `ffpa_western_mediterranean_sea_lanes_cmf_project_reward_body`


## 仍含 #ffpa_ink_* 的键（94 个不同键）

### `ffpa`

- `ffpa_byz_restoration_postwar_event_d` · `ffpa_byz_restoration_postwar_event_f` · `ffpa_flavor.11.d` · `ffpa_flavor.11.f`
- `ffpa_flavor.13.d` · `ffpa_flavor.13.f` · `ffpa_flavor.14.d` · `ffpa_flavor.14.f`
- `ffpa_flavor.21.d` · `ffpa_flavor.21.f` · `ffpa_flavor.23.d` · `ffpa_flavor.23.f`
- `ffpa_flavor.24.d` · `ffpa_flavor.24.f` · `ffpa_flavor.47.d` · `ffpa_flavor.47.f`
- `ffpa_flavor.64.d` · `ffpa_flavor.64.f` · `ffpa_flavor.8.d` · `ffpa_flavor.8.f`
- `ffpa_flavor.8.recovery.d`

### `ffpa_north_american_governance`

- `ffpa_usa_flavor.30.d` · `ffpa_usa_flavor.30.f` · `ffpa_usa_flavor.31.d` · `ffpa_usa_flavor.31.f`
- `ffpa_usa_flavor.40.d` · `ffpa_usa_flavor.40.f` · `ffpa_usa_flavor.41.d` · `ffpa_usa_flavor.41.f`

### `ffpa_permanent_governance`

- `ffpa_flavor.50.d` · `ffpa_flavor.50.f` · `ffpa_flavor.51.d` · `ffpa_flavor.51.f`
- `ffpa_flavor.52.d` · `ffpa_flavor.52.f` · `ffpa_flavor.53.d` · `ffpa_flavor.53.f`
- `ffpa_tur_flavor.90.d` · `ffpa_tur_flavor.90.f` · `ffpa_tur_flavor.91.d` · `ffpa_tur_flavor.91.f`
- `ffpa_tur_flavor.92.d` · `ffpa_tur_flavor.92.f`

### `ffpa_turkish_flavor`

- `ffpa_tur_flavor.1.d` · `ffpa_tur_flavor.1.f` · `ffpa_tur_flavor.10.d` · `ffpa_tur_flavor.10.f`
- `ffpa_tur_flavor.11.d` · `ffpa_tur_flavor.12.d` · `ffpa_tur_flavor.12.f` · `ffpa_tur_flavor.20.d`
- `ffpa_tur_flavor.20.f` · `ffpa_tur_flavor.21.d` · `ffpa_tur_flavor.21.f` · `ffpa_tur_flavor.22.d`
- `ffpa_tur_flavor.22.f` · `ffpa_tur_flavor.30.d` · `ffpa_tur_flavor.30.f` · `ffpa_tur_flavor.31.d`
- `ffpa_tur_flavor.31.f` · `ffpa_tur_flavor.32.d` · `ffpa_tur_flavor.32.f` · `ffpa_tur_flavor.69.d`
- `ffpa_tur_flavor.69.f` · `ffpa_tur_flavor.70.d` · `ffpa_tur_flavor.70.f` · `ffpa_tur_flavor.71.d`
- `ffpa_tur_flavor.71.f` · `ffpa_tur_flavor.72.d` · `ffpa_tur_flavor.72.f` · `ffpa_tur_flavor.73.d`
- `ffpa_tur_flavor.73.f` · `ffpa_tur_flavor.74.d` · `ffpa_tur_flavor.74.f` · `ffpa_tur_flavor.75.d`
- `ffpa_tur_flavor.75.f` · `ffpa_tur_flavor.76.d` · `ffpa_tur_flavor.76.f` · `ffpa_tur_flavor.77.d`
- `ffpa_tur_flavor.77.f` · `ffpa_tur_flavor.78.d` · `ffpa_tur_flavor.78.f` · `ffpa_tur_flavor.79.d`
- `ffpa_tur_flavor.79.f` · `ffpa_tur_flavor.80.d` · `ffpa_tur_flavor.80.f` · `ffpa_tur_flavor.81.d`
- `ffpa_tur_flavor.81.f` · `ffpa_tur_flavor.82.d` · `ffpa_tur_flavor.82.f` · `ffpa_tur_flavor.83.d`
- `ffpa_tur_flavor.83.f` · `ffpa_tur_flavor.84.d` · `ffpa_tur_flavor.84.f`


## 按钮 desc（37 个不同键）

### `ffpa_byzantine_restoration_buttons.txt`

- `ffpa_byz_aegyptus_withdraw_button_v2_desc` · `ffpa_byz_africa_withdraw_button_v2_desc` · `ffpa_byz_anatolia_withdraw_button_v2_desc` · `ffpa_byz_balkans_withdraw_button_v2_desc`
- `ffpa_byz_italia_withdraw_button_v2_desc` · `ffpa_byz_oriens_withdraw_button_v2_desc` · `ffpa_byz_spania_withdraw_button_v2_desc`

### `ffpa_north_american_buttons.txt`

- `ffpa_na_local_choose_button_v1_desc` · `ffpa_na_local_next_state_button_v1_desc` · `ffpa_na_union_next_button_v1_desc` · `ffpa_na_union_propose_button_v1_desc`
- `ffpa_na_union_reopen_button_v2_desc` · `ffpa_na_union_withdraw_button_v1_desc` · `ffpa_usa_political_convene_button_v1_desc`

### `ffpa_north_american_charter.txt`

- `ffpa_usa_charter_button_v1_desc`

### `ffpa_north_american_economy.txt`

- `ffpa_usa_economy_retry_button_v1_desc`

### `ffpa_north_american_governance.txt`

- `ffpa_usa_gov_conference_button_desc_v1` · `ffpa_usa_gov_credit_line_button_desc_v1` · `ffpa_usa_gov_emergency_button_desc_v1` · `ffpa_usa_gov_procurement_button_desc_v1`
- `ffpa_usa_gov_relief_button_desc_v1` · `ffpa_usa_gov_review_button_desc_v1`

### `ffpa_permanent_governance_buttons.txt`

- `ffpa_byz_dynatoi_allelengyon_button_v1_desc` · `ffpa_byz_dynatoi_audit_button_v1_desc` · `ffpa_byz_dynatoi_redemption_button_v1_desc` · `ffpa_byz_land_tenure_reform_button_v1_desc`
- `ffpa_byz_military_register_reform_button_v1_desc` · `ffpa_byz_public_benefaction_button_v1_desc` · `ffpa_byz_public_new_decree_button_v1_desc` · `ffpa_byz_public_representation_button_v1_desc`
- `ffpa_byz_supply_veterans_reform_button_v1_desc` · `ffpa_tur_capital_granary_button_v1_desc` · `ffpa_tur_capital_purchase_button_v1_desc` · `ffpa_tur_capital_ration_button_v1_desc`
- `ffpa_tur_register_audit_button_v1_desc` · `ffpa_tur_register_dual_ledgers_button_v1_desc` · `ffpa_tur_register_provincial_roll_button_v1_desc`


## custom_tooltip 与 custom_tooltip_no_bullet 调用键（按来源）（1187 个不同键）

### `common/country_formation/ffpa_byzantium.txt`

- `ffpa_byz_foundation_territory_tt` · `ffpa_byzantium_only_greece_tt` · `ffpa_gre_roman_ambition_tt`

### `common/decisions/ffpa_eastern_mediterranean_decisions.txt`

- `ffpa_byz_restoration_campaign_slot_available_tt` · `ffpa_eastern_roman_title_ionian_tt`

### `common/decisions/ffpa_turkish_flavor_decisions.txt`

- `ffpa_tur_frontier_available_tt` · `ffpa_tur_frontier_council_peace_tt` · `ffpa_tur_frontier_slot_available_tt`

### `common/journal_entries/ffpa_byzantine_restoration_campaigns.txt`

- `ffpa_ui_byz_aegyptus_campaign_months_ge_120_tt` · `ffpa_ui_byz_africa_campaign_months_ge_144_tt` · `ffpa_ui_byz_anatolia_campaign_months_ge_144_tt` · `ffpa_ui_byz_balkans_campaign_months_ge_180_tt`
- `ffpa_ui_byz_italia_campaign_months_ge_180_tt` · `ffpa_ui_byz_oriens_campaign_months_ge_144_tt` · `ffpa_ui_byz_spania_campaign_months_ge_120_tt`

### `common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`

- `ffpa_byz_commonwealth_administration_complete_tt` · `ffpa_byz_commonwealth_civic_complete_tt` · `ffpa_byz_commonwealth_stability_complete_tt` · `ffpa_tur_commonwealth_administration_complete_tt`
- `ffpa_tur_commonwealth_civic_complete_tt` · `ffpa_tur_commonwealth_stability_complete_tt` · `ffpa_ui_byz_new_rome_complete_tt` · `ffpa_ui_gdp_growth_15_tt`
- `ffpa_ui_gdp_growth_20_tt` · `ffpa_ui_gre_islands_and_mainland_complete_tt` · `ffpa_ui_gre_path_1_tt` · `ffpa_ui_tur_rebuild_anatolia_complete_tt`

### `common/journal_entries/ffpa_north_american_economy.txt`

- `ffpa_usa_industry_settled_tt` · `ffpa_usa_market_settled_tt`

### `common/journal_entries/ffpa_north_american_journal_entries.txt`

- `ffpa_ui_na_local_months_ge_12_tt` · `ffpa_ui_na_local_target_v1_the_project_state_has_at_least_market_access_and_three_qualifying_levels_tt` · `ffpa_ui_usa_political_months_ge_12_tt`

### `common/journal_entries/ffpa_permanent_governance_journals.txt`

- `ffpa_ui_byz_military_reform_complete_v2_tt` · `ffpa_ui_cooldown_tt` · `ffpa_ui_tur_capital_crisis_months_ge_6_tt` · `ffpa_ui_tur_capital_famine_months_ge_3_tt`
- `ffpa_ui_tur_register_high_months_ge_24_tt` · `ffpa_ui_tur_register_low_months_ge_24_tt`

### `common/journal_entries/ffpa_turkish_reconstruction_programs.txt`

- `ffpa_ui_tur_gate_of_two_continents_complete_tt` · `ffpa_ui_tur_ottoman_commonwealth_complete_tt` · `ffpa_ui_tur_rebuild_anatolia_complete_tt`

### `common/journal_entries/zzzz_ffpa_global_ig_compat.txt`

- `at_least_six_months_tt` · `ep2_meiji.8.a` · `ep2_meiji.9.a` · `ep2_meiji.9.b`
- `je_meiji_shogunate_results_unknown_tt` · `kobu_gattai_trigger_conditions_tt` · `kogi_yoron_trigger_conditions_tt` · `landowners_leader_is_not_tokugawa_tt`
- `landowners_leader_is_tokugawa_tt` · `red_summer_fail_tt` · `restoration_map_ezochi` · `restoration_map_fudai_daimyo`
- `restoration_map_imperial_daimyo` · `restoration_map_ryukyu` · `restoration_map_satsuma_ryukyu` · `restoration_map_shinpan_daimyo`
- `restoration_map_shogunate_daimyo` · `restoration_map_tozama_daimyo` · `ruler_is_japanese_emperor_tt` · `ruler_is_japanese_shogun_tt`
- `shogun_imperial_marriage_tt` · `shogun_renewed_bakufu_tt` · `shogun_restored_emperor_tt` · `shogunate_has_a_vision_tt`
- `ztr_tooltip_russia_loses_european_periphery` · `ztr_tooltip_russian_order_wins` · `ztr_tooltip_russian_revolution_wins`

### `common/journal_entries/zzzz_ffpa_techres_ottoman_collapse_override.txt`

- `ztr_ottoman_collapse_complete_tt`

### `common/scripted_buttons/ffpa_north_american_buttons.txt`

- `ffpa_ui_na_union_status_1_tt`

### `common/scripted_buttons/ffpa_north_american_governance.txt`

- `ffpa_usa_gov_conference_effects_v1` · `ffpa_usa_gov_conference_requirements_v1` · `ffpa_usa_gov_credit_line_effects_v1` · `ffpa_usa_gov_credit_line_requirements_v1`
- `ffpa_usa_gov_emergency_effects_v1` · `ffpa_usa_gov_emergency_requirements_v1` · `ffpa_usa_gov_procurement_effects_v1` · `ffpa_usa_gov_procurement_requirements_v1`
- `ffpa_usa_gov_relief_effects_v1` · `ffpa_usa_gov_relief_requirements_v1` · `ffpa_usa_gov_review_effects_v1` · `ffpa_usa_gov_review_requirements_v1`

### `common/scripted_buttons/ffpa_permanent_governance_buttons.txt`

- `ffpa_ui_byz_dynatoi_pressure_ge_70_tt` · `ffpa_ui_byz_dynatoi_pressure_ge_90_tt` · `ffpa_ui_byz_dynatoi_pressure_gt_0_tt` · `ffpa_ui_byz_public_law_state_0_tt`
- `ffpa_ui_byz_public_law_state_1_tt` · `ffpa_ui_byz_public_law_state_2_tt` · `ffpa_ui_byz_public_recognition_state_0_tt` · `ffpa_ui_byz_public_recognition_state_1_tt`
- `ffpa_ui_byz_public_recognition_state_2_tt` · `ffpa_ui_byz_public_welfare_state_0_tt` · `ffpa_ui_byz_public_welfare_state_1_tt` · `ffpa_ui_byz_public_welfare_state_2_tt`
- `ffpa_ui_cooldown_tt` · `ffpa_ui_emergency_used_tt` · `ffpa_ui_tur_capital_reserve_ge_15_tt` · `ffpa_ui_tur_capital_reserve_lt_100_tt`
- `ffpa_ui_tur_register_balance_ge_90_tt` · `ffpa_ui_tur_register_balance_gt_0_tt` · `ffpa_ui_tur_register_balance_gt_50_tt` · `ffpa_ui_tur_register_balance_le_9_tt`
- `ffpa_ui_tur_register_balance_lt_100_tt` · `ffpa_ui_tur_register_balance_lt_50_tt`

### `common/scripted_effects/zzzz_ffpa_global_ig_compat.txt`

- `indian_igs_change_ideologies_tt`

### `common/scripted_guis/ffpa_byzantium_party_names.txt`

- `ffpa_party_agrarian_fallback` · `ffpa_party_anarchist_fallback` · `ffpa_party_byz_agrarian` · `ffpa_party_byz_anarchist`
- `ffpa_party_byz_communist` · `ffpa_party_byz_conservative` · `ffpa_party_byz_fascist` · `ffpa_party_byz_free_trade`
- `ffpa_party_byz_liberal` · `ffpa_party_byz_military` · `ffpa_party_byz_radical` · `ffpa_party_byz_religious`
- `ffpa_party_byz_revolutionary` · `ffpa_party_byz_social_democrats` · `ffpa_party_christian_fallback` · `ffpa_party_communist_fallback`
- `ffpa_party_conservative_fallback` · `ffpa_party_fascist_fallback` · `ffpa_party_free_trade_fallback` · `ffpa_party_liberal_fallback`
- `ffpa_party_military_fallback` · `ffpa_party_radical_fallback` · `ffpa_party_religious_fallback` · `ffpa_party_revolutionary_fallback`
- `ffpa_party_social_democrats_fallback`

### `common/scripted_guis/ffpa_journal_forecasts.txt`

- `ffpa_byz_commonwealth_administration_bar_delta_10_off` · `ffpa_byz_commonwealth_administration_bar_delta_10_on` · `ffpa_byz_commonwealth_administration_bar_delta_11_off` · `ffpa_byz_commonwealth_administration_bar_delta_11_on`
- `ffpa_byz_commonwealth_administration_bar_delta_9_off` · `ffpa_byz_commonwealth_administration_bar_delta_9_on` · `ffpa_byz_commonwealth_administration_bar_monthly_total_off` · `ffpa_byz_commonwealth_administration_bar_monthly_total_on`
- `ffpa_byz_commonwealth_administration_conditions_factor_1_status_no_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_1_status_yes_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_2_status_no_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_2_status_yes_gate`
- `ffpa_byz_commonwealth_administration_conditions_factor_3_status_no_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_3_status_yes_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_4_status_no_gate` · `ffpa_byz_commonwealth_administration_conditions_factor_4_status_yes_gate`
- `ffpa_byz_commonwealth_civic_bar_delta_10_off` · `ffpa_byz_commonwealth_civic_bar_delta_10_on` · `ffpa_byz_commonwealth_civic_bar_delta_11_off` · `ffpa_byz_commonwealth_civic_bar_delta_11_on`
- `ffpa_byz_commonwealth_civic_bar_delta_9_off` · `ffpa_byz_commonwealth_civic_bar_delta_9_on` · `ffpa_byz_commonwealth_civic_bar_monthly_total_off` · `ffpa_byz_commonwealth_civic_bar_monthly_total_on`
- `ffpa_byz_commonwealth_civic_conditions_factor_1_status_no_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_1_status_yes_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_2_status_no_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_2_status_yes_gate`
- `ffpa_byz_commonwealth_civic_conditions_factor_3_status_no_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_3_status_yes_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_4_status_no_gate` · `ffpa_byz_commonwealth_civic_conditions_factor_4_status_yes_gate`
- `ffpa_byz_commonwealth_stability_bar_delta_10_off` · `ffpa_byz_commonwealth_stability_bar_delta_10_on` · `ffpa_byz_commonwealth_stability_bar_delta_11_off` · `ffpa_byz_commonwealth_stability_bar_delta_11_on`
- `ffpa_byz_commonwealth_stability_bar_delta_9_off` · `ffpa_byz_commonwealth_stability_bar_delta_9_on` · `ffpa_byz_commonwealth_stability_bar_monthly_total_off` · `ffpa_byz_commonwealth_stability_bar_monthly_total_on`
- `ffpa_byz_commonwealth_stability_conditions_factor_1_status_no_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_1_status_yes_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_2_status_no_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_2_status_yes_gate`
- `ffpa_byz_commonwealth_stability_conditions_factor_3_status_no_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_3_status_yes_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_4_status_no_gate` · `ffpa_byz_commonwealth_stability_conditions_factor_4_status_yes_gate`
- `ffpa_byz_dynatoi_at_max_crisis_bar_delta_1_off` · `ffpa_byz_dynatoi_at_max_crisis_bar_delta_1_on` · `ffpa_byz_dynatoi_at_max_crisis_bar_delta_2_off` · `ffpa_byz_dynatoi_at_max_crisis_bar_delta_2_on`
- `ffpa_byz_dynatoi_at_max_crisis_bar_monthly_total_off` · `ffpa_byz_dynatoi_at_max_crisis_bar_monthly_total_on` · `ffpa_byz_dynatoi_high_crisis_bar_delta_1_off` · `ffpa_byz_dynatoi_high_crisis_bar_delta_1_on`
- `ffpa_byz_dynatoi_high_crisis_bar_delta_2_off` · `ffpa_byz_dynatoi_high_crisis_bar_delta_2_on` · `ffpa_byz_dynatoi_high_crisis_bar_monthly_total_off` · `ffpa_byz_dynatoi_high_crisis_bar_monthly_total_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_10_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_10_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_11_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_11_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_12_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_12_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_13_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_13_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_14_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_14_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_15_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_15_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_16_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_16_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_17_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_17_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_1_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_1_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_2_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_2_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_3_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_3_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_4_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_4_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_5_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_5_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_6_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_6_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_delta_7_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_7_on` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_8_off` · `ffpa_byz_dynatoi_pressure_bar_v1_delta_8_on`
- `ffpa_byz_dynatoi_pressure_bar_v1_monthly_total_off` · `ffpa_byz_dynatoi_pressure_bar_v1_monthly_total_on` · `ffpa_byz_public_all_broken_crisis_bar_delta_1_off` · `ffpa_byz_public_all_broken_crisis_bar_delta_1_on`
- `ffpa_byz_public_all_broken_crisis_bar_delta_2_off` · `ffpa_byz_public_all_broken_crisis_bar_delta_2_on` · `ffpa_byz_public_all_broken_crisis_bar_monthly_total_off` · `ffpa_byz_public_all_broken_crisis_bar_monthly_total_on`
- `ffpa_byz_public_law_healthy_v1_factor_1_status_no_gate` · `ffpa_byz_public_law_healthy_v1_factor_1_status_yes_gate` · `ffpa_byz_public_law_healthy_v1_factor_2_status_no_gate` · `ffpa_byz_public_law_healthy_v1_factor_2_status_yes_gate`
- `ffpa_byz_public_law_healthy_v1_factor_3_status_no_gate` · `ffpa_byz_public_law_healthy_v1_factor_3_status_yes_gate` · `ffpa_byz_public_law_pillar_bar_v1_delta_10_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_10_on`
- `ffpa_byz_public_law_pillar_bar_v1_delta_11_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_11_on` · `ffpa_byz_public_law_pillar_bar_v1_delta_7_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_7_on`
- `ffpa_byz_public_law_pillar_bar_v1_delta_8_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_8_on` · `ffpa_byz_public_law_pillar_bar_v1_delta_9_off` · `ffpa_byz_public_law_pillar_bar_v1_delta_9_on`
- `ffpa_byz_public_law_pillar_bar_v1_monthly_total_off` · `ffpa_byz_public_law_pillar_bar_v1_monthly_total_on` · `ffpa_byz_public_recognition_healthy_v1_factor_1_status_no_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_1_status_yes_gate`
- `ffpa_byz_public_recognition_healthy_v1_factor_2_status_no_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_2_status_yes_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_3_status_no_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_3_status_yes_gate`
- `ffpa_byz_public_recognition_healthy_v1_factor_4_status_no_gate` · `ffpa_byz_public_recognition_healthy_v1_factor_4_status_yes_gate` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_10_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_10_on`
- `ffpa_byz_public_recognition_pillar_bar_v1_delta_11_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_11_on` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_12_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_12_on`
- `ffpa_byz_public_recognition_pillar_bar_v1_delta_13_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_13_on` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_9_off` · `ffpa_byz_public_recognition_pillar_bar_v1_delta_9_on`
- `ffpa_byz_public_recognition_pillar_bar_v1_monthly_total_off` · `ffpa_byz_public_recognition_pillar_bar_v1_monthly_total_on` · `ffpa_byz_public_two_broken_crisis_bar_delta_1_off` · `ffpa_byz_public_two_broken_crisis_bar_delta_1_on`
- `ffpa_byz_public_two_broken_crisis_bar_delta_2_off` · `ffpa_byz_public_two_broken_crisis_bar_delta_2_on` · `ffpa_byz_public_two_broken_crisis_bar_monthly_total_off` · `ffpa_byz_public_two_broken_crisis_bar_monthly_total_on`
- `ffpa_byz_public_welfare_healthy_v1_factor_1_status_no_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_1_status_yes_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_2_status_no_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_2_status_yes_gate`
- `ffpa_byz_public_welfare_healthy_v1_factor_3_status_no_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_3_status_yes_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_4_status_no_gate` · `ffpa_byz_public_welfare_healthy_v1_factor_4_status_yes_gate`
- `ffpa_byz_public_welfare_pillar_bar_v1_delta_10_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_10_on` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_11_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_11_on`
- `ffpa_byz_public_welfare_pillar_bar_v1_delta_12_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_12_on` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_13_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_13_on`
- `ffpa_byz_public_welfare_pillar_bar_v1_delta_9_off` · `ffpa_byz_public_welfare_pillar_bar_v1_delta_9_on` · `ffpa_byz_public_welfare_pillar_bar_v1_monthly_total_off` · `ffpa_byz_public_welfare_pillar_bar_v1_monthly_total_on`
- `ffpa_na_local_months_bar_v1_delta_1_off` · `ffpa_na_local_months_bar_v1_delta_1_on` · `ffpa_na_local_months_bar_v1_delta_2_off` · `ffpa_na_local_months_bar_v1_delta_2_on`
- `ffpa_na_local_months_bar_v1_monthly_total_off` · `ffpa_na_local_months_bar_v1_monthly_total_on` · `ffpa_tur_capital_famine_crisis_bar_delta_1_off` · `ffpa_tur_capital_famine_crisis_bar_delta_1_on`
- `ffpa_tur_capital_famine_crisis_bar_delta_2_off` · `ffpa_tur_capital_famine_crisis_bar_delta_2_on` · `ffpa_tur_capital_famine_crisis_bar_monthly_total_off` · `ffpa_tur_capital_famine_crisis_bar_monthly_total_on`
- `ffpa_tur_capital_reserve_bar_v1_delta_1_off` · `ffpa_tur_capital_reserve_bar_v1_delta_1_on` · `ffpa_tur_capital_reserve_bar_v1_delta_2_off` · `ffpa_tur_capital_reserve_bar_v1_delta_2_on`
- `ffpa_tur_capital_reserve_bar_v1_delta_3_off` · `ffpa_tur_capital_reserve_bar_v1_delta_3_on` · `ffpa_tur_capital_reserve_bar_v1_delta_4_off` · `ffpa_tur_capital_reserve_bar_v1_delta_4_on`
- `ffpa_tur_capital_reserve_bar_v1_delta_5_off` · `ffpa_tur_capital_reserve_bar_v1_delta_5_on` · `ffpa_tur_capital_reserve_bar_v1_delta_6_off` · `ffpa_tur_capital_reserve_bar_v1_delta_6_on`
- `ffpa_tur_capital_reserve_bar_v1_monthly_total_off` · `ffpa_tur_capital_reserve_bar_v1_monthly_total_on` · `ffpa_tur_capital_supply_crisis_bar_delta_1_off` · `ffpa_tur_capital_supply_crisis_bar_delta_1_on`
- `ffpa_tur_capital_supply_crisis_bar_delta_2_off` · `ffpa_tur_capital_supply_crisis_bar_delta_2_on` · `ffpa_tur_capital_supply_crisis_bar_monthly_total_off` · `ffpa_tur_capital_supply_crisis_bar_monthly_total_on`
- `ffpa_tur_commonwealth_administration_bar_delta_11_off` · `ffpa_tur_commonwealth_administration_bar_delta_11_on` · `ffpa_tur_commonwealth_administration_bar_delta_12_off` · `ffpa_tur_commonwealth_administration_bar_delta_12_on`
- `ffpa_tur_commonwealth_administration_bar_monthly_total_off` · `ffpa_tur_commonwealth_administration_bar_monthly_total_on` · `ffpa_tur_commonwealth_administration_conditions_factor_1_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_1_status_yes_gate`
- `ffpa_tur_commonwealth_administration_conditions_factor_2_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_2_status_yes_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_3_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_3_status_yes_gate`
- `ffpa_tur_commonwealth_administration_conditions_factor_4_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_4_status_yes_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_5_status_no_gate` · `ffpa_tur_commonwealth_administration_conditions_factor_5_status_yes_gate`
- `ffpa_tur_commonwealth_civic_bar_delta_11_off` · `ffpa_tur_commonwealth_civic_bar_delta_11_on` · `ffpa_tur_commonwealth_civic_bar_delta_12_off` · `ffpa_tur_commonwealth_civic_bar_delta_12_on`
- `ffpa_tur_commonwealth_civic_bar_monthly_total_off` · `ffpa_tur_commonwealth_civic_bar_monthly_total_on` · `ffpa_tur_commonwealth_civic_conditions_factor_1_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_1_status_yes_gate`
- `ffpa_tur_commonwealth_civic_conditions_factor_2_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_2_status_yes_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_3_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_3_status_yes_gate`
- `ffpa_tur_commonwealth_civic_conditions_factor_4_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_4_status_yes_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_5_status_no_gate` · `ffpa_tur_commonwealth_civic_conditions_factor_5_status_yes_gate`
- `ffpa_tur_commonwealth_stability_bar_delta_11_off` · `ffpa_tur_commonwealth_stability_bar_delta_11_on` · `ffpa_tur_commonwealth_stability_bar_delta_12_off` · `ffpa_tur_commonwealth_stability_bar_delta_12_on`
- `ffpa_tur_commonwealth_stability_bar_monthly_total_off` · `ffpa_tur_commonwealth_stability_bar_monthly_total_on` · `ffpa_tur_commonwealth_stability_conditions_factor_1_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_1_status_yes_gate`
- `ffpa_tur_commonwealth_stability_conditions_factor_2_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_2_status_yes_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_3_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_3_status_yes_gate`
- `ffpa_tur_commonwealth_stability_conditions_factor_4_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_4_status_yes_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_5_status_no_gate` · `ffpa_tur_commonwealth_stability_conditions_factor_5_status_yes_gate`
- `ffpa_tur_register_balance_bar_v1_delta_1_off` · `ffpa_tur_register_balance_bar_v1_delta_1_on` · `ffpa_tur_register_balance_bar_v1_delta_1_upper` · `ffpa_tur_register_balance_bar_v1_delta_2_off`
- `ffpa_tur_register_balance_bar_v1_delta_2_on` · `ffpa_tur_register_balance_bar_v1_delta_2_upper` · `ffpa_tur_register_balance_bar_v1_delta_3_off` · `ffpa_tur_register_balance_bar_v1_delta_3_on`
- `ffpa_tur_register_balance_bar_v1_delta_3_upper` · `ffpa_tur_register_balance_bar_v1_delta_4_off` · `ffpa_tur_register_balance_bar_v1_delta_4_on` · `ffpa_tur_register_balance_bar_v1_delta_4_upper`
- `ffpa_tur_register_balance_bar_v1_delta_5_off` · `ffpa_tur_register_balance_bar_v1_delta_5_on` · `ffpa_tur_register_balance_bar_v1_delta_5_upper` · `ffpa_tur_register_balance_bar_v1_delta_6_off`
- `ffpa_tur_register_balance_bar_v1_delta_6_on` · `ffpa_tur_register_balance_bar_v1_delta_6_upper` · `ffpa_tur_register_balance_bar_v1_delta_7_off` · `ffpa_tur_register_balance_bar_v1_delta_7_on`
- `ffpa_tur_register_balance_bar_v1_delta_7_upper` · `ffpa_tur_register_balance_bar_v1_monthly_total_off` · `ffpa_tur_register_balance_bar_v1_monthly_total_on` · `ffpa_tur_register_balance_bar_v1_monthly_total_upper`
- `ffpa_tur_register_high_crisis_bar_delta_1_off` · `ffpa_tur_register_high_crisis_bar_delta_1_on` · `ffpa_tur_register_high_crisis_bar_delta_2_off` · `ffpa_tur_register_high_crisis_bar_delta_2_on`
- `ffpa_tur_register_high_crisis_bar_monthly_total_off` · `ffpa_tur_register_high_crisis_bar_monthly_total_on` · `ffpa_tur_register_low_crisis_bar_delta_1_off` · `ffpa_tur_register_low_crisis_bar_delta_1_on`
- `ffpa_tur_register_low_crisis_bar_delta_2_off` · `ffpa_tur_register_low_crisis_bar_delta_2_on` · `ffpa_tur_register_low_crisis_bar_monthly_total_off` · `ffpa_tur_register_low_crisis_bar_monthly_total_on`
- `ffpa_ui_halved` · `ffpa_ui_unscaled` · `ffpa_usa_gov_credit_bar_delta_1_off` · `ffpa_usa_gov_credit_bar_delta_1_on`
- `ffpa_usa_gov_credit_bar_delta_2_off` · `ffpa_usa_gov_credit_bar_delta_2_on` · `ffpa_usa_gov_credit_bar_delta_3_off` · `ffpa_usa_gov_credit_bar_delta_3_on`
- `ffpa_usa_gov_credit_bar_delta_4_off` · `ffpa_usa_gov_credit_bar_delta_4_on` · `ffpa_usa_gov_credit_bar_delta_5_off` · `ffpa_usa_gov_credit_bar_delta_5_on`
- `ffpa_usa_gov_credit_bar_delta_8_off` · `ffpa_usa_gov_credit_bar_delta_8_on` · `ffpa_usa_gov_credit_bar_delta_9_off` · `ffpa_usa_gov_credit_bar_delta_9_on`
- `ffpa_usa_gov_credit_bar_monthly_total_off` · `ffpa_usa_gov_credit_bar_monthly_total_on` · `ffpa_usa_gov_credit_crisis_bar_delta_1_off` · `ffpa_usa_gov_credit_crisis_bar_delta_1_on`
- `ffpa_usa_gov_credit_crisis_bar_delta_2_off` · `ffpa_usa_gov_credit_crisis_bar_delta_2_on` · `ffpa_usa_gov_credit_crisis_bar_monthly_total_off` · `ffpa_usa_gov_credit_crisis_bar_monthly_total_on`
- `ffpa_usa_gov_risk_bar_delta_1_off` · `ffpa_usa_gov_risk_bar_delta_1_on` · `ffpa_usa_gov_risk_bar_delta_2_off` · `ffpa_usa_gov_risk_bar_delta_2_on`
- `ffpa_usa_gov_risk_bar_delta_3_off` · `ffpa_usa_gov_risk_bar_delta_3_on` · `ffpa_usa_gov_risk_bar_delta_4_off` · `ffpa_usa_gov_risk_bar_delta_4_on`
- `ffpa_usa_gov_risk_bar_delta_5_off` · `ffpa_usa_gov_risk_bar_delta_5_on` · `ffpa_usa_gov_risk_bar_delta_6_off` · `ffpa_usa_gov_risk_bar_delta_6_on`
- `ffpa_usa_gov_risk_bar_delta_7_off` · `ffpa_usa_gov_risk_bar_delta_7_on` · `ffpa_usa_gov_risk_bar_monthly_total_off` · `ffpa_usa_gov_risk_bar_monthly_total_on`
- `ffpa_usa_gov_risk_crisis_bar_delta_1_off` · `ffpa_usa_gov_risk_crisis_bar_delta_1_on` · `ffpa_usa_gov_risk_crisis_bar_delta_2_off` · `ffpa_usa_gov_risk_crisis_bar_delta_2_on`
- `ffpa_usa_gov_risk_crisis_bar_monthly_total_off` · `ffpa_usa_gov_risk_crisis_bar_monthly_total_on` · `ffpa_usa_industry_months_bar_v1_delta_1_off` · `ffpa_usa_industry_months_bar_v1_delta_1_on`
- `ffpa_usa_industry_months_bar_v1_delta_2_off` · `ffpa_usa_industry_months_bar_v1_delta_2_on` · `ffpa_usa_industry_months_bar_v1_monthly_total_off` · `ffpa_usa_industry_months_bar_v1_monthly_total_on`
- `ffpa_usa_market_months_bar_v1_delta_1_off` · `ffpa_usa_market_months_bar_v1_delta_1_on` · `ffpa_usa_market_months_bar_v1_delta_2_off` · `ffpa_usa_market_months_bar_v1_delta_2_on`
- `ffpa_usa_market_months_bar_v1_monthly_total_off` · `ffpa_usa_market_months_bar_v1_monthly_total_on` · `ffpa_usa_political_months_bar_v1_delta_1_off` · `ffpa_usa_political_months_bar_v1_delta_1_on`
- `ffpa_usa_political_months_bar_v1_delta_2_off` · `ffpa_usa_political_months_bar_v1_delta_2_on` · `ffpa_usa_political_months_bar_v1_monthly_total_off` · `ffpa_usa_political_months_bar_v1_monthly_total_on`

### `common/scripted_guis/ffpa_regional_development_cmf.txt`

- `ffpa_adriatic_arsenals_cmf_project_entry_state_dalmatia_no` · `ffpa_adriatic_arsenals_cmf_project_entry_state_dalmatia_yes` · `ffpa_adriatic_arsenals_cmf_project_entry_state_istria_no` · `ffpa_adriatic_arsenals_cmf_project_entry_state_istria_yes`
- `ffpa_adriatic_arsenals_cmf_project_entry_state_venetia_no` · `ffpa_adriatic_arsenals_cmf_project_entry_state_venetia_yes` · `ffpa_adriatic_arsenals_cmf_project_missing_state_dalmatia` · `ffpa_adriatic_arsenals_cmf_project_missing_state_istria`
- `ffpa_adriatic_arsenals_cmf_project_missing_state_venetia` · `ffpa_adriatic_arsenals_cmf_project_state_dalmatia_building_port_no` · `ffpa_adriatic_arsenals_cmf_project_state_dalmatia_building_port_yes` · `ffpa_adriatic_arsenals_cmf_project_state_dalmatia_market_access_no`
- `ffpa_adriatic_arsenals_cmf_project_state_dalmatia_market_access_yes` · `ffpa_adriatic_arsenals_cmf_project_state_dalmatia_turmoil_no` · `ffpa_adriatic_arsenals_cmf_project_state_dalmatia_turmoil_yes` · `ffpa_adriatic_arsenals_cmf_project_state_istria_building_port_no`
- `ffpa_adriatic_arsenals_cmf_project_state_istria_building_port_yes` · `ffpa_adriatic_arsenals_cmf_project_state_istria_market_access_no` · `ffpa_adriatic_arsenals_cmf_project_state_istria_market_access_yes` · `ffpa_adriatic_arsenals_cmf_project_state_istria_turmoil_no`
- `ffpa_adriatic_arsenals_cmf_project_state_istria_turmoil_yes` · `ffpa_adriatic_arsenals_cmf_project_state_venetia_building_port_no` · `ffpa_adriatic_arsenals_cmf_project_state_venetia_building_port_yes` · `ffpa_adriatic_arsenals_cmf_project_state_venetia_building_power_plant_no`
- `ffpa_adriatic_arsenals_cmf_project_state_venetia_building_power_plant_yes` · `ffpa_adriatic_arsenals_cmf_project_state_venetia_building_railway_no` · `ffpa_adriatic_arsenals_cmf_project_state_venetia_building_railway_yes` · `ffpa_adriatic_arsenals_cmf_project_state_venetia_building_shipyard_no`
- `ffpa_adriatic_arsenals_cmf_project_state_venetia_building_shipyard_yes` · `ffpa_adriatic_arsenals_cmf_project_state_venetia_market_access_no` · `ffpa_adriatic_arsenals_cmf_project_state_venetia_market_access_yes` · `ffpa_adriatic_arsenals_cmf_project_state_venetia_turmoil_no`
- `ffpa_adriatic_arsenals_cmf_project_state_venetia_turmoil_yes` · `ffpa_aegean_maritime_network_cmf_project_entry_state_attica_no` · `ffpa_aegean_maritime_network_cmf_project_entry_state_attica_yes` · `ffpa_aegean_maritime_network_cmf_project_entry_state_crete_no`
- `ffpa_aegean_maritime_network_cmf_project_entry_state_crete_yes` · `ffpa_aegean_maritime_network_cmf_project_entry_state_east_aegean_islands_no` · `ffpa_aegean_maritime_network_cmf_project_entry_state_east_aegean_islands_yes` · `ffpa_aegean_maritime_network_cmf_project_entry_state_ionian_islands_no`
- `ffpa_aegean_maritime_network_cmf_project_entry_state_ionian_islands_yes` · `ffpa_aegean_maritime_network_cmf_project_entry_state_west_aegean_islands_no` · `ffpa_aegean_maritime_network_cmf_project_entry_state_west_aegean_islands_yes` · `ffpa_aegean_maritime_network_cmf_project_missing_state_attica`
- `ffpa_aegean_maritime_network_cmf_project_missing_state_crete` · `ffpa_aegean_maritime_network_cmf_project_missing_state_east_aegean_islands` · `ffpa_aegean_maritime_network_cmf_project_missing_state_ionian_islands` · `ffpa_aegean_maritime_network_cmf_project_missing_state_west_aegean_islands`
- `ffpa_aegean_maritime_network_cmf_project_state_attica_building_port_no` · `ffpa_aegean_maritime_network_cmf_project_state_attica_building_port_yes` · `ffpa_aegean_maritime_network_cmf_project_state_attica_building_railway_no` · `ffpa_aegean_maritime_network_cmf_project_state_attica_building_railway_yes`
- `ffpa_aegean_maritime_network_cmf_project_state_attica_building_shipyard_no` · `ffpa_aegean_maritime_network_cmf_project_state_attica_building_shipyard_yes` · `ffpa_aegean_maritime_network_cmf_project_state_attica_market_access_no` · `ffpa_aegean_maritime_network_cmf_project_state_attica_market_access_yes`
- `ffpa_aegean_maritime_network_cmf_project_state_attica_turmoil_no` · `ffpa_aegean_maritime_network_cmf_project_state_attica_turmoil_yes` · `ffpa_aegean_maritime_network_cmf_project_state_crete_building_port_no` · `ffpa_aegean_maritime_network_cmf_project_state_crete_building_port_yes`
- `ffpa_aegean_maritime_network_cmf_project_state_crete_market_access_no` · `ffpa_aegean_maritime_network_cmf_project_state_crete_market_access_yes` · `ffpa_aegean_maritime_network_cmf_project_state_crete_turmoil_no` · `ffpa_aegean_maritime_network_cmf_project_state_crete_turmoil_yes`
- `ffpa_aegean_maritime_network_cmf_project_state_east_aegean_islands_building_port_no` · `ffpa_aegean_maritime_network_cmf_project_state_east_aegean_islands_building_port_yes` · `ffpa_aegean_maritime_network_cmf_project_state_east_aegean_islands_market_access_no` · `ffpa_aegean_maritime_network_cmf_project_state_east_aegean_islands_market_access_yes`
- `ffpa_aegean_maritime_network_cmf_project_state_east_aegean_islands_turmoil_no` · `ffpa_aegean_maritime_network_cmf_project_state_east_aegean_islands_turmoil_yes` · `ffpa_aegean_maritime_network_cmf_project_state_ionian_islands_building_port_no` · `ffpa_aegean_maritime_network_cmf_project_state_ionian_islands_building_port_yes`
- `ffpa_aegean_maritime_network_cmf_project_state_ionian_islands_market_access_no` · `ffpa_aegean_maritime_network_cmf_project_state_ionian_islands_market_access_yes` · `ffpa_aegean_maritime_network_cmf_project_state_ionian_islands_turmoil_no` · `ffpa_aegean_maritime_network_cmf_project_state_ionian_islands_turmoil_yes`
- `ffpa_aegean_maritime_network_cmf_project_state_west_aegean_islands_building_port_no` · `ffpa_aegean_maritime_network_cmf_project_state_west_aegean_islands_building_port_yes` · `ffpa_aegean_maritime_network_cmf_project_state_west_aegean_islands_market_access_no` · `ffpa_aegean_maritime_network_cmf_project_state_west_aegean_islands_market_access_yes`
- `ffpa_aegean_maritime_network_cmf_project_state_west_aegean_islands_turmoil_no` · `ffpa_aegean_maritime_network_cmf_project_state_west_aegean_islands_turmoil_yes` · `ffpa_alexandria_sinai_axis_cmf_project_entry_state_lower_egypt_no` · `ffpa_alexandria_sinai_axis_cmf_project_entry_state_lower_egypt_yes`
- `ffpa_alexandria_sinai_axis_cmf_project_entry_state_matruh_no` · `ffpa_alexandria_sinai_axis_cmf_project_entry_state_matruh_yes` · `ffpa_alexandria_sinai_axis_cmf_project_entry_state_sinai_no` · `ffpa_alexandria_sinai_axis_cmf_project_entry_state_sinai_yes`
- `ffpa_alexandria_sinai_axis_cmf_project_missing_state_lower_egypt` · `ffpa_alexandria_sinai_axis_cmf_project_missing_state_matruh` · `ffpa_alexandria_sinai_axis_cmf_project_missing_state_sinai` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_government_administration_no`
- `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_government_administration_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_port_no` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_port_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_power_plant_no`
- `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_power_plant_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_railway_no` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_railway_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_shipyard_no`
- `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_building_shipyard_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_market_access_no` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_market_access_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_turmoil_no`
- `ffpa_alexandria_sinai_axis_cmf_project_state_lower_egypt_turmoil_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_matruh_building_port_no` · `ffpa_alexandria_sinai_axis_cmf_project_state_matruh_building_port_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_matruh_market_access_no`
- `ffpa_alexandria_sinai_axis_cmf_project_state_matruh_market_access_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_matruh_turmoil_no` · `ffpa_alexandria_sinai_axis_cmf_project_state_matruh_turmoil_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_sinai_building_port_no`
- `ffpa_alexandria_sinai_axis_cmf_project_state_sinai_building_port_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_sinai_market_access_no` · `ffpa_alexandria_sinai_axis_cmf_project_state_sinai_market_access_yes` · `ffpa_alexandria_sinai_axis_cmf_project_state_sinai_turmoil_no`
- `ffpa_alexandria_sinai_axis_cmf_project_state_sinai_turmoil_yes` · `ffpa_anatolian_trunk_lines_cmf_project_entry_state_adana_no` · `ffpa_anatolian_trunk_lines_cmf_project_entry_state_adana_yes` · `ffpa_anatolian_trunk_lines_cmf_project_entry_state_ankara_no`
- `ffpa_anatolian_trunk_lines_cmf_project_entry_state_ankara_yes` · `ffpa_anatolian_trunk_lines_cmf_project_entry_state_hudavendigar_no` · `ffpa_anatolian_trunk_lines_cmf_project_entry_state_hudavendigar_yes` · `ffpa_anatolian_trunk_lines_cmf_project_entry_state_konya_no`
- `ffpa_anatolian_trunk_lines_cmf_project_entry_state_konya_yes` · `ffpa_anatolian_trunk_lines_cmf_project_missing_state_adana` · `ffpa_anatolian_trunk_lines_cmf_project_missing_state_ankara` · `ffpa_anatolian_trunk_lines_cmf_project_missing_state_hudavendigar`
- `ffpa_anatolian_trunk_lines_cmf_project_missing_state_konya` · `ffpa_anatolian_trunk_lines_cmf_project_state_adana_building_railway_no` · `ffpa_anatolian_trunk_lines_cmf_project_state_adana_building_railway_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_adana_market_access_no`
- `ffpa_anatolian_trunk_lines_cmf_project_state_adana_market_access_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_adana_turmoil_no` · `ffpa_anatolian_trunk_lines_cmf_project_state_adana_turmoil_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_ankara_building_railway_no`
- `ffpa_anatolian_trunk_lines_cmf_project_state_ankara_building_railway_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_ankara_market_access_no` · `ffpa_anatolian_trunk_lines_cmf_project_state_ankara_market_access_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_ankara_turmoil_no`
- `ffpa_anatolian_trunk_lines_cmf_project_state_ankara_turmoil_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_building_government_administration_no` · `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_building_government_administration_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_building_power_plant_no`
- `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_building_power_plant_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_building_railway_no` · `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_building_railway_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_market_access_no`
- `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_market_access_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_turmoil_no` · `ffpa_anatolian_trunk_lines_cmf_project_state_hudavendigar_turmoil_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_konya_building_railway_no`
- `ffpa_anatolian_trunk_lines_cmf_project_state_konya_building_railway_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_konya_market_access_no` · `ffpa_anatolian_trunk_lines_cmf_project_state_konya_market_access_yes` · `ffpa_anatolian_trunk_lines_cmf_project_state_konya_turmoil_no`
- `ffpa_anatolian_trunk_lines_cmf_project_state_konya_turmoil_yes` · `ffpa_danube_thrace_corridor_cmf_project_entry_state_bulgaria_no` · `ffpa_danube_thrace_corridor_cmf_project_entry_state_bulgaria_yes` · `ffpa_danube_thrace_corridor_cmf_project_entry_state_dobrudja_no`
- `ffpa_danube_thrace_corridor_cmf_project_entry_state_dobrudja_yes` · `ffpa_danube_thrace_corridor_cmf_project_entry_state_northern_thrace_no` · `ffpa_danube_thrace_corridor_cmf_project_entry_state_northern_thrace_yes` · `ffpa_danube_thrace_corridor_cmf_project_missing_state_bulgaria`
- `ffpa_danube_thrace_corridor_cmf_project_missing_state_dobrudja` · `ffpa_danube_thrace_corridor_cmf_project_missing_state_northern_thrace` · `ffpa_danube_thrace_corridor_cmf_project_state_bulgaria_building_railway_no` · `ffpa_danube_thrace_corridor_cmf_project_state_bulgaria_building_railway_yes`
- `ffpa_danube_thrace_corridor_cmf_project_state_bulgaria_market_access_no` · `ffpa_danube_thrace_corridor_cmf_project_state_bulgaria_market_access_yes` · `ffpa_danube_thrace_corridor_cmf_project_state_bulgaria_turmoil_no` · `ffpa_danube_thrace_corridor_cmf_project_state_bulgaria_turmoil_yes`
- `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_building_government_administration_no` · `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_building_government_administration_yes` · `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_building_port_no` · `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_building_port_yes`
- `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_building_railway_no` · `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_building_railway_yes` · `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_market_access_no` · `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_market_access_yes`
- `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_turmoil_no` · `ffpa_danube_thrace_corridor_cmf_project_state_dobrudja_turmoil_yes` · `ffpa_danube_thrace_corridor_cmf_project_state_northern_thrace_building_railway_no` · `ffpa_danube_thrace_corridor_cmf_project_state_northern_thrace_building_railway_yes`
- `ffpa_danube_thrace_corridor_cmf_project_state_northern_thrace_market_access_no` · `ffpa_danube_thrace_corridor_cmf_project_state_northern_thrace_market_access_yes` · `ffpa_danube_thrace_corridor_cmf_project_state_northern_thrace_turmoil_no` · `ffpa_danube_thrace_corridor_cmf_project_state_northern_thrace_turmoil_yes`
- `ffpa_ifriqiya_coastal_network_cmf_project_entry_state_libya_no` · `ffpa_ifriqiya_coastal_network_cmf_project_entry_state_libya_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_entry_state_tripoli_no` · `ffpa_ifriqiya_coastal_network_cmf_project_entry_state_tripoli_yes`
- `ffpa_ifriqiya_coastal_network_cmf_project_entry_state_tunisia_no` · `ffpa_ifriqiya_coastal_network_cmf_project_entry_state_tunisia_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_missing_state_libya` · `ffpa_ifriqiya_coastal_network_cmf_project_missing_state_tripoli`
- `ffpa_ifriqiya_coastal_network_cmf_project_missing_state_tunisia` · `ffpa_ifriqiya_coastal_network_cmf_project_state_libya_building_port_no` · `ffpa_ifriqiya_coastal_network_cmf_project_state_libya_building_port_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_libya_market_access_no`
- `ffpa_ifriqiya_coastal_network_cmf_project_state_libya_market_access_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_libya_turmoil_no` · `ffpa_ifriqiya_coastal_network_cmf_project_state_libya_turmoil_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tripoli_building_port_no`
- `ffpa_ifriqiya_coastal_network_cmf_project_state_tripoli_building_port_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tripoli_market_access_no` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tripoli_market_access_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tripoli_turmoil_no`
- `ffpa_ifriqiya_coastal_network_cmf_project_state_tripoli_turmoil_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_building_government_administration_no` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_building_government_administration_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_building_port_no`
- `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_building_port_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_building_railway_no` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_building_railway_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_market_access_no`
- `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_market_access_yes` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_turmoil_no` · `ffpa_ifriqiya_coastal_network_cmf_project_state_tunisia_turmoil_yes` · `ffpa_italian_urban_axis_cmf_project_entry_state_emilia_no`
- `ffpa_italian_urban_axis_cmf_project_entry_state_emilia_yes` · `ffpa_italian_urban_axis_cmf_project_entry_state_lazio_no` · `ffpa_italian_urban_axis_cmf_project_entry_state_lazio_yes` · `ffpa_italian_urban_axis_cmf_project_entry_state_lombardy_no`
- `ffpa_italian_urban_axis_cmf_project_entry_state_lombardy_yes` · `ffpa_italian_urban_axis_cmf_project_entry_state_piedmont_no` · `ffpa_italian_urban_axis_cmf_project_entry_state_piedmont_yes` · `ffpa_italian_urban_axis_cmf_project_entry_state_romagna_no`
- `ffpa_italian_urban_axis_cmf_project_entry_state_romagna_yes` · `ffpa_italian_urban_axis_cmf_project_entry_state_tuscany_no` · `ffpa_italian_urban_axis_cmf_project_entry_state_tuscany_yes` · `ffpa_italian_urban_axis_cmf_project_missing_state_emilia`
- `ffpa_italian_urban_axis_cmf_project_missing_state_lazio` · `ffpa_italian_urban_axis_cmf_project_missing_state_lombardy` · `ffpa_italian_urban_axis_cmf_project_missing_state_piedmont` · `ffpa_italian_urban_axis_cmf_project_missing_state_romagna`
- `ffpa_italian_urban_axis_cmf_project_missing_state_tuscany` · `ffpa_italian_urban_axis_cmf_project_state_emilia_building_railway_no` · `ffpa_italian_urban_axis_cmf_project_state_emilia_building_railway_yes` · `ffpa_italian_urban_axis_cmf_project_state_emilia_market_access_no`
- `ffpa_italian_urban_axis_cmf_project_state_emilia_market_access_yes` · `ffpa_italian_urban_axis_cmf_project_state_emilia_turmoil_no` · `ffpa_italian_urban_axis_cmf_project_state_emilia_turmoil_yes` · `ffpa_italian_urban_axis_cmf_project_state_lazio_building_railway_no`
- `ffpa_italian_urban_axis_cmf_project_state_lazio_building_railway_yes` · `ffpa_italian_urban_axis_cmf_project_state_lazio_market_access_no` · `ffpa_italian_urban_axis_cmf_project_state_lazio_market_access_yes` · `ffpa_italian_urban_axis_cmf_project_state_lazio_turmoil_no`
- `ffpa_italian_urban_axis_cmf_project_state_lazio_turmoil_yes` · `ffpa_italian_urban_axis_cmf_project_state_lombardy_building_government_administration_no` · `ffpa_italian_urban_axis_cmf_project_state_lombardy_building_government_administration_yes` · `ffpa_italian_urban_axis_cmf_project_state_lombardy_building_motor_industry_no`
- `ffpa_italian_urban_axis_cmf_project_state_lombardy_building_motor_industry_yes` · `ffpa_italian_urban_axis_cmf_project_state_lombardy_building_power_plant_no` · `ffpa_italian_urban_axis_cmf_project_state_lombardy_building_power_plant_yes` · `ffpa_italian_urban_axis_cmf_project_state_lombardy_building_railway_no`
- `ffpa_italian_urban_axis_cmf_project_state_lombardy_building_railway_yes` · `ffpa_italian_urban_axis_cmf_project_state_lombardy_market_access_no` · `ffpa_italian_urban_axis_cmf_project_state_lombardy_market_access_yes` · `ffpa_italian_urban_axis_cmf_project_state_lombardy_turmoil_no`
- `ffpa_italian_urban_axis_cmf_project_state_lombardy_turmoil_yes` · `ffpa_italian_urban_axis_cmf_project_state_piedmont_building_railway_no` · `ffpa_italian_urban_axis_cmf_project_state_piedmont_building_railway_yes` · `ffpa_italian_urban_axis_cmf_project_state_piedmont_market_access_no`
- `ffpa_italian_urban_axis_cmf_project_state_piedmont_market_access_yes` · `ffpa_italian_urban_axis_cmf_project_state_piedmont_turmoil_no` · `ffpa_italian_urban_axis_cmf_project_state_piedmont_turmoil_yes` · `ffpa_italian_urban_axis_cmf_project_state_romagna_building_railway_no`
- `ffpa_italian_urban_axis_cmf_project_state_romagna_building_railway_yes` · `ffpa_italian_urban_axis_cmf_project_state_romagna_market_access_no` · `ffpa_italian_urban_axis_cmf_project_state_romagna_market_access_yes` · `ffpa_italian_urban_axis_cmf_project_state_romagna_turmoil_no`
- `ffpa_italian_urban_axis_cmf_project_state_romagna_turmoil_yes` · `ffpa_italian_urban_axis_cmf_project_state_tuscany_building_railway_no` · `ffpa_italian_urban_axis_cmf_project_state_tuscany_building_railway_yes` · `ffpa_italian_urban_axis_cmf_project_state_tuscany_market_access_no`
- `ffpa_italian_urban_axis_cmf_project_state_tuscany_market_access_yes` · `ffpa_italian_urban_axis_cmf_project_state_tuscany_turmoil_no` · `ffpa_italian_urban_axis_cmf_project_state_tuscany_turmoil_yes` · `ffpa_levant_trade_corridor_cmf_project_entry_state_aleppo_no`
- `ffpa_levant_trade_corridor_cmf_project_entry_state_aleppo_yes` · `ffpa_levant_trade_corridor_cmf_project_entry_state_lebanon_no` · `ffpa_levant_trade_corridor_cmf_project_entry_state_lebanon_yes` · `ffpa_levant_trade_corridor_cmf_project_entry_state_palestine_no`
- `ffpa_levant_trade_corridor_cmf_project_entry_state_palestine_yes` · `ffpa_levant_trade_corridor_cmf_project_entry_state_syria_no` · `ffpa_levant_trade_corridor_cmf_project_entry_state_syria_yes` · `ffpa_levant_trade_corridor_cmf_project_missing_state_aleppo`
- `ffpa_levant_trade_corridor_cmf_project_missing_state_lebanon` · `ffpa_levant_trade_corridor_cmf_project_missing_state_palestine` · `ffpa_levant_trade_corridor_cmf_project_missing_state_syria` · `ffpa_levant_trade_corridor_cmf_project_state_aleppo_building_railway_no`
- `ffpa_levant_trade_corridor_cmf_project_state_aleppo_building_railway_yes` · `ffpa_levant_trade_corridor_cmf_project_state_aleppo_market_access_no` · `ffpa_levant_trade_corridor_cmf_project_state_aleppo_market_access_yes` · `ffpa_levant_trade_corridor_cmf_project_state_aleppo_turmoil_no`
- `ffpa_levant_trade_corridor_cmf_project_state_aleppo_turmoil_yes` · `ffpa_levant_trade_corridor_cmf_project_state_lebanon_building_government_administration_no` · `ffpa_levant_trade_corridor_cmf_project_state_lebanon_building_government_administration_yes` · `ffpa_levant_trade_corridor_cmf_project_state_lebanon_building_port_no`
- `ffpa_levant_trade_corridor_cmf_project_state_lebanon_building_port_yes` · `ffpa_levant_trade_corridor_cmf_project_state_lebanon_building_railway_no` · `ffpa_levant_trade_corridor_cmf_project_state_lebanon_building_railway_yes` · `ffpa_levant_trade_corridor_cmf_project_state_lebanon_market_access_no`
- `ffpa_levant_trade_corridor_cmf_project_state_lebanon_market_access_yes` · `ffpa_levant_trade_corridor_cmf_project_state_lebanon_turmoil_no` · `ffpa_levant_trade_corridor_cmf_project_state_lebanon_turmoil_yes` · `ffpa_levant_trade_corridor_cmf_project_state_palestine_building_railway_no`
- `ffpa_levant_trade_corridor_cmf_project_state_palestine_building_railway_yes` · `ffpa_levant_trade_corridor_cmf_project_state_palestine_market_access_no` · `ffpa_levant_trade_corridor_cmf_project_state_palestine_market_access_yes` · `ffpa_levant_trade_corridor_cmf_project_state_palestine_turmoil_no`
- `ffpa_levant_trade_corridor_cmf_project_state_palestine_turmoil_yes` · `ffpa_levant_trade_corridor_cmf_project_state_syria_building_railway_no` · `ffpa_levant_trade_corridor_cmf_project_state_syria_building_railway_yes` · `ffpa_levant_trade_corridor_cmf_project_state_syria_market_access_no`
- `ffpa_levant_trade_corridor_cmf_project_state_syria_market_access_yes` · `ffpa_levant_trade_corridor_cmf_project_state_syria_turmoil_no` · `ffpa_levant_trade_corridor_cmf_project_state_syria_turmoil_yes` · `ffpa_mauretanian_coastal_road_cmf_project_entry_state_al_rif_no`
- `ffpa_mauretanian_coastal_road_cmf_project_entry_state_al_rif_yes` · `ffpa_mauretanian_coastal_road_cmf_project_entry_state_algiers_no` · `ffpa_mauretanian_coastal_road_cmf_project_entry_state_algiers_yes` · `ffpa_mauretanian_coastal_road_cmf_project_entry_state_constantine_no`
- `ffpa_mauretanian_coastal_road_cmf_project_entry_state_constantine_yes` · `ffpa_mauretanian_coastal_road_cmf_project_missing_state_al_rif` · `ffpa_mauretanian_coastal_road_cmf_project_missing_state_algiers` · `ffpa_mauretanian_coastal_road_cmf_project_missing_state_constantine`
- `ffpa_mauretanian_coastal_road_cmf_project_state_al_rif_building_port_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_al_rif_building_port_yes` · `ffpa_mauretanian_coastal_road_cmf_project_state_al_rif_market_access_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_al_rif_market_access_yes`
- `ffpa_mauretanian_coastal_road_cmf_project_state_al_rif_turmoil_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_al_rif_turmoil_yes` · `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_building_government_administration_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_building_government_administration_yes`
- `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_building_port_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_building_port_yes` · `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_building_railway_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_building_railway_yes`
- `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_market_access_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_market_access_yes` · `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_turmoil_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_algiers_turmoil_yes`
- `ffpa_mauretanian_coastal_road_cmf_project_state_constantine_building_port_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_constantine_building_port_yes` · `ffpa_mauretanian_coastal_road_cmf_project_state_constantine_market_access_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_constantine_market_access_yes`
- `ffpa_mauretanian_coastal_road_cmf_project_state_constantine_turmoil_no` · `ffpa_mauretanian_coastal_road_cmf_project_state_constantine_turmoil_yes` · `ffpa_mesopotamian_waterworks_cmf_project_entry_state_baghdad_no` · `ffpa_mesopotamian_waterworks_cmf_project_entry_state_baghdad_yes`
- `ffpa_mesopotamian_waterworks_cmf_project_entry_state_basra_no` · `ffpa_mesopotamian_waterworks_cmf_project_entry_state_basra_yes` · `ffpa_mesopotamian_waterworks_cmf_project_entry_state_deir_ez_zor_no` · `ffpa_mesopotamian_waterworks_cmf_project_entry_state_deir_ez_zor_yes`
- `ffpa_mesopotamian_waterworks_cmf_project_entry_state_mosul_no` · `ffpa_mesopotamian_waterworks_cmf_project_entry_state_mosul_yes` · `ffpa_mesopotamian_waterworks_cmf_project_missing_state_baghdad` · `ffpa_mesopotamian_waterworks_cmf_project_missing_state_basra`
- `ffpa_mesopotamian_waterworks_cmf_project_missing_state_deir_ez_zor` · `ffpa_mesopotamian_waterworks_cmf_project_missing_state_mosul` · `ffpa_mesopotamian_waterworks_cmf_project_state_baghdad_building_railway_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_baghdad_building_railway_yes`
- `ffpa_mesopotamian_waterworks_cmf_project_state_baghdad_market_access_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_baghdad_market_access_yes` · `ffpa_mesopotamian_waterworks_cmf_project_state_baghdad_turmoil_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_baghdad_turmoil_yes`
- `ffpa_mesopotamian_waterworks_cmf_project_state_basra_building_food_industry_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_basra_building_food_industry_yes` · `ffpa_mesopotamian_waterworks_cmf_project_state_basra_building_port_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_basra_building_port_yes`
- `ffpa_mesopotamian_waterworks_cmf_project_state_basra_building_power_plant_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_basra_building_power_plant_yes` · `ffpa_mesopotamian_waterworks_cmf_project_state_basra_building_railway_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_basra_building_railway_yes`
- `ffpa_mesopotamian_waterworks_cmf_project_state_basra_market_access_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_basra_market_access_yes` · `ffpa_mesopotamian_waterworks_cmf_project_state_basra_turmoil_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_basra_turmoil_yes`
- `ffpa_mesopotamian_waterworks_cmf_project_state_deir_ez_zor_building_railway_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_deir_ez_zor_building_railway_yes` · `ffpa_mesopotamian_waterworks_cmf_project_state_deir_ez_zor_market_access_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_deir_ez_zor_market_access_yes`
- `ffpa_mesopotamian_waterworks_cmf_project_state_deir_ez_zor_turmoil_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_deir_ez_zor_turmoil_yes` · `ffpa_mesopotamian_waterworks_cmf_project_state_mosul_building_railway_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_mosul_building_railway_yes`
- `ffpa_mesopotamian_waterworks_cmf_project_state_mosul_market_access_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_mosul_market_access_yes` · `ffpa_mesopotamian_waterworks_cmf_project_state_mosul_turmoil_no` · `ffpa_mesopotamian_waterworks_cmf_project_state_mosul_turmoil_yes`
- `ffpa_nile_works_cmf_project_entry_state_lower_egypt_no` · `ffpa_nile_works_cmf_project_entry_state_lower_egypt_yes` · `ffpa_nile_works_cmf_project_entry_state_middle_egypt_no` · `ffpa_nile_works_cmf_project_entry_state_middle_egypt_yes`
- `ffpa_nile_works_cmf_project_entry_state_upper_egypt_no` · `ffpa_nile_works_cmf_project_entry_state_upper_egypt_yes` · `ffpa_nile_works_cmf_project_missing_state_lower_egypt` · `ffpa_nile_works_cmf_project_missing_state_middle_egypt`
- `ffpa_nile_works_cmf_project_missing_state_upper_egypt` · `ffpa_nile_works_cmf_project_state_lower_egypt_building_food_industry_no` · `ffpa_nile_works_cmf_project_state_lower_egypt_building_food_industry_yes` · `ffpa_nile_works_cmf_project_state_lower_egypt_building_government_administration_no`
- `ffpa_nile_works_cmf_project_state_lower_egypt_building_government_administration_yes` · `ffpa_nile_works_cmf_project_state_lower_egypt_building_power_plant_no` · `ffpa_nile_works_cmf_project_state_lower_egypt_building_power_plant_yes` · `ffpa_nile_works_cmf_project_state_lower_egypt_building_railway_no`
- `ffpa_nile_works_cmf_project_state_lower_egypt_building_railway_yes` · `ffpa_nile_works_cmf_project_state_lower_egypt_market_access_no` · `ffpa_nile_works_cmf_project_state_lower_egypt_market_access_yes` · `ffpa_nile_works_cmf_project_state_lower_egypt_turmoil_no`
- `ffpa_nile_works_cmf_project_state_lower_egypt_turmoil_yes` · `ffpa_nile_works_cmf_project_state_middle_egypt_building_railway_no` · `ffpa_nile_works_cmf_project_state_middle_egypt_building_railway_yes` · `ffpa_nile_works_cmf_project_state_middle_egypt_market_access_no`
- `ffpa_nile_works_cmf_project_state_middle_egypt_market_access_yes` · `ffpa_nile_works_cmf_project_state_middle_egypt_turmoil_no` · `ffpa_nile_works_cmf_project_state_middle_egypt_turmoil_yes` · `ffpa_nile_works_cmf_project_state_upper_egypt_building_railway_no`
- `ffpa_nile_works_cmf_project_state_upper_egypt_building_railway_yes` · `ffpa_nile_works_cmf_project_state_upper_egypt_market_access_no` · `ffpa_nile_works_cmf_project_state_upper_egypt_market_access_yes` · `ffpa_nile_works_cmf_project_state_upper_egypt_turmoil_no`
- `ffpa_nile_works_cmf_project_state_upper_egypt_turmoil_yes` · `ffpa_region_cmf_state_met` · `ffpa_region_cmf_state_unmet` · `ffpa_southern_italian_harbors_cmf_project_entry_state_apulia_no`
- `ffpa_southern_italian_harbors_cmf_project_entry_state_apulia_yes` · `ffpa_southern_italian_harbors_cmf_project_entry_state_calabria_no` · `ffpa_southern_italian_harbors_cmf_project_entry_state_calabria_yes` · `ffpa_southern_italian_harbors_cmf_project_entry_state_campania_no`
- `ffpa_southern_italian_harbors_cmf_project_entry_state_campania_yes` · `ffpa_southern_italian_harbors_cmf_project_entry_state_sicily_no` · `ffpa_southern_italian_harbors_cmf_project_entry_state_sicily_yes` · `ffpa_southern_italian_harbors_cmf_project_missing_state_apulia`
- `ffpa_southern_italian_harbors_cmf_project_missing_state_calabria` · `ffpa_southern_italian_harbors_cmf_project_missing_state_campania` · `ffpa_southern_italian_harbors_cmf_project_missing_state_sicily` · `ffpa_southern_italian_harbors_cmf_project_state_apulia_building_port_no`
- `ffpa_southern_italian_harbors_cmf_project_state_apulia_building_port_yes` · `ffpa_southern_italian_harbors_cmf_project_state_apulia_market_access_no` · `ffpa_southern_italian_harbors_cmf_project_state_apulia_market_access_yes` · `ffpa_southern_italian_harbors_cmf_project_state_apulia_turmoil_no`
- `ffpa_southern_italian_harbors_cmf_project_state_apulia_turmoil_yes` · `ffpa_southern_italian_harbors_cmf_project_state_calabria_building_port_no` · `ffpa_southern_italian_harbors_cmf_project_state_calabria_building_port_yes` · `ffpa_southern_italian_harbors_cmf_project_state_calabria_market_access_no`
- `ffpa_southern_italian_harbors_cmf_project_state_calabria_market_access_yes` · `ffpa_southern_italian_harbors_cmf_project_state_calabria_turmoil_no` · `ffpa_southern_italian_harbors_cmf_project_state_calabria_turmoil_yes` · `ffpa_southern_italian_harbors_cmf_project_state_campania_building_food_industry_no`
- `ffpa_southern_italian_harbors_cmf_project_state_campania_building_food_industry_yes` · `ffpa_southern_italian_harbors_cmf_project_state_campania_building_port_no` · `ffpa_southern_italian_harbors_cmf_project_state_campania_building_port_yes` · `ffpa_southern_italian_harbors_cmf_project_state_campania_building_railway_no`
- `ffpa_southern_italian_harbors_cmf_project_state_campania_building_railway_yes` · `ffpa_southern_italian_harbors_cmf_project_state_campania_building_shipyard_no` · `ffpa_southern_italian_harbors_cmf_project_state_campania_building_shipyard_yes` · `ffpa_southern_italian_harbors_cmf_project_state_campania_market_access_no`
- `ffpa_southern_italian_harbors_cmf_project_state_campania_market_access_yes` · `ffpa_southern_italian_harbors_cmf_project_state_campania_turmoil_no` · `ffpa_southern_italian_harbors_cmf_project_state_campania_turmoil_yes` · `ffpa_southern_italian_harbors_cmf_project_state_sicily_building_port_no`
- `ffpa_southern_italian_harbors_cmf_project_state_sicily_building_port_yes` · `ffpa_southern_italian_harbors_cmf_project_state_sicily_market_access_no` · `ffpa_southern_italian_harbors_cmf_project_state_sicily_market_access_yes` · `ffpa_southern_italian_harbors_cmf_project_state_sicily_turmoil_no`
- `ffpa_southern_italian_harbors_cmf_project_state_sicily_turmoil_yes` · `ffpa_spanian_littoral_cmf_project_entry_state_lower_andalusia_no` · `ffpa_spanian_littoral_cmf_project_entry_state_lower_andalusia_yes` · `ffpa_spanian_littoral_cmf_project_entry_state_murcia_no`
- `ffpa_spanian_littoral_cmf_project_entry_state_murcia_yes` · `ffpa_spanian_littoral_cmf_project_entry_state_upper_andalusia_no` · `ffpa_spanian_littoral_cmf_project_entry_state_upper_andalusia_yes` · `ffpa_spanian_littoral_cmf_project_entry_state_valencia_no`
- `ffpa_spanian_littoral_cmf_project_entry_state_valencia_yes` · `ffpa_spanian_littoral_cmf_project_missing_state_lower_andalusia` · `ffpa_spanian_littoral_cmf_project_missing_state_murcia` · `ffpa_spanian_littoral_cmf_project_missing_state_upper_andalusia`
- `ffpa_spanian_littoral_cmf_project_missing_state_valencia` · `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_building_food_industry_no` · `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_building_food_industry_yes` · `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_building_port_no`
- `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_building_port_yes` · `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_building_railway_no` · `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_building_railway_yes` · `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_market_access_no`
- `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_market_access_yes` · `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_turmoil_no` · `ffpa_spanian_littoral_cmf_project_state_lower_andalusia_turmoil_yes` · `ffpa_spanian_littoral_cmf_project_state_murcia_building_port_no`
- `ffpa_spanian_littoral_cmf_project_state_murcia_building_port_yes` · `ffpa_spanian_littoral_cmf_project_state_murcia_market_access_no` · `ffpa_spanian_littoral_cmf_project_state_murcia_market_access_yes` · `ffpa_spanian_littoral_cmf_project_state_murcia_turmoil_no`
- `ffpa_spanian_littoral_cmf_project_state_murcia_turmoil_yes` · `ffpa_spanian_littoral_cmf_project_state_upper_andalusia_building_port_no` · `ffpa_spanian_littoral_cmf_project_state_upper_andalusia_building_port_yes` · `ffpa_spanian_littoral_cmf_project_state_upper_andalusia_market_access_no`
- `ffpa_spanian_littoral_cmf_project_state_upper_andalusia_market_access_yes` · `ffpa_spanian_littoral_cmf_project_state_upper_andalusia_turmoil_no` · `ffpa_spanian_littoral_cmf_project_state_upper_andalusia_turmoil_yes` · `ffpa_spanian_littoral_cmf_project_state_valencia_building_port_no`
- `ffpa_spanian_littoral_cmf_project_state_valencia_building_port_yes` · `ffpa_spanian_littoral_cmf_project_state_valencia_market_access_no` · `ffpa_spanian_littoral_cmf_project_state_valencia_market_access_yes` · `ffpa_spanian_littoral_cmf_project_state_valencia_turmoil_no`
- `ffpa_spanian_littoral_cmf_project_state_valencia_turmoil_yes` · `ffpa_via_egnatia_cmf_project_entry_state_albania_no` · `ffpa_via_egnatia_cmf_project_entry_state_albania_yes` · `ffpa_via_egnatia_cmf_project_entry_state_eastern_thrace_no`
- `ffpa_via_egnatia_cmf_project_entry_state_eastern_thrace_yes` · `ffpa_via_egnatia_cmf_project_entry_state_macedonia_no` · `ffpa_via_egnatia_cmf_project_entry_state_macedonia_yes` · `ffpa_via_egnatia_cmf_project_entry_state_western_thrace_no`
- `ffpa_via_egnatia_cmf_project_entry_state_western_thrace_yes` · `ffpa_via_egnatia_cmf_project_missing_state_albania` · `ffpa_via_egnatia_cmf_project_missing_state_macedonia` · `ffpa_via_egnatia_cmf_project_missing_state_western_thrace`
- `ffpa_via_egnatia_cmf_project_state_albania_building_railway_no` · `ffpa_via_egnatia_cmf_project_state_albania_building_railway_yes` · `ffpa_via_egnatia_cmf_project_state_albania_market_access_no` · `ffpa_via_egnatia_cmf_project_state_albania_market_access_yes`
- `ffpa_via_egnatia_cmf_project_state_albania_turmoil_no` · `ffpa_via_egnatia_cmf_project_state_albania_turmoil_yes` · `ffpa_via_egnatia_cmf_project_state_macedonia_building_government_administration_no` · `ffpa_via_egnatia_cmf_project_state_macedonia_building_government_administration_yes`
- `ffpa_via_egnatia_cmf_project_state_macedonia_building_railway_no` · `ffpa_via_egnatia_cmf_project_state_macedonia_building_railway_yes` · `ffpa_via_egnatia_cmf_project_state_macedonia_market_access_no` · `ffpa_via_egnatia_cmf_project_state_macedonia_market_access_yes`
- `ffpa_via_egnatia_cmf_project_state_macedonia_turmoil_no` · `ffpa_via_egnatia_cmf_project_state_macedonia_turmoil_yes` · `ffpa_via_egnatia_cmf_project_state_western_thrace_building_railway_no` · `ffpa_via_egnatia_cmf_project_state_western_thrace_building_railway_yes`
- `ffpa_via_egnatia_cmf_project_state_western_thrace_market_access_no` · `ffpa_via_egnatia_cmf_project_state_western_thrace_market_access_yes` · `ffpa_via_egnatia_cmf_project_state_western_thrace_turmoil_no` · `ffpa_via_egnatia_cmf_project_state_western_thrace_turmoil_yes`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_entry_state_balearic_islands_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_entry_state_balearic_islands_yes` · `ffpa_western_mediterranean_sea_lanes_cmf_project_entry_state_corsica_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_entry_state_corsica_yes`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_entry_state_malta_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_entry_state_malta_yes` · `ffpa_western_mediterranean_sea_lanes_cmf_project_entry_state_sardinia_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_entry_state_sardinia_yes`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_missing_state_balearic_islands` · `ffpa_western_mediterranean_sea_lanes_cmf_project_missing_state_corsica` · `ffpa_western_mediterranean_sea_lanes_cmf_project_missing_state_malta` · `ffpa_western_mediterranean_sea_lanes_cmf_project_missing_state_sardinia`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_state_balearic_islands_building_port_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_balearic_islands_building_port_yes` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_balearic_islands_market_access_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_balearic_islands_market_access_yes`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_state_balearic_islands_turmoil_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_balearic_islands_turmoil_yes` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_corsica_building_port_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_corsica_building_port_yes`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_state_corsica_market_access_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_corsica_market_access_yes` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_corsica_turmoil_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_corsica_turmoil_yes`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_state_malta_building_port_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_malta_building_port_yes` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_malta_market_access_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_malta_market_access_yes`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_state_malta_turmoil_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_malta_turmoil_yes` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_building_port_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_building_port_yes`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_building_railway_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_building_railway_yes` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_building_shipyard_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_building_shipyard_yes`
- `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_market_access_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_market_access_yes` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_turmoil_no` · `ffpa_western_mediterranean_sea_lanes_cmf_project_state_sardinia_turmoil_yes`

### `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt`

- `ffpa_ui_byz_new_rome_complete_tt` · `ffpa_ui_tur_rebuild_anatolia_complete_tt`

### `common/scripted_triggers/ffpa_north_american_charter.txt`

- `ffpa_ui_cooldown_tt` · `ffpa_usa_charter_company_tt` · `ffpa_usa_charter_crownlands_tt` · `ffpa_usa_charter_no_enactment_tt`

### `common/scripted_triggers/ffpa_north_american_economy.txt`

- `ffpa_ui_usa_market_complete_v1_tt` · `ffpa_usa_industry_categories_tt` · `ffpa_usa_industry_distribution_tt` · `ffpa_usa_industry_levels_tt`
- `ffpa_usa_industry_mix_tt` · `ffpa_usa_market_facilities_tt` · `ffpa_usa_market_population_tt`

### `common/scripted_triggers/ffpa_north_american_governance.txt`

- `ffpa_ui_usa_industry_complete_v1_tt` · `ffpa_ui_usa_political_complete_v1_tt`

### `common/scripted_triggers/ffpa_north_american_triggers.txt`

- `ffpa_na_union_other_target_tt_v2` · `ffpa_na_union_snapshot_owned_tt_v2` · `ffpa_ui_cooldown_tt` · `ffpa_ui_na_local_target_v1_the_project_state_is_an_eligible_state_under_our_control_tt`
- `ffpa_ui_na_local_target_v1_the_project_state_qualifies_for_agricultural_processing_tt` · `ffpa_ui_na_local_target_v1_the_project_state_qualifies_for_basic_industry_tt` · `ffpa_ui_na_local_target_v1_the_project_state_qualifies_for_transport_tt` · `ffpa_ui_na_union_status_0_tt`
- `ffpa_ui_na_union_status_2_tt` · `ffpa_ui_na_union_target_v1_the_selected_neighbor_remains_eligible_tt` · `ffpa_ui_usa_political_stage_eq_4_tt` · `ffpa_ui_usa_political_stage_lt_4_tt`
- `ffpa_usa_union_mainland_owned_tt_v1`

### `common/scripted_triggers/ffpa_permanent_governance_triggers.txt`

- `ffpa_ui_byz_aegyptus_restored_complete_v1_tt` · `ffpa_ui_byz_africa_restored_complete_v1_tt` · `ffpa_ui_byz_anatolia_restored_complete_v1_tt` · `ffpa_ui_byz_balkans_restored_complete_v1_tt`
- `ffpa_ui_byz_dynatoi_at_max_months_ge_6_tt` · `ffpa_ui_byz_dynatoi_high_months_ge_18_tt` · `ffpa_ui_byz_dynatoi_pressure_ge_80_tt` · `ffpa_ui_byz_dynatoi_pressure_lt_45_tt`
- `ffpa_ui_byz_dynatoi_pressure_lt_60_tt` · `ffpa_ui_byz_italia_restored_complete_v1_tt` · `ffpa_ui_byz_military_reform_stage_eq_0_tt` · `ffpa_ui_byz_military_reform_stage_eq_1_tt`
- `ffpa_ui_byz_military_reform_stage_eq_2_tt` · `ffpa_ui_byz_military_reform_stage_lt_3_tt` · `ffpa_ui_byz_new_rome_complete_tt` · `ffpa_ui_byz_oriens_restored_complete_v1_tt`
- `ffpa_ui_byz_polity_route_3_tt` · `ffpa_ui_byz_public_all_broken_months_ge_6_tt` · `ffpa_ui_byz_public_two_broken_months_ge_12_tt` · `ffpa_ui_byz_rhomaic_commonwealth_complete_tt`
- `ffpa_ui_byz_spania_restored_complete_v1_tt` · `ffpa_ui_emergency_used_tt` · `ffpa_ui_fatigue_tt` · `ffpa_ui_reform_project_tt`
- `ffpa_ui_tur_state_project_1_tt` · `ffpa_ui_tur_state_project_2_tt` · `ffpa_ui_tur_state_project_3_tt`

### `common/scripted_triggers/ffpa_turkish_flavor_triggers.txt`

- `ffpa_ui_civil_military_tt` · `ffpa_ui_technical_corps_tt` · `ffpa_ui_tur_reconstruction_directorate_complete_v1_tt` · `ffpa_ui_tur_state_project_1_tt`
- `ffpa_ui_tur_state_project_2_tt` · `ffpa_ui_tur_state_project_3_tt` · `ffpa_ui_waqf_tt`

### `common/scripted_triggers/zzzz_ffpa_global_ig_compat.txt`

- `no_monarchists_in_government_tt`

### `events/ffpa_american_economic_events.txt`

- `ffpa_usa_company_champions_hover_tt` · `ffpa_usa_company_entry_hover_tt` · `ffpa_usa_grant_cost_hover_tt` · `ffpa_usa_industry_route_central_v1`
- `ffpa_usa_industry_route_local_v1` · `ffpa_usa_market_branches_reward_tt` · `ffpa_usa_market_core_reward_tt`

### `events/ffpa_american_governance_events.txt`

- `ffpa_usa_flavor.30.1.tt` · `ffpa_usa_flavor.30.2.tt` · `ffpa_usa_flavor.31.1.tt` · `ffpa_usa_flavor.31.2.tt`
- `ffpa_usa_flavor.40.1.tt` · `ffpa_usa_flavor.41.1.tt` · `ffpa_usa_flavor.43.1.tt` · `ffpa_usa_flavor.44.1.tt`

### `events/ffpa_american_political_events.txt`

- `ffpa_usa_charter_defer_hover_tt` · `ffpa_usa_charter_draft_tt` · `ffpa_usa_charter_sign_hover_tt` · `ffpa_usa_conference_defer_tt`
- `ffpa_usa_conference_next_tt` · `ffpa_usa_conference_stability_tt` · `ffpa_usa_flavor.16.tt`

### `events/ffpa_eastern_mediterranean_events.txt`

- `embrace_ambitious_agenda_tt` · `ffpa_byz_restoration_postwar_medium_tt` · `ffpa_byz_restoration_postwar_strong_tt` · `ffpa_byz_restoration_postwar_weak_tt`
- `ffpa_byz_restoration_success_settlement_tt` · `ffpa_byz_western_provincial_incorporation_tt` · `ffpa_byz_western_service_incorporation_tt` · `ffpa_byz_western_universal_incorporation_tt`
- `ffpa_commonwealth_progress_administration_plus_10_civic_minus_3_tt` · `ffpa_commonwealth_progress_administration_plus_4_stability_plus_10_tt` · `ffpa_commonwealth_progress_administration_plus_6_civic_plus_8_tt` · `ffpa_commonwealth_progress_administration_plus_6_stability_plus_6_tt`
- `ffpa_commonwealth_progress_administration_plus_6_stability_plus_8_tt` · `ffpa_commonwealth_progress_administration_plus_8_tt` · `ffpa_commonwealth_progress_civic_plus_4_stability_plus_6_tt` · `ffpa_commonwealth_progress_civic_plus_8_stability_plus_4_tt`
- `ffpa_commonwealth_progress_civic_plus_8_stability_plus_6_tt` · `ffpa_commonwealth_progress_civic_plus_8_tt` · `ffpa_commonwealth_progress_stability_plus_8_tt` · `ffpa_embrace_ambitious_agenda_recovery_tt`
- `ffpa_outer_western_integration_state_snapshot_tt` · `ffpa_western_integration_state_snapshot_tt` · `not_embrace_ambitious_agenda_tt`

### `events/ffpa_north_american_events.txt`

- `ffpa_na_local_food_reward_tt` · `ffpa_na_local_industry_reward_tt` · `ffpa_na_local_transport_reward_tt` · `ffpa_na_union_failure_tt`
- `ffpa_na_union_government_reward_tt` · `ffpa_na_union_market_reward_tt`

### `events/ffpa_turkish_flavor_events.txt`

- `ffpa_tur_frontier_council_aegean_cyprus_tt` · `ffpa_tur_frontier_council_egypt_tt` · `ffpa_tur_frontier_council_ifriqiya_tt` · `ffpa_tur_frontier_council_levant_tt`
- `ffpa_tur_frontier_council_mesopotamia_tt` · `ffpa_tur_frontier_council_mosul_tt` · `ffpa_tur_frontier_council_rumelia_tt` · `ffpa_tur_frontier_council_western_pact_tt`

### `events/zzzz_ffpa_global_ig_compat_1848.txt`

- `no_more_royalists`

### `events/zzzz_ffpa_global_ig_compat_BRZ_populism.txt`

- `new_petit_bourgeois_leader_tt`

### `events/zzzz_ffpa_global_ig_compat_alk_breakup.txt`

- `alaskan_declaration_of_independence_tt` · `inherit_characters_from_athabaska_tt` · `most_european_pops_abandon_alaska_tt` · `some_european_pops_abandon_alaska_tt`

### `events/zzzz_ffpa_global_ig_compat_colonial_administration_events.txt`

- `colonial_administration_events.1_tt_1` · `colonial_administration_events.1_tt_2` · `colonial_administration_events.1_tt_3` · `colonial_administration_events.1_tt_4`

### `events/zzzz_ffpa_global_ig_compat_india_events.txt`

- `returned_koh_i_noor_tt`

### `events/zzzz_ffpa_global_ig_compat_india_home_rule_events.txt`

- `dyer_retire_into_obscurity_tt`

### `events/zzzz_ffpa_global_ig_compat_italian_unification.txt`

- `risorgimento_unifying_stance_set_tt`

### `events/zzzz_ffpa_global_ig_compat_mon_state_formation.txt`

- `mon_get_back_land`

### `events/zzzz_ffpa_global_ig_compat_paris_commune.txt`

- `communards_seize_power_tt` · `commune_progress_start_at_40` · `commune_progress_start_at_60`

### `events/zzzz_ffpa_global_ig_compat_princely_state_creation.txt`

- `upset_every_princely_state_tt`

### `events/zzzz_ffpa_global_ig_compat_tibet_expedition_events.txt`

- `je_tibet_expedition_advance`

### `events/zzzz_ffpa_global_ig_compat_ztr_russian_revolution.txt`

- `ztr_russian_communist_bolshevik_ideology_potential_tt` · `ztr_russian_communist_left_sr_ideology_potential_tt` · `ztr_russian_communist_menshevik_ideology_potential_tt`
