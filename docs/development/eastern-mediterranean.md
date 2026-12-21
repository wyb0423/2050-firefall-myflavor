# 东地中海与地区工程

本文件是[仓库规约](../../AGENTS.md)的一部分。代码路径相对仓库根目录。

## 东地中海模块：国家身份核心

**所有文件**

- `common/country_definitions/ffpa_byzantium.txt`
- `common/country_formation/ffpa_byzantium.txt`
- `common/cultures/ffpa_imperial_cultures.txt`
- `common/government_types/00_ffpa_byzantine_governments.txt`
- `common/government_types/00_ffpa_turkish_governments.txt`
- `common/dynamic_country_names/ffpa_byzantium_dynamic_names.txt`
- `common/dynamic_country_names/ffpa_turkish_dynamic_names.txt`
- `common/power_bloc_names/ffpa_eastern_mediterranean_power_bloc_names.txt`
- `common/flag_definitions/ffpa_byzantine_flag_definitions.txt`
- `common/coat_of_arms/coat_of_arms/ffpa_byzantine_flags.txt`
- `common/flag_definitions/ffpa_turkish_flag_definitions.txt`（TUR 旗帜：保留原版 6 组基础定义，追加 4 套路线/政体变体，条件与 `ffpa_turkish_dynamic_names.txt` 对齐）
- `common/coat_of_arms/coat_of_arms/ffpa_turkish_flags.txt`（`TUR_ffpa_porte_commonwealth`、`TUR_ffpa_ankara_republic`、`TUR_ffpa_directorate`、`TUR_ffpa_commune`，仅用原版纹理与命名颜色）
- `common/scripted_guis/ffpa_byzantium_party_names.txt`
- `common/modifier_type_definitions/ffpa_cultural_acceptance_modifier_types.txt`
- `common/ideologies/ffpa_eastern_mediterranean_ideologies.txt`
- `common/interest_group_traits/ffpa_eastern_mediterranean_interest_group_traits.txt`
- `common/journal_entries/00_greek_nationalism.txt`
- `events/ffpa_formation_overrides.txt`
- 两份共享本地化文件中的国家、文化、政体、党名、旗帜、国家集团候选名称和成立链键，以及两份 TUR 风味本地化文件中的路线利益集团名称与 trait 键

**拥有的行为与接口**

- 恢复 Firefall 最终数据库中缺失的 `BYZ` 身份和 GRE → BYZ 成立链。
- 保持原版 `TUR`，不创建第二个等价土耳其 tag。
- 定义 `ffpa_ottoman`、`ffpa_rhomaic`、TUR/BYZ 专属政体与政府称谓，以及 BYZ 动态国名、旗帜和党名适配。
- `ffpa_ottoman` 的传统为 `tradition_rumelian`、`arab_cultural_sphere`、`tradition_persianate`，痴迷商品为咖啡与烟草。`ffpa_flavor.3` 对已整合且未分裂的 11 个核心州和动乱低于 25% 的七线目标州补充故土。仅在符合条件的州内，将接纳等级至少为 3 的非该文化人口的 20% 转入新文化。保持 Firefall 原文化和 TUR 定义不变。
- 为 TUR 提供两个通用及三条建国路线各两个国家集团候选名称，为 BYZ 提供两个通用及五类政体各一个候选名称；这些条目只扩展随机名称池，不自动改名。
- 定义 BYZ、奥斯曼共同体、安卡拉共和国与重建总署九组利益集团风味名称使用的十四个 `ig_trait_ffpa_*` trait；每组映射仍保留至少一个原版槽位。
- 提供东地中海状态机使用的意识形态与文化接受 modifier 类型。

**边界与风险**

- 本模块拥有“身份和静态定义”，不拥有日志进度、事件调度或地区建设奖励。
- `BYZ`、`je_greek_nationalism`、`formation.3`、十三个通用党名本地化键、党名数据库适配和旗帜定义都可能覆盖上游对象；更新 Firefall/原版后必须做最终数据库比较。
- 形成 BYZ 后保留已有宣称的约定不可在身份重构时丢失。
- 十四个 trait 技术 ID 是存档对象；不得通过覆盖原版 `interest_group` 的 `on_enable` 重新实现其分配。
- 十五个 `ffpa_tur_*` / `ffpa_byz_*` 国家集团名称是普通新增顶层键，不得覆盖原版名称、绑定集团效果或通过周期逻辑强制改名。
- 不复制或替换上游 TUR 国家定义与成立定义。动态国名独立使用 `REPLACE_OR_CREATE:TUR`，保留上游奥斯曼帝国名称，新增八个优先级变体；13 个共享政党 SGUI 仅新增严格 TUR 分支，不重复覆盖通用党名键或改变 BYZ/其他国家回退。旗帜纹章的独立兼容实现归视觉交接卡。

**内部所有权**

- 这是东地中海内部的静态身份职责，不再拆成独立物理 Mod。
- 状态机和地区建设可以消费这些稳定对象，但不得复制其顶层定义。

## 东地中海模块：日志、迁移与风味状态机

**所有文件/切片**

- `common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`
- `common/journal_entries/ffpa_byzantine_restoration_campaigns.txt`
- `common/journal_entries/ffpa_turkish_reconstruction_programs.txt`
- `common/journal_entries/ffpa_eastern_mediterranean_precursors.txt`、`common/journal_entries/ffpa_turkish_route_pillars.txt`
- `common/{script_values,scripted_buttons,scripted_triggers,scripted_effects,scripted_guis}/ffpa_turkish_route_pillars*.txt`（含单独命名的 `ffpa_turkish_route_pillar_buttons.txt`）
- `common/scripted_buttons/ffpa_turkish_frontier_buttons.txt`
- `common/scripted_buttons/ffpa_turkish_commonwealth_buttons.txt`、`common/scripted_buttons/ffpa_byzantine_commonwealth_buttons.txt`
- `tools/generate_consolidated_modifiers.py` 生成 `common/{static_modifiers,scripted_effects}/ffpa_consolidated_modifiers_gen.txt` 和双语 `ffpa_consolidated_modifiers_gen_l_*.yml`。
- `tools/generate_cmf_project_widgets.py` 同步 `common/{script_values,scripted_guis}/ffpa_journal_forecasts.txt` 和双语 `ffpa_journal_forecasts_l_*.yml`。预测和施工月数只读，生成源及产物同批提交。
- `common/company_types/ffpa_turkish_companies.txt`（两家公司共用原版名贵商品，见 §7）
- `gui/ffpa_turkish_route_pillars.gui`、两份 `ffpa_turkish_route_pillars_l_*.yml`
- `music/ffpa_superevent_cues.txt`、双语 `ffpa_superevent_cues_l_*.yml`：全仓仅六首超事件触发曲（TUR 四首、BYZ 两首，`mood = no`），不设日常情绪曲和播放器分类；六首用户本地提供音源均已转码为 Ogg 并启用对应事件 cue；公开发布前必须核验外部录音与改编授权及补全署名。音源交接见 [视听计划 §3](../superpowers/specs/2026-12-09-tur-art-and-audio-plan.md)。
- `common/journal_entries/ffpa_turkish_frontier_recovery.txt`
- `common/journal_entries/ffpa_permanent_governance_journals.txt`
- `common/journal_entries/zzzz_ffpa_techres_ottoman_collapse_override.txt`
- `common/journal_entry_groups/ffpa_turkish_reconstruction_group.txt`
- `common/journal_entry_groups/ffpa_permanent_governance_groups.txt`
- `gfx/interface/illustrations/journal/ffpa_je_group_illu_{tur_reconstruction,tur_frontier_recovery,tur_permanent_governance,byz_permanent_governance}.dds`（上述四个分组的横幅，`themed = yes`）
- `common/customizable_localization/ffpa_eastern_mediterranean_custom_loc.txt`
- `common/decisions/ffpa_eastern_mediterranean_decisions.txt`
- `common/decisions/ffpa_turkish_flavor_decisions.txt`
- `common/script_values/ffpa_eastern_mediterranean_values.txt`
- `common/script_values/ffpa_permanent_governance_values.txt`
- `common/scripted_buttons/ffpa_byzantine_restoration_buttons.txt`
- `common/scripted_buttons/ffpa_permanent_governance_buttons.txt`
- `common/scripted_progress_bars/ffpa_eastern_mediterranean_progress_bars.txt`
- `common/scripted_progress_bars/ffpa_permanent_governance_progress_bars.txt`
- `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt` 中共同体、成立和风味条件
- `common/scripted_triggers/ffpa_turkish_flavor_triggers.txt`
- `common/scripted_triggers/ffpa_permanent_governance_triggers.txt`
- `common/scripted_effects/ffpa_eastern_mediterranean_effects.txt` 中身份、共同体、迁移和风味 effect
- `common/scripted_effects/ffpa_turkish_flavor_effects.txt`
- `common/scripted_effects/ffpa_permanent_governance_effects.txt`
- `common/on_actions/ffpa_eastern_mediterranean_on_actions.txt`
- `common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt` 中非 `ffpa_region_*` 定义
- `common/static_modifiers/ffpa_turkish_flavor_modifiers.txt`
- `common/static_modifiers/ffpa_permanent_governance_modifiers.txt`
- `events/ffpa_eastern_mediterranean_events.txt` 中非西方整合事件
- `events/ffpa_turkish_flavor_events.txt`
- `events/ffpa_turkish_permanent_governance_events.txt`
- `events/ffpa_byzantine_permanent_governance_events.txt`
- 两份本地化文件中的 `ffpa_flavor.*`、TUR/BYZ 日志与修正键
- `localization/english/ffpa_turkish_flavor_l_english.yml`
- `localization/simp_chinese/ffpa_turkish_flavor_l_simp_chinese.yml`
- `tests/check_byz_overhaul_v2.py`、`tests/check_tur_overhaul_v2.py`
- `localization/english/ffpa_permanent_governance_l_english.yml`
- `localization/simp_chinese/ffpa_permanent_governance_l_simp_chinese.yml`

**拥有的行为与接口**

- GRE 自有双路线日志 `je_ffpa_gre_hellenic_destiny_v1`（`ffpa_flavor.60` / `.61`，现代希腊 `ffpa_gre_modern_hellas_v1` 与不锁君主制的新罗马雄心 `ffpa_gre_new_rome_ambition_v2`，静默停用原版 `je_greek_nationalism` 与 `greece.5` 人口撤离）；TUR 与 BYZ 的重建、共同体、首都工程和有限政治经济事件。
- BYZ《新罗马再加冕》去重后专注首都与内政稳态，终局事件 `ffpa_flavor.6` 提供三条互斥政体路线（`ffpa_byz_polity_route_v2 = 1/2/3`：紫袍与牧首座、元老院与公法、军区与将帅），三线均开放《罗马人的共同体》；共同体三轴按 `ffpa_eastern_mediterranean_values.txt` 支持 `+0.5/月` 加速。
- TUR 的三条互斥建国路线、高门/共和国/重建总署事件链、三项安纳托利亚工程、计划大会、新海峡公约与三场地区治理会议。
- TUR 重铸 T1–T8：五个东地中海前身及建国超事件；三路线选择不按政体排除，高门共同体与宪章并行，九次中段选择与九项终局制度通过 `ffpa_tur_overhaul_migrated_v2` 用于既有状态检查。十前线新增高加索与汉志，逐月时钟、战时顺延、三年撤回/五年超时冷却、安置与前身叙事保持原标记；已有完整领土可满足前线链前置。
- 共和国六矢改革（含共和宪政）与区域协约、总署四阶段陆桥与两家公司、三线唯一终局 `ffpa_tur_route_terminal_v2`、`ffpa_tur_*_v2` 进度/选择/事件票据及治理三阶段均属存档 API。共和国终局 `.119` 的改革门槛为至少四矢，六矢全部完成另触发 `.130`。央地七因子与首都储备只由已有调度推进，展示适配器只读。
- 三项本土工程沿用完成标记与强化永久州修正；海峡防务选择复用原 `ffpa_tur_straits_convention_choice_v1 = 3` 幂等迁移州 v1 修正至 v2，补发一次永久国家修正。三场治理会议 27 项地区×路线制度仅对实际工程州结算十五年修正，原 `*_settlement_model_v1` 值 1/2/3 与 fired 标记不变，既有八年修正保留而不重放。
- 陆桥阶段只读 `ffpa_tur_landbridge_stage{1,2,3,4}_in_progress`/既有 `*_v2_visible`：当前已解锁未验收或阶段三待议定时在进行；第四阶段需第三阶段选择落定。央地 `ffpa_tur_center_reform_stage{1,2,3}_{in_progress,complete}` 映射当前活动变量与已完成阶段，不增加存档变量。四项工程已接入共享的 CMF 逐州视图生成器。纹章与裁切复核沿用独立视觉交接卡。
- T6–T8 后端验证须运行 `tests/check_tur_overhaul_v2.py --game-root GAME --firefall-root FIREFALL`（含四项工程、三会议、动态国名、13 SGUI、双语禁词及音频入口）。静态解释不代替引擎验收；详见 [TUR 重铸规约](../superpowers/specs/2026-12-09-tur-overhaul-design.md)。
- 共和国与重建总署路线在终局后分别获得两项利益集团名称和三个专属 trait；两个身份包不按终局细分选项继续分支。
- TUR 的 11 州成立核心永久宣称，以及按建国路线分层、同时最多两条、15–20 年限期的十条边疆收复前线；临时宣称使用逐州来源标记，超时或撤回后只清理未实现的自有宣称。
- TUR 路线终局后的“中枢与行省”“面包与首都”，以及 BYZ 双重重建终局后的“罗马人的公共体”与提前解锁（再加冕完成或开战区即启）的“军役户与权门”四项治理日志；四者分别使用平衡、消耗性储备、三支柱独立修复与 24 月冷却双模按钮、以及带胜利闭环的单向结构压力，不共享统一模板。
- BYZ 军户日志包含扩张与现代压力源及三阶段 12 个月硬门槛改革：军役户籍立即落实职业军队或大规模征兵，田产清丈减半结构压力，三阶段总参谋部与军需安置院完工后永久提供全国福利金修正、触发《帝国军制大典》（`ffpa_flavor.66`）二选一永久遗产，并设置 `ffpa_byz_military_reform_complete_v2` 正式胜利关闭日志。
- 通过完整替换 Tech & Res `je_ottoman_empire_collapse`，只对 FFPA 管理的 TUR 排除旧奥斯曼崩溃并迁移活动实例；未标记 TUR 保留上游行为。
- BYZ 七大战区收复的御前会议入口（`ffpa_flavor.39`）：巴尔干/安纳托利亚使用建国核心宣称，外围五战区开线按州授予并清理未取得的自有临时宣称；采用月度计时（并镜像至各战区已过月数警告进度条）配合战时/博弈延缓到期与和平期主动撤回按钮（`ffpa_flavor.64`），每战区提供差异化永久州与国家奖励及重做 5 年和议/凯旋选择与分档行省安置，七战区全部收复触发超事件《重铸地中海秩序》（`ffpa_flavor.65`）。
- `namespace = ffpa_flavor` 的既有东地中海事件 ID 空间，以及新增 TUR 内容专用的 `namespace = ffpa_tur_flavor`。
- `on_country_formed`、月度迁移检查、首次选举和 BYZ 公民权白名单州动态整合入口。
- BYZ 成立时与 TUR 取得奥斯曼共同体身份时的一次性 trait 分配；`ffpa_byzantine_interest_group_traits_v1`、`ffpa_byzantine_devout_loyal_trait_v1`、`ffpa_ottoman_interest_group_traits_v1` 分别门控状态补发及 BYZ 虔信者忠诚槽的东正教归正。
- 版本化迁移、一次性事件标记、土耳其共同体双条、拜占庭共同体三轴及各自的清理路径。

### v3 进度、国家修正和读档

- 高门的 `ffpa_tur_commonwealth_consensus_v3` 与 `ffpa_tur_commonwealth_backlash_v3` 取值 0–100。旧三轴只在缺少共识时按总和 ÷ 180 换算，旧条休眠。四个按钮共用 `ffpa_tur_cw_change_v3`，社会缓冲按阻力是否达到 70 分别减 40 或 25，不消耗共识。阻力满值触发 `.180`，共识减 25，阻力回到 40。完成需共识满、阻力低于 70、包容法律与五组中至少四组达标。跨区实证需七线任一完成或完整持有，或至少三个已整合、未分裂、动乱低于 15% 的外围州。
- 三路线开线使用各自的八年动员。十线 `ffpa_tur_flavor.61–68/.161–162` 一次选择结算，保留 `.170–179` 处理既有标识，新链不再调度。埃及直供写入 `ffpa_tur_egypt_grain_corridor_v3`，首都储备立即加 25（上限 100），此后月度加 1。储备达到 80 时维护成本并入安全档。
- 六矢手动开工，最多两项并行。沿用 `ffpa_tur_reform_<矢>_active_v2` 和 `*_months_v2`，满 18 月验收。违约、法律失效或中段待选时暂停。第 8 月触发 `.181–186`，`*_mid_pending_v3` 和 `*_mid_fired_v3` 分别记录待选与已触发。每项阵痛独立挂卸，日志失效去除阵痛并保留工程进度。
- 陆桥 `ffpa_tur_landbridge_stage<N>_active_v3`、`*_months_v3` 记录四段串行施工，每段 12 月，违约暂停。第二、三段第 6 月分别触发 `.187/.188`，第三段完成后等 `.121` 选定条款，才能启动第四段。
- BYZ `ffpa_byz_new_rome_consolidation_v3` 保留原生巩固条的小数进度。首都与内政稳定每月加 1，和平且合法性至少 75 再加 0.5，失稳减 0.5。满 24 仍须稳定，可付费巡视。复兴工程和共同体各有活动负担。共同体行政与稳定分别需七个核心州达到 80% 市场接入、动乱低于 15%，公民轴需五种文化中四种接纳达标。法典、归化、区域基金三个按钮分别推进三轴。
- `ffpa_migrate_tur_byz_refinement_v3` 以 `ffpa_tur_byz_refinement_migrated_v3` 区分 TUR（1）与 BYZ（2），新局、成立和同版读档分别核对。重复调用不得改写原选择或再次派发。旧二次结算票据清除时要保留有效主结算。只在现有入口处理能识别的旧状态，不保证更早版本存档兼容。
- 12 组 `ffpa_sync_*_v3` 与 `ffpa_ensure_*_v3` 共用选择逻辑。每个独立小组只挂当前档，换档时移除被排除的修正并补齐缺项。只依据原有路线、选择和完成标记判断。不重复添加已持有项，不写新进度变量。退出身份时由 `ffpa_clear_*_v3` 清理。原三项 20 年支柱遗产不再派发。
- 三线宪制将建国初政和头两场辩论合并，第三场与终局各自生效。缺首场时保留可恢复的终局选择，缺中间场次时按原顺序截断。建国事件 `.102` 的再统一奖励仅计一次。
- 边疆、六矢和光复在小组内合并。高门按 3、3、2 项分组，共和国和总署各按 2、2 项分组。国土自持可满足终局门槛，只给实际完成的前线发奖。六矢分民法与教育、劳动与财税、宪政与国防三组。防务路线须有明确选择。拜占庭光复按东部三地、非洲两地、西部两地分组。完整成果需要全部相应标记。会议选项独立生效，陆桥、中枢、公共体各保留一格。
- 生成器只展开组内至多三项的位掩码。80 个既有组合加上 55 个复用的单项，覆盖 67 类词条。保留原有零散奖励的迁移和本版读档。按 2026-12-18 确认的范围移除 704 个闲置组合，使用 784 项全组合的中间开发版存档不在兼容范围内。
- 高门四项直管支出由 `ffpa_tur_flavor.63.a/.64.a/.66.a/.68.a` 在作答时按 `ffpa_tur_porte_direct_front_weekly_v3` 结算。GDP 和制度选择都取事件所属国。仅高门按总督任命与中央宪章分别乘 0.8 和 0.75，预览使用同一支付系数。保留原有五年修正与独立行政力负担。不得用旧三档安置变量作为前提，也不得在读档或月结时重算已生效的支出。
- 土耳其旧三轴保留定义、标题和迁移，停止生成预测。现役 15 份预测与原生条分别检查。六矢六个按钮和陆桥四个按钮仍是独立入口。六矢可同月推进两项，陆桥按顺序只推进一段。十条前线各自清理过期待结算标记，仍有活动日志、主结果或决议待处理时保留原州快照。

**边界与风险**

- 变量名带 `_v1`、`_v2`、`_v3` 的键均按存档 API 管理。
- `ffpa_tur_state_project_v1` 的值 1/2/3 分别固定表示高门、共和国、重建总署；路线终局、工程、海峡和地区治理选择变量同样属于存档 API。后续政体变化不得自动重写建国路线。
- `ffpa_tur_republic_interest_group_identity_v1` 与 `ffpa_tur_directorate_interest_group_identity_v1` 是路线身份包的状态补发门控；只能在严格 TUR、匹配路线且终局选择已存在时设置。
- `ffpa_tur_front_<front>_complete_v1`、`ffpa_tur_front_<front>_retry_cooldown_v1`、`ffpa_tur_front_<front>_resolution_pending_v1`、`ffpa_tur_temporary_claim_<state>_v1`、十条前线 JE 与 `ffpa_tur_flavor.60–84/.161–166/.170–179` 都是存档 API；州范围或状态语义变化时必须版本化迁移。
- TUR 十条前线与 BYZ 七场光复战役的 `*_owner_tracking_v1`、`*_owner_snapshot_v1`、`*_completion_predecessor_v1`、`*_completion_predecessor_ready_v1`，以及 `ffpa_tur_restoration_predecessor_tracking_migrated_v1`、`ffpa_byz_restoration_predecessor_tracking_migrated_v1` 都是叙事用存档 API；其含义固定为当前活动前线中最后转入本国的目标 state 实例之直接前所有者，不得改作主要敌国或开战对象。
- BYZ 七场光复战役的 `ffpa_byz_<region>_postwar_target_v1`、`ffpa_byz_restoration_postwar_tracking_migrated_v1`、临时档位变量、七项行政负担、七项持续财政负担、三项州修正与 `ffpa_flavor.100–106` 均为战后安置存档 API；新目标只登记日志期间实际转入 BYZ 的州，旧活动日志迁移时只补记仍未整合的自有目标州，完成、失败或失效必须按地区清理。
- 四项治理日志的 `ffpa_tur_register_*_v1`、`ffpa_tur_capital_*_v1`、`ffpa_byz_public_*_v1`、`ffpa_byz_public_incorporated_sol_v2`、`ffpa_byz_dynatoi_*_v1`、`ffpa_byz_military_reform_*_v1`、`ffpa_byz_military_reform_complete_v2`、`ffpa_byz_polity_route_v2`、`ffpa_gre_path_v1`、`ffpa_gre_new_rome_ambition_v2`、`ffpa_byz_<region>_campaign_months_v2`、`ffpa_byz_renovatio_imperii_complete_v1`、改革完成与福利变量、四项 JE 与原生进度条镜像，以及 `ffpa_tur_flavor.90–92`、`ffpa_flavor.50–52`、`ffpa_flavor.60–66` 均为存档 API；失败只清理运行时冷却与未完成工程，不得删除已完成改革或已落实法律。详情见 [2026-12-05 BYZ 东罗马系统全面重铸设计规约](../superpowers/specs/2026-12-05-byz-overhaul-design.md)。
- ensure/migration effect 必须幂等；月度入口不得反复发奖励、重置有限期限或遍历全世界建筑。
- 事件链应保持“未初始化 → 可用 → 运行中 → 完成/失败/取消”的显式状态；每条异常路径都要清理临时状态。
- 本模块可消费地区建设模块导出的完成变量和查询 trigger，但不得直接重写地区日志内部状态。
- TUR 的地区治理只在既有地区建设实际完成后触发，不自动授予历史宣称，也不得复制 BYZ 的分区光复战役结构。
- TUR 历史宣称只由边疆收复状态机授予；地区治理会议仍不得添加宣称或直接读取前线 JE 内部状态。

**内部所有权**

- 这是东地中海内部的状态机职责，不再拆成独立物理 Mod。
- 西方整合事件继续消费地区建设导出的稳定查询，不直接读取 15 个日志的内部字段。

## 东地中海模块：帝国地区建设与西方整合桥接

**所有文件/切片**

- `common/journal_entry_groups/ffpa_imperial_development_group.txt`
- `gfx/interface/illustrations/journal/ffpa_je_group_illu_{imperial_development,byz_restoration}.dds`（帝国开发、帝国光复分组横幅，`themed = yes`）
- `common/journal_entries/ffpa_imperial_regional_development.txt`
- `common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt` 中的 `ffpa_region_*` 定义
- `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt` 中地区解锁、完成集合和西方整合查询 trigger
- `common/scripted_effects/ffpa_eastern_mediterranean_effects.txt` 中 `ffpa_check_western_integration_events` 接缝
- `events/ffpa_eastern_mediterranean_events.txt` 中由地区完成度触发的西方整合事件
- 两份本地化文件中的地区建设键

**拥有的行为与接口**

- 15 项地区建设 JE、完成变量和仅作用于实际工程州的 `ffpa_region_*` 永久 modifier。
- 向风味模块导出完成状态查询：`ffpa_has_two_western_development_projects`、`ffpa_has_italian_development_project`、`ffpa_has_outer_western_development_project`、`ffpa_byz_any_western_project_v2`、`ffpa_byz_western_investment_ready_v2`、`ffpa_byz_western_representation_ready_v2`、`ffpa_western_*_ready`；导出地区奖励地理查询：`ffpa_is_byzantine_western_integration_state`、`ffpa_is_byzantine_outer_western_integration_state`。
- 向 TUR 风味导出既有完成变量，并由 `ffpa_tur_rumelian_settlement_ready_v1`、`ffpa_tur_eastern_settlement_ready_v1`、`ffpa_tur_african_settlement_ready_v1` 聚合为稳定查询；风味侧只调用 `ffpa_check_tur_post_reconstruction_events_v1`，不读取地区 JE 内部状态。
- 完成日志后按各原有入口调用 `ffpa_check_western_integration_events`；十个 TUR 可参与的共享工程另在原完成 effect 末尾用严格 TUR 门控调用 `ffpa_check_tur_post_reconstruction_events_v1`。会议/事件具体奖励归风味模块。

**边界与风险**

- 地区 modifier 是物理工程结果，不能在国家身份或共同体完成时全局发放。
- 完成变量和 modifier 名称是稳定接口；地区更名时保留技术 ID。
- 这是东地中海内部唯一允许的“建设 → 风味”桥；不要让事件直接检查 15 个日志的内部字段。

**内部所有权**

- 地区建设、西方整合 bridge 与风味事件继续随东地中海模块一同发布，不再拆成独立物理 Mod。
- 内部仍通过完成变量和查询 trigger 维持单向“建设 → 风味”数据流，避免形成隐式循环。

## 东地中海模块修改的额外验证

- 运行 `python3 tools/generate_consolidated_modifiers.py --check` 和 `python3 tests/check_tur_byz_refinement_v3.py --game-root GAME --upstream CMF --upstream ... --upstream FIREFALL --upstream COMPAT`。按加载顺序逐一传入实际依赖，包含提供四种文化接纳词条的 1.15 兼容包。专项核对生成修正、四条固定完整路线的永久国家修正集合（高门、共和国、总署、拜占庭分别为 9、10、9、9 格，含保留的其他奖励）、两次迁移、前线、共同体、六矢、月数与双语文案。另跑 `python3 tests/check_grouped_rewards.py`，从本地 Git 历史读取 `6a03384`，逐项对照 4,265 组输入的实际修正、期限和倍率。实机样本见[日志回归](../journal-regression.md)。

- Firefall 开局尚无 TUR/GRE/BYZ country 对象时，其他国家不得获得其政府类型、决议、JE、事件、迁移变量或国家集团候选名称；对应 tag 形成后这些内容只对正确 country definition 开放。
- GRE 自有《爱琴海的十字路口》（`je_ffpa_gre_hellenic_destiny_v1`）现代希腊与新罗马雄心双路线互斥且不锁君主制，原版 `je_greek_nationalism` 与 `greece.5` 人口撤离不再生效；BYZ 成立保留已有宣称，`formation.3` 只授予巴尔干与安纳托利亚核心宣称；TUR 不被替换。
- BYZ《新罗马再加冕》不重复验收 10/12 领土，三条政体路线（`ffpa_byz_polity_route_v2`）互斥且均开启《罗马人的共同体》；共同体三轴支持各自加速因子，完成奖励不重复。
- 七个战区在会议选项复核通过后，以及七场战报选择凯旋时，调用 `ffpa_byz_end_restoration_settlement` 移除本国持有的新旧和议。保留选择时已结算的权门压力。不得在召集会议、普通开战、日志补挂或月结时清除和议。
- BYZ 外围五大战区仅在御前会议开线时授予并清理未取得的自有临时宣称；月度计时在战争或承诺外交博弈中延缓到期，和平期主动撤回按钮施加 3 年较轻惩罚与冷却；七战区差异化州/国家永久奖励、5 年和议/凯旋选择与全七战区超事件 `ffpa_flavor.65` 分别可达。
- 运行 `python3 tests/check_byz_overhaul_v2.py`（附带 `--game-root` / `--upstream` 时核验安装库 modifier 类型、军事科技与军工建筑）。
- TUR 三条建国路线在新局分别可达且互斥，同版读回保持原选择。
- TUR 三条路线各自的三场里程碑事件、终局选择和临时状态只能触发一次；政体变化只暂停不符合条件的完成检查，不改写建国路线。
- 黑海、高原和丘库罗瓦—幼发拉底工程只奖励实际工程州，连同安纳托利亚干线满足四选三后计划大会只触发一次；海峡三种制度互斥并只作用于 TUR 拥有的东色雷斯。
- 鲁米利亚、东方水利贸易和非洲港口治理会议只消费既有地区完成查询，不授予宣称、不重复触发，也不读取地区 JE 内部字段。
- TUR 成立时补齐 Firefall 成立清单中的 11 州核心宣称；已有领土或其他来源宣称不被重写，核心宣称不因前线结束或标签变化清理。
- 共和国、重建总署和高门只显示各自前线及正确解锁顺序；活动或待结算前线按前线分别占槽，最多两条，成功、部分超时、主动撤回、战争中延迟结算和五年重试均能幂等收尾。
- 临时宣称只在边疆委员会授权时添加；清理必须同时要求逐州来源标记，保留已取得州和启动前已有的宣称，前线成功不得自动完成地区建设。
- FFPA 管理的 TUR 不显示或完成 Tech & Res 奥斯曼崩溃日志；旧活动实例失效时不拆分领土，并在一年清理窗口吸收已排程事件对 TUR 崩溃变量的回写；未标记 TUR 保持上游行为。
- TUR 常驻央地日志的两个极端计时分别推进且离开极端会倒退；首都供应异常严格对应谷物、首都运输、首都电力和首都市场接入四项，失败后的首都地区与国家修正均随时间衰减，并固定留在失败时的首都州。
- BYZ 稳定轴的和平加速与公共认同的第三个显示条件共用国家触发器 `ffpa_eastern_movements_below_65_pct`。原版激进度按比例比较，任一运动达到 `0.65` 即失去该项资格。公共认同按三组条件计数，内战与叛乱性运动合为一组。健康、恶化、修复与预测均沿用同一判断。TUR 旧稳定轴仍未挂载，现役共同体的指定运动类型阈值保持 `0.50`。
- BYZ 公共体的法统、全国福祉和公共认同条件不交叉复用，全国州判定每月只扫描一次已整合州（已整合州人口加权生活水平基线封顶 `18.0`）；单柱独立修复、24 月冷却双模按钮（健康态主动施政 / 异常态稳控修复）、五年失败冷却和重试初态分别可达。
- BYZ 权门压力按现代/扩张压力源（含活动战区、恶名、路线与强势集团）、旧式法律和三个改革阶段正确累加；提前解锁（再加冕完成或开战区即启）；三阶段 12 个月硬门槛改革完工后落实军制法、永久福利金与 `ffpa_flavor.66` 永久军制遗产并胜利关闭日志；违约暂停工程，改革疲劳与高压强制入口互斥，失败保留已完成阶段、军制法和永久福利修正。
- 所有失败、取消、政体变化、标签形成和同版读档路径都能清理或迁移状态。
- 地区建设只奖励实际覆盖州；完成状态可稳定触发一次西方整合事件。
- 公民权整合速度只作用于 BYZ 拥有的未整合西方白名单州，未来取得、失去、完成整合和身份变化路径能补发或清理。
- BYZ 在新局获得五个专属 trait，虔信者忠诚槽归正为原版东正教回退的 `ig_trait_be_fruitful_and_multiply`，其余三个未替换槽位保持原版；高门 TUR 只在取得 `ffpa_ottoman` 后获得三个专属 trait，两个已改名集团的其余三个槽位及未改名虔诚集团的 Mecelle 等原版 trait 不受影响。
- 共和国与重建总署在各自终局前不得获得路线身份包；终局后分别改名两个利益集团并替换三个指定 trait 槽位，其他原版槽位保留，三个终局细分选项使用同一身份包。
- 五个 trait/身份迁移变量设置后不得在月度 pulse 重复写槽位；已设置名称或终局变量时仍必须补发对应 trait。
- 动态国名、政府称号、党名、旗帜、国家集团候选名称和两种语言在主要政体路径下显示正确。
