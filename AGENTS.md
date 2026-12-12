# FFPA Firefall Flavor Pack — Agent 开发指南

## 1. 适用范围与目标

本文件适用于仓库根目录及全部子目录。统一战争、殖民塑形和全局平衡已经剥离到同级的 `2050-firefall-core-balance`；建筑清理已经剥离到同级的 `ffpa-building-pruning` 与 `ffpa-building-pruning-techres`；自动 PM 兼容已经剥离到同级的 `ffpa-techres-auto-pm-adapter`。本文件约束当前的 Firefall 风味合集，并登记与这些外部模块的边界。

本项目是面向 Firefall 与 Tech & Res 固定加载环境的单一风味内容包。发布、启用和依赖管理以整个合集为单位，运行时代码、持久状态、本地化和覆盖登记按国家或地区明确归属。判断任何定义是否正确时，必须以“当前游戏版本 + 所有上游 Mod + 本项目”按实际加载顺序形成的最终数据库为准，不能只看本仓库中的同名文件。

项目当前目标版本和身份以 `.metadata/metadata.json` 为准：

- 玩家可见名称：`FFPA — Firefall Flavor Pack`
- Mod ID：`com.wyb.2050-firefall-personal-adapter`（保留既有发布与存档连续性）
- Victoria 3：`1.15.*`
- 已声明依赖：`2050: The Fire Falls`、Firefall 1.15 Compatibility、`[1.15] Tech & Res`、`[1.15] Community Mod Framework`
- README 约定的运行顺序：Community Mod Framework → Kuromi’s AI → Tech & Res → Auto-Apply PMs → Auto-Apply Automation PMs → World Wonder Redux → 2050: The Fire Falls → Firefall 1.15 Compatibility → Core Balance Adapter → Building Pruning → Building Pruning: Tech & Res Compatibility → Tech & Res Auto PM Adapter → Cultural Settlement System → Firefall Flavor Pack → Tech & Res Firefall Setting Adapter
- Auto-Apply PMs 的 Workshop ID：`3353797125`
- Auto-Apply Automation PMs 的 Workshop ID：`3344726320`
- Tech & Res 的 Workshop ID：`3472248460`

后面三个 Workshop ID 已归外部 Auto PM Adapter 的生成器与兼容逻辑所有；本项目只为完整加载栈登记它们。两个 Auto-Apply Mod 的当前 metadata ID 为空，不得在本项目中伪造依赖关系。

## 2. 开工前必须执行

1. 运行 `git status --short --branch`，确认用户已有修改。不得覆盖、回退、暂存或提交不属于当前任务的改动。
2. 用 `rg --files -uu -g '!/.git/**'` 盘点文件，用 `rg -n` 同时搜索定义、引用、本地化键和持久变量。
3. 确认游戏根目录、Workshop 根目录、目标 Mod、依赖版本与真实加载顺序。路径是环境输入，不得把新的机器绝对路径写进可复用实现。
4. 对要改的顶层键，依次检查原版、Tech & Res、Firefall 和本项目的最终定义；只有外部 Auto PM Adapter 的变更才需要额外检查两个 Auto-Apply Mod。
5. 在当前安装版本的相同目录、相同脚本类别、相同 scope 中寻找已工作的语法先例。IDE 提示和旧 Wiki 只能作为线索。
6. 先确定下文中的模块所有者，再改文件。跨模块修改必须说明接口变化和拆分影响。

## 3. 总体依赖方向

允许的依赖方向如下；反向引用或环形引用需要先设计显式桥接接口：

```text
游戏原版
  ├─ Firefall ───────────────┬─ 外部 Core Balance Adapter
  │                          └─ FFPA Firefall Flavor Pack
  ├─ Tech & Res ─────────────┬─ 外部 Core Balance Adapter
  │                          ├─ 外部 Auto PM Adapter
  │                          ├─ 外部建筑清理兼容包
  │                          └─ FFPA Firefall Flavor Pack 的数值环境
  ├─ 外部 Building Pruning（无依赖）
  ├─ Auto-Apply PMs ─────────┐
  └─ Auto-Apply Automation ──┴─ 外部 Auto PM Adapter

FFPA Firefall Flavor Pack
  ├─ 东地中海模块
  │  ├─ TUR / BYZ 身份与成立链
  │  ├─ 日志、迁移与共同体状态机
  │  └─ 帝国地区建设 ──> 西方整合桥接 ──> 东地中海风味事件
  ├─ 北美模块：本地工程与近邻统一
  └─ 未来国家或地区模块（共享相同依赖，内部状态相互隔离）
```

`localization/`、`.metadata/metadata.json` 和 on_action 数据库是共享接缝，不是可随意堆放业务逻辑的“公共模块”。共享文件中的每一组键仍归对应功能模块所有。

## 4. 功能模块边界

### 4.1 发布元数据与项目说明

**所有文件**

- `.metadata/metadata.json`
- `README.md`
- `AGENTS.md`
- `.gitignore`

**职责**

- 描述版本、依赖、加载顺序、玩家可见行为、诊断入口和维护约定。
- 元数据版本只在实际发布或用户明确要求时提升。

**边界**

- 不承载游戏脚本定义。
- README 只描述当前真实行为；外部拆分包的覆盖数字和诊断入口归各自 README 与报告所有。

### 4.2 外部 Core Balance Adapter 接口

以下功能及其运行时定义已经迁移到同级 `2050-firefall-core-balance`，不再由本仓库拥有：

- 50 年战后人口恢复、创新上限动态镜像和科技扩散；
- 七个制度顶层定义与贸易中心 PM 注入；
- 统一战争 10% 恶名；
- 殖民 AI 地区评分与 `NDiplomacy` 殖民形状。

外部 Mod ID 为 `com.wyb.2050-firefall-core-balance`，依赖 Firefall 与 Tech & Res，不依赖本项目。本项目也不声明对它的依赖；玩家同时启用两者时恢复拆分前的完整功能。

本项目不得重新定义、复制或调用该 Mod 的 `ffpa_refresh_innovation_cap`、统一战争对象、制度、贸易 PM、殖民评分或 define。双方只分别向原版启动/月度 on_action 登记唯一的模块包装入口。

### 4.3 外部 Tech & Res Auto PM Adapter 接口

Tech & Res 自动生产兼容已经完整迁移到同级 `ffpa-techres-auto-pm-adapter`：

- Mod ID：`com.wyb.ffpa-techres-auto-pm-adapter`；
- metadata 硬依赖：`tech.res`；
- 必要运行前置：Auto-Apply PMs `3353797125`、Auto-Apply Automation PMs `3344726320`；
- 独立拥有生成器、三份生成运行时、覆盖报告、决议、JE、按钮、阈值、状态机、on_action 和两种语言本地化。

两个 Auto-Apply Mod 是彼此及 Tech & Res 均独立的通用 Mod；只有外部适配器同时消费三者。外部适配器必须最后加载，当前两个 Auto-Apply Mod 的空 metadata ID 通过 README 和 AGENTS 登记，而不是伪造 Launcher dependency。

本仓库不依赖该适配器，也不得重新定义、复制或调用其 `ffpa_auto_pm_*`、`je_ffpa_auto_pm_*`、生成 ID、持久变量、guard 或上游 `REPLACE:` 对象。旧存档需要启用外部适配器才能继续获得原自动 PM 功能；技术 ID 和存档变量由外部包原样保留。

### 4.4 外部 Building Pruning 接口

低人力亏损建筑清理已经完整迁移到两个同级 Mod：

- `ffpa-building-pruning` / `com.wyb.ffpa-building-pruning`：无依赖主包，拥有日志、按钮、判定、通知、半年调度、玩家/AI 初始化和 44 个原版建筑清单。
- `ffpa-building-pruning-techres` / `com.wyb.ffpa-building-pruning-techres`：只依赖主包与 Tech & Res，通过替换两个可选扫描 effect 增加 28 个 Tech & Res 建筑。

主包导出 `ffpa_prune_private_optional_buildings` 与 `ffpa_prune_government_optional_buildings` 两个稳定扩展槽；兼容包是当前唯一替换者。本仓库不依赖上述两个 Mod，也不得重新定义、复制或调用其清理 effect、JE、消息、持久变量和扩展槽。

原有 `ffpa_private_building_pruning_active`、`ffpa_government_building_pruning_active` 等持久 ID 由主包原样保留；自动 PM 的初始化与 on_action 已与建筑清理完全解耦。

### 4.5 东地中海模块：国家身份核心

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

### 4.6 东地中海模块：日志、迁移与风味状态机

**所有文件/切片**

- `common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt`
- `common/journal_entries/ffpa_byzantine_restoration_campaigns.txt`
- `common/journal_entries/ffpa_turkish_reconstruction_programs.txt`
- `common/journal_entries/ffpa_eastern_mediterranean_precursors.txt`、`common/journal_entries/ffpa_turkish_route_pillars.txt`
- `common/{script_values,scripted_buttons,scripted_triggers,scripted_effects,scripted_guis}/ffpa_turkish_route_pillars*.txt`（含单独命名的 `ffpa_turkish_route_pillar_buttons.txt`）
- `common/scripted_buttons/ffpa_turkish_frontier_buttons.txt`
- `common/company_types/ffpa_turkish_companies.txt`（两家公司共用原版名贵商品，见 §7）
- `gui/ffpa_turkish_route_pillars.gui`、两份 `ffpa_turkish_route_pillars_l_*.yml`
- `music/ffpa_superevent_cues.txt`、双语 `ffpa_superevent_cues_l_*.yml`：全仓仅六首超事件触发曲（TUR 四首、BYZ 两首，`mood = no`），不设日常情绪曲和播放器分类；六首用户本地提供音源均已转码为 Ogg 并启用对应事件 cue；公开发布前必须核验外部录音与改编授权及补全署名。音源交接见 [视听计划 §3](docs/superpowers/specs/2026-12-09-tur-art-and-audio-plan.md)。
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
- TUR 重铸 T1–T8：五个东地中海前身及建国超事件；三路线选择不按政体排除，高门共同体与宪章并行，九次中段选择与九项终局制度通过 `ffpa_tur_overhaul_migrated_v2` 兼容旧档。十前线新增高加索与汉志，逐月时钟、战时顺延、三年撤回/五年超时冷却、安置与前身叙事保持原标记；已有完整领土可满足前线链前置。
- 共和国六矢改革（含共和宪政）与区域协约、总署四阶段陆桥与两家公司、三线唯一终局 `ffpa_tur_route_terminal_v2`、`ffpa_tur_*_v2` 进度/选择/事件票据及治理三阶段均属存档 API。共和国终局 `.119` 的改革门槛为至少四矢，六矢全部完成另触发 `.130`。央地七因子与首都储备只由已有调度推进，展示适配器只读。
- 三项本土工程沿用完成标记与强化永久州修正；海峡防务选择复用原 `ffpa_tur_straits_convention_choice_v1 = 3` 幂等迁移州 v1 修正至 v2，补发一次永久国家修正。三场治理会议 27 项地区×路线制度仅对实际工程州结算十五年修正，原 `*_settlement_model_v1` 值 1/2/3 与 fired 标记不变，既有八年修正保留而不重放。
- 陆桥阶段只读 `ffpa_tur_landbridge_stage{1,2,3,4}_in_progress`/既有 `*_v2_visible`：当前已解锁未验收或阶段三待议定时在进行；第四阶段需第三阶段选择落定。央地 `ffpa_tur_center_reform_stage{1,2,3}_{in_progress,complete}` 映射当前活动变量与已完成阶段，不增加存档变量。四项工程已接入共享的 CMF 逐州视图生成器。纹章与裁切复核沿用独立视觉交接卡。
- T6–T8 后端验证须运行 `tests/check_tur_overhaul_v2.py --game-root GAME --firefall-root FIREFALL`（含四项工程、三会议、动态国名、13 SGUI、双语禁词及音频入口）。静态解释不代替引擎验收；详见 [TUR 重铸规约](docs/superpowers/specs/2026-12-09-tur-overhaul-design.md)。
- 共和国与重建总署路线在终局后分别获得两项利益集团名称和三个专属 trait；两个身份包不按终局细分选项继续分支。
- TUR 的 11 州成立核心永久宣称，以及按建国路线分层、一次一条、15–20 年限期的十条边疆收复前线；临时宣称使用逐州来源标记，超时或撤回后只清理未实现的自有宣称。
- TUR 路线终局后的“中枢与行省”“面包与首都”，以及 BYZ 双重重建终局后的“罗马人的公共体”与提前解锁（再加冕完成或开战区即启）的“军役户与权门”四项治理日志；四者分别使用平衡、消耗性储备、三支柱独立修复与 24 月冷却双模按钮、以及带胜利闭环的单向结构压力，不共享统一模板。
- BYZ 军户日志包含扩张与现代压力源及三阶段 12 个月硬门槛改革：军役户籍立即落实职业军队或大规模征兵，田产清丈减半结构压力，三阶段总参谋部与军需安置院完工后永久提供全国福利金修正、触发《帝国军制大典》（`ffpa_flavor.66`）二选一永久遗产，并设置 `ffpa_byz_military_reform_complete_v2` 正式胜利关闭日志。
- 通过完整替换 Tech & Res `je_ottoman_empire_collapse`，只对 FFPA 管理的 TUR 排除旧奥斯曼崩溃并迁移活动实例；未标记 TUR 保留上游行为。
- BYZ 七大战区收复的御前会议入口（`ffpa_flavor.39`）：巴尔干/安纳托利亚使用建国核心宣称，外围五战区开线按州授予并清理未取得的自有临时宣称；采用月度计时（并镜像至各战区已过月数警告进度条）配合战时/博弈延缓到期与和平期主动撤回按钮（`ffpa_flavor.64`），每战区提供差异化永久州与国家奖励及重做 5 年和议/凯旋选择与分档行省安置，七战区全部收复触发超事件《重铸地中海秩序》（`ffpa_flavor.65`）。
- `namespace = ffpa_flavor` 的既有东地中海事件 ID 空间，以及新增 TUR 内容专用的 `namespace = ffpa_tur_flavor`。
- `on_country_formed`、月度迁移检查、首次选举和 BYZ 公民权白名单州动态整合入口。
- BYZ 成立时与 TUR 取得奥斯曼共同体身份时的一次性 trait 分配；`ffpa_byzantine_interest_group_traits_v1`、`ffpa_byzantine_devout_loyal_trait_v1`、`ffpa_ottoman_interest_group_traits_v1` 分别门控旧档补发及 BYZ 虔信者忠诚槽的东正教归正。
- 版本化迁移、一次性事件标记、共同体三轴进退和清理路径。

**边界与风险**

- 变量名带 `_v1` / `_v2` 的键都是存档 API，不是可清理的命名噪音。
- `ffpa_tur_state_project_v1` 的值 1/2/3 分别固定表示高门、共和国、重建总署；路线终局、工程、海峡和地区治理选择变量同样属于存档 API。后续政体变化不得自动重写建国路线。
- `ffpa_tur_republic_interest_group_identity_v1` 与 `ffpa_tur_directorate_interest_group_identity_v1` 是路线身份包的旧档补发门控；只能在严格 TUR、匹配路线且终局选择已存在时设置。
- `ffpa_tur_front_<front>_complete_v1`、`ffpa_tur_front_<front>_retry_cooldown_v1`、`ffpa_tur_front_<front>_resolution_pending_v1`、`ffpa_tur_temporary_claim_<state>_v1`、十条前线 JE 与 `ffpa_tur_flavor.60–84/.161–166/.170–179` 都是存档 API；州范围或状态语义变化时必须版本化迁移。
- TUR 十条前线与 BYZ 七场光复战役的 `*_owner_tracking_v1`、`*_owner_snapshot_v1`、`*_completion_predecessor_v1`、`*_completion_predecessor_ready_v1`，以及 `ffpa_tur_restoration_predecessor_tracking_migrated_v1`、`ffpa_byz_restoration_predecessor_tracking_migrated_v1` 都是叙事用存档 API；其含义固定为当前活动前线中最后转入本国的目标 state 实例之直接前所有者，不得改作主要敌国或开战对象。
- BYZ 七场光复战役的 `ffpa_byz_<region>_postwar_target_v1`、`ffpa_byz_restoration_postwar_tracking_migrated_v1`、临时档位变量、七项行政负担、七项持续财政负担、三项州修正与 `ffpa_flavor.100–106` 均为战后安置存档 API；新目标只登记日志期间实际转入 BYZ 的州，旧活动日志迁移时只补记仍未整合的自有目标州，完成、失败或失效必须按地区清理。
- 四项治理日志的 `ffpa_tur_register_*_v1`、`ffpa_tur_capital_*_v1`、`ffpa_byz_public_*_v1`、`ffpa_byz_public_incorporated_sol_v2`、`ffpa_byz_dynatoi_*_v1`、`ffpa_byz_military_reform_*_v1`、`ffpa_byz_military_reform_complete_v2`、`ffpa_byz_polity_route_v2`、`ffpa_gre_path_v1`、`ffpa_gre_new_rome_ambition_v2`、`ffpa_byz_<region>_campaign_months_v2`、`ffpa_byz_renovatio_imperii_complete_v1`、改革完成与福利变量、四项 JE 与原生进度条镜像，以及 `ffpa_tur_flavor.90–92`、`ffpa_flavor.50–52`、`ffpa_flavor.60–66` 均为存档 API；失败只清理运行时冷却与未完成工程，不得删除已完成改革或已落实法律。详情见 [2026-12-05 BYZ 东罗马系统全面重铸设计规约](docs/superpowers/specs/2026-12-05-byz-overhaul-design.md)。
- ensure/migration effect 必须幂等；月度入口不得反复发奖励、重置有限期限或遍历全世界建筑。
- 事件链应保持“未初始化 → 可用 → 运行中 → 完成/失败/取消”的显式状态；每条异常路径都要清理临时状态。
- 本模块可消费地区建设模块导出的完成变量和查询 trigger，但不得直接重写地区日志内部状态。
- TUR 的地区治理只在既有地区建设实际完成后触发，不自动授予历史宣称，也不得复制 BYZ 的分区光复战役结构。
- TUR 历史宣称只由边疆收复状态机授予；地区治理会议仍不得添加宣称或直接读取前线 JE 内部状态。

**内部所有权**

- 这是东地中海内部的状态机职责，不再拆成独立物理 Mod。
- 西方整合事件继续消费地区建设导出的稳定查询，不直接读取 15 个日志的内部字段。

### 4.7 东地中海模块：帝国地区建设与西方整合桥接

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
- 完成变量和 modifier 名称是旧存档接口；地区更名时保留技术 ID。
- 这是东地中海内部唯一允许的“建设 → 风味”桥；不要让事件直接检查 15 个日志的内部字段。

**内部所有权**

- 地区建设、西方整合 bridge 与风味事件继续随东地中海模块一同发布，不再拆成独立物理 Mod。
- 内部仍通过完成变量和查询 trigger 维持单向“建设 → 风味”数据流，避免形成隐式循环。

### 4.8 开发技能与调研文档

**所有文件**

- `skills/`
- `docs/`

**职责与边界**

- `skills/` 是开发代理说明，不会被 Victoria 3 加载；修改它不等于修改 Mod 行为。
- `docs/flavor-design-toolkit.md` 是新增国家或地区风味时的长期创作参考；其中组件均为可选项，不构成内容规模或栏目齐全度的验收门槛。
- `docs/` 中的调研和拆分设计必须注明上游、版本、差异、有意排除项和验证限制。
- 实际模块产生新的可复用风味要素时，可以继续扩展工具箱；不得要求既有模块为形式统一而反向补齐。
- 自动 PM 生成器、生成产物与覆盖报告归外部 Auto PM Adapter，不得复制回本仓库。
- 这些文件应纳入版本控制，不要因为不是运行时脚本就加入 `.gitignore`。

### 4.9 北美模块：本地工程、近邻统一与美国政治经济

**所有文件**

- `common/government_types/00_ffpa_american_governments.txt`、`common/ideologies/ffpa_north_american_ideologies.txt`、`common/scripted_effects/ffpa_north_american_identity.txt` 与两份 `ffpa_north_american_identity_l_*.yml` 属于 USA 静态身份和一次性初始化。
- `common/{journal_entries,scripted_triggers,scripted_effects,script_values,scripted_buttons,scripted_progress_bars,static_modifiers,on_actions,customizable_localization,decisions,scripted_guis}/ffpa_north_american*.txt`（宪章与生成表单独保存，不供东地中海复用）
- `common/journal_entry_groups/ffpa_north_american_group.txt`：北美与 USA 六个日志所属的 `je_group_ffpa_north_america`（「大陆与联邦」/ Continent and Union，`themed = yes`），横幅为 `gfx/interface/illustrations/journal/ffpa_je_group_illu_na_continent_union.dds`；分组名键在两份 `ffpa_north_american_l_*.yml` 中
- `events/ffpa_north_american_events.txt`、`events/ffpa_american_political_events.txt`、`events/ffpa_american_economic_events.txt`、`events/ffpa_american_governance_events.txt`
- `localization/{english,simp_chinese}/ffpa_north_american_l_*.yml`、`ffpa_north_american_economy_l_*.yml`、`ffpa_north_american_governance_l_*.yml` 与 `ffpa_usa_charter_rules_l_*.yml`
- `tests/check_north_america_local_recovery.py`、`tests/check_north_america_union.py`、`tests/check_north_america_preflight.py` 与独立开发测试包 `tests/probes/north_america/`
- `tests/check_north_america_activation.py` 验证前身激活／恢复脚本子集，不替代引擎选州、弹窗和读档验证。

**行为、状态和边界**

- USA 七类政府必须严格限定 `country_definition = cd:USA`，保留对应原生继承／换届回调。普通共和分支排除技术官僚制、一党制，全部分支排除摄政及王室领地联盟；其余治理原则由上游处理，不改国家名或法律。
- `ffpa_usa_ensure_identity_v1` 仅由既有北美成立回调和 USA 宪章月度包装调用，八个集团改名，四个重点集团分配五项理念；`ffpa_usa_flavor_names_v1`、`ffpa_usa_flavor_ideologies_v1` 是独立的一次性存档标记。仅转换明确存在的通用／现代来源，不覆盖未知国家变体，不重建集团、不改 trait、不发奖、不重播政治或宪章。缺失集团／来源按已处理跳过；月度不强制恢复，离开及返回 USA 不清除／重放既有身份。
- USA 大陆市场主义与地方宪政主义通过全球生成器的国家优先名单接续；只改名单并生成，不手改生成文件或改写全球理念定义。学院派公民共和主义只拥有治理／权力立场，公民自由主义替换普通与现代自由主义，独占本包的公民权／自由／高等教育立场，避免旧自由主义同时反对多元文化。修改身份须运行 `tests/check_global_ig_positions.py`（含 USA 源引用、1,260 组法律条件和真实脚本子集），另跑本地化与 USA 宪章回归；不等同于引擎政府选择、理念合成或存读档证明。
- 当前实现《州界之间》《一个更大的共同体》及 `ffpa_na_flavor.1–5`，以及 USA《重新缔结联邦》与 `ffpa_usa_flavor.1–9`（政治会议及宪章）。现已增加 USA《大陆市场》《规模的力量》与 `ffpa_usa_flavor.10–15` 六场经济/公司事件，以及 USA《联邦的承诺》与六场治理事件；教育科研仍不是已实现行为；不得向既有东地中海调度器加入北美业务，也不改变 USA 成立条件或战争目标。
- USA 政治由自身 JE 月度 pulse 调度；`ffpa_usa_political_stage_v1` 的0–4为已议定数量，四项选择值1/2及完成、serial变量为存档接口。相邻选择六个月冷却，四项齐备且合法性至少40、官僚余额非负连续十二个月完成。延期须经按钮恢复；身份失效中断稳定期并作废事件序号，保留已定制度。
- `ffpa_usa_ensure_journals_v2` 由建国回调（前身议程清理后）与既有宪章月度包装调用，只给 strict USA 补挂缺失且符合条件的政治／近邻日志；不得重开已完成政治日志、重发奖励或额外推进月数。建国自动宪章入口检查 requested 而非 initialized，允许 JE 先初始化；旧档补挂仍不自动申请宪章。
- 政治奖励在选项结算时唯一发放，不在完成或初始化时重发。代表资格与监督选择由《联邦的承诺》消费；教育科研尚未实现。修改时另运行 `tests/check_usa_politics.py`；其有限脚本解释不等于引擎测试。
- `ffpa_usa_charter_*_v1` 为一次性宪章存档接口：stage的0/1/2/3对应治理/权力/经济草案及签署，三组枚举0为保留现法，其余按事件选项固定排序；initialized/requested/submitted/signed/abandoned/closed与serial防重。初始化不重开五年窗口，离开 USA 结束未结算机会。
- 宪章月度包装只处理 USA；原生立法开始/结束挂钩只追踪已完整提交且窗口内被阻挡的草案。到期后的单次三个月答复期只允许签署既有草案或维持现制，后续立法不能续期。JE 完成后的决议只复用原入口，不新增日志或重置期限。
- 签署只激活八部白名单中不同于现法的法律，代价一次24个月；先经济、再权力、最后政体，避免共和制回调把新投票法改成独裁制。未解决的属民制等法律依赖及王室领地关系阻止相关签署。`tools/generate_usa_charter_rules.py` 拥有结构 trigger、冲突 custom loc 与双语规则文本；上游变更须重新审阅后生成。运行 `tests/check_usa_charter.py --game-root GAME --upstream CMF --upstream KAI --upstream TECHRES --upstream WWR --upstream FIREFALL --upstream FIREFALL_COMPAT`，静态解释不能证明引擎中的逐次激活与回调顺序。
- USA 经济独占 `ffpa_usa_market_*_v1`、`ffpa_usa_industry_*_v1`、`ffpa_usa_company_*_v1` 和 `ffpa_usa_economy_*_v1`；两项 JE、六场事件与公司政策均为存档接口。工业 route 的1/2固定为集中/地方，company_policy 的1/2固定为扩大准入/骨干企业；初始化不得重算开工基数与目标，月度恢复不得推进月份。
- 经济条件仅查询本土49州范围的自有实例；九类制造行业使用明确建筑白名单。市场稳定十二个月、工业十八个月后保存验收州列表；奖励选项只访问列表中仍归本国的州，结算清空列表。后续扩张不补发工程。JE 保持至事件奖励确认，ready 表示已经验收而非已经领奖。
- 市场永久公司名额 +1；工业互斥方案为永久名额 +2及公司建造 +10 个百分点十年，或永久公司吞吐量 +10 个百分点及公司建造 +20 个百分点十年。公司事件消费实际持股公司，不硬编码品牌、不新增依赖、不创办公司或改写建筑所有权。所有奖励只有选项结算一个发放入口。
- 经济事件通过 pending/serial 与一个月结算冷却防重，重开按钮作废旧票据。身份失效中断未验收连续期并取消两笔在途付费项目，保留已验收列表、基数、路线、一次性标记和永久成果；返回 USA 不重新收费或刷新有限收益。经济完成标记由《联邦的承诺》消费，只开启风险领域，不修改经济奖励。
- USA 常驻治理独占 `ffpa_usa_gov_*_v1`、`je_ffpa_usa_federal_promise_v1` 与 `.30–31/.40–41/.43–44`；由政治/工业完成标记分别幂等解锁。六个按钮共享实际 guard，恢复包装不推进月份；JE 自身月度 pulse 唯一推进治理、履约与危机。
- 信用/风险各自24次整备、12月连续危机与12月修复。政治8年、经济5年惩罚由失败转换立即施加、同轮不刷新；事件只通知，单领域不取消另一领域收益。失败仅取消本领域加速，身份失效取消所有未完项目、保留指标/选择/冷却/惩罚日期，返回不再给予整备。
- 三笔治理费用在启动时固定年GDP比例÷52、一年原生到期，原生期限结束后的月度核验结算一次；只汇总仍有效费用。审查/救济最多十二次月度效果，加速与审查各一个共享槽；普通争议 pending/serial、一次性标记与18月冷却不可重置。
- 本土生活水平采用各自州实例的36次历史与同州群当前人口权重；仅自有本土州/白名单制造建筑参与。所有权改变/新州回调只清带有本模块标记的历史。不得将全国均值替代为已验证本土均值；州分裂/合并和引擎缓存仍待实机核对。
- `tests/check_usa_governance.py --game-root GAME` 解释实际治理脚本子集；修改另跑 USA 展示/事件、本地化和原北美检查。该检查不替代引擎访问器、预算、原生计时、UI、AI与存读档验证。新展示沿用 `ffpa_usa_journal_presentation.gui`，治理 GUI/custom loc/value 只读，不由界面发奖励。
- 修改经济另运行 `tests/check_usa_economy.py`；其实际脚本子集测试不证明引擎公司/列表 scope、失效州引用、分裂合并、UI、AI、预算显示或存读档。原生恢复包装登记在既有北美 on_action 文件，禁止重复声明其通用挂钩。
- 四场宪章事件使用原版窗口，九场 USA 事件显式请求 popup。签署按钮与 effect 共用序号／阶段／可签署条件；`ffpa_usa_charter_applying_v2` 仅在同步改法期间阻止回调重入，`ffpa_usa_charter_changes_pending_v2` 仅记录本次变更。全部所选法律落实后才收费、登记 signed 并关闭；失败清理两个临时量与 pending，保留草案／期限及 `ffpa_usa_charter_apply_failed_v2`，供手动重试和诊断。不得自动重放旧版已 signed 的草案或按月强制改法。
- `ffpa_na_` 独占本期美国前身对象，身份门控为 15 个 strict country definition；本土白名单为 Firefall USA 成立清单去掉波多黎各后的 49 个州区域。
- `je_ffpa_na_local_recovery_v1`、`ffpa_na_local_*_v1` 变量、州修正与两个事件 ID 为存档接口。route 的 1/2/3 固定表示农产加工、基础工业、交通集散；target 保存实际 state 实例，index 仅用于开工前选州。
- complete 与 progress_event 为一次性门控，清理不得删除；notice_pending 仅用于半年事件排程，choice_pending 用于工程选择。失效/成立清理删除临时项目状态，不移除已获州奖励。不得让重复打开的旧事件修改新目标。
- `ffpa_na_local_eligible_v2` 统一工程日志可见、激活、失效与补挂条件；缺失目标本身不销毁仍有候选州的日志。选州从实际选中州直接向 owner 写 target，索引明确从 root 读取，空选择回退固定 position=0，不复用继承的保存 scope。初始化保留有效工程；目标失效时自身月度 pulse 清理旧方向／待处理标记并重选，保留完成和半年事件一次性标记。
- `ffpa_na_predecessor_journals_monthly_v2` 独立包装调用 `ffpa_na_ensure_predecessor_journals_v2`，只给 15 个 strict 前身补挂缺失且符合条件的两项日志，不处理 USA、不推进工程月数、不重新发奖。五场 `ffpa_na_flavor.1–5` 调用显式请求 popup；不得把补挂改为自动替玩家启动工程或统一议程。修改后运行 `tests/check_north_america_activation.py`。
- 使用原生 JE 激活和自身月度 pulse；月度只扫描当前工程州建筑，选择只扫描自有州，不遍历世界或人口。独立 `on_country_formed` 包装仅负责身份变化清理。
- 完成需 3 级合格建筑、60% 就业、80% 市场接入，连续 12 个月；半年进展事件每国一次。所有交通事件及专精奖励使用基础设施吞吐量修正。
- `tools/generate_north_american_provinces.py` 拥有两个 `ffpa_north_american_union_provinces.txt` 生成表（effect 与 trigger）；更新地图时从真实上游重新生成并运行 `--check`，不得手抄省份或改变旧档快照语义。`common/ai_strategies/ffpa_north_american_strategies.txt` 只新增自有战略。
- `je_ffpa_na_union_agenda_v1` 是重复议程界面，内部状态 0/1/2/3 固定为待议/活动/待接收/结算中；`ffpa_na_union_p_<province>_v1` 是启动领土快照。serial 为旧弹窗防重标识，cleanup 保留 serial/cooldown，成立国家时清理未结算议程。
- USA 直接完整持有49个大陆区域且状态0、无待答复提案时正式完成；新增永久 `ffpa_usa_union_complete_v1` 阻止补挂。`ffpa_usa_union_integration_v1` 为日志激活期间 USA 专属整合速度 +25%，冷却仍有效，失效／完成移除；不要在单轮 cleanup 移除常驻效果或已获五年奖励。
- 轮换、提案及接收入口与事件选项共用实时条件。`ffpa_na_union_reply_cooldown_v2` 仅限制接收会议每月重开一次；重开递增既有 serial，使旧答复失效。省份生成器同时拥有本土完整归属、候选有界查询和单目标实时所有权 guard，不手改生成表。
- 月度在十年期限内验收完整领土后进入状态2，战争仅延迟接收；状态1期限已过则锁定取消。状态2领土再丢失恢复活动检查，旧档状态2保留待接收资格。终局必须等最后一轮接收结算完成，不因暂无候选结束。
- 月度只核对活动目标所在州的快照；AI 空闲重选最多每年一次。严格 15 前身或 USA 门控；任何战争/已参与博弈期间保守延迟结算，不在后台自动转移领土。
- 完整取得全部快照省份才能结算。接收州获得完整五年奖励；省份访问中的临时州标记防止同州重复发放，结束后清理。全国红利刷新不叠加；同州市场/政府修正互斥。
- 独立 on_claim_added 包装只给匹配 claimant/region 的活动来源标记外部重授；若本模块自身通知延后到达也保守保留宣称。重复已有宣称可能不回调，尚不能证明所有外部来源都可识别。消亡国家的 JE 失效回调与州修正继承仍须实机验证。
- 每次修改运行上述三个检查和 `tests/validate_localization.py`。静态检查不证明原生激活、变量索引选州、AI、读档或分裂/合并继承；用户明确禁止本机启动游戏，保留这些待验项。开发测试包不会由主 Mod 自动加载。

### 4.10 全球政治风味：利益集团立场

- 独占 `common/ideologies/ffpa_global_ig_ideologies.txt`、`common/{scripted_effects,scripted_triggers,on_actions}/ffpa_global_ig_*.txt`、两份 `ffpa_global_ig_l_*.yml`、`tools/generate_global_ig_compat.py`、`tests/check_global_ig_positions.py` 和 `docs/global-ig-compatibility.json` 登记的生成副本。
- 八项 `ideology_ffpa_global_ig_*` 对象是存档 ID；只替换指定集团中的已知通用来源，不重建集团、不改 `on_enable`、人口、领袖、特质或法律效果。月度入口仅访问八个固定映射，无人口、州、建筑遍历。
- `ffpa_global_ig_has_*` / `add_*` / `remove_*` 是 IG scope 身份接续接口；`ffpa_global_ig_ensure_positions_v1` 为 country scope。国家模块通过明确源映射消费接口，不改写全球定义。已知国家专属理念和后期新自由主义优先；无关国家变体不视为默认来源。
- TUR/BYZ 继续拥有国家理念转换。新增 `ffpa_tur_global_ig_bridge_v1`、`ffpa_byz_global_ig_bridge_v1`、`ffpa_tur_provincial_compact_global_ig_bridge_v1`、`ffpa_byz_imperial_symphonia_global_ig_bridge_v1` 是一次性接续标记；不得清除原迁移标记、猜测路线、重播事件或重发奖励。
- USA 国家身份由北美模块拥有；全球 helper 只登记 `ideology_ffpa_usa_continental_market`、`ideology_ffpa_usa_local_constitutionalism` 的国家优先关系，不负责分配或推断 USA 路线。
- 生成器按原版 → CMF → Tech & Res → Firefall 解析同路径遮蔽、`replace_paths` 和普通/REPLACE 顶层对象；有关 INJECT 必须先合并审查，不得静默忽略。兼容副本只改三类精确理念读写命令，源摘要与逆向等价检查保护其余字段。
- 旗帜模板桶及 `00_code_on_actions.txt` 使用同路径文件遮蔽；原生 `_on_actions.md` 禁止同名入口叠加 effect，不得将其改为额外 effect 块。修正案、决议、日志、政党、游说团体和进度条用显式 REPLACE 覆盖已有对象。其余类别沿用各自的输出格式。所有覆盖均在 JSON 清单登记，不手改生成结果。
- 原版 IG 初始化留给原生机制，随后补挂；俄语专用 `99_ru_custom_loc.txt` 不在英中支持范围。上游更新后运行生成器 `--check` 和新检查，参数均为 `--game-root GAME --upstream CMF --upstream KAI --upstream TECHRES --upstream WWR --upstream FIREFALL --upstream FIREFALL_COMPAT`；人工复核后才重新生成。另跑本地化、东地中海可达性及 TUR 路线身份回归。检查不证明引擎合并、理念优先级、AI 或读档。

## 5. 共享接缝与唯一所有者规则

| 共享接缝 | 当前使用者 | 规则 |
|---|---|---|
| `common/on_actions/ffpa_eastern_mediterranean_on_actions.txt` | 东地中海成立、TUR/BYZ 迁移、选举、公民权州同步、战区前所有者快照 | 仅调度 TUR/BYZ；州所有权变化先以十五组 tracking 标记过滤，新州按活动 JE 与地区白名单补建快照，其他州所有权、新州和整合入口仍须先用白名单、owner 或既有 modifier 轻量过滤，不得吸收全局经济功能。 |
| `common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt` | 风味、共同体、地区建设 | 技术 ID 前缀决定内部所有者；整理文件时按定义完整移动，不复制。 |
| `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt` | 风味与地区建设 | 地区模块导出查询 trigger，风味模块消费；禁止反向读取风味内部变量。 |
| `events/ffpa_eastern_mediterranean_events.txt` | TUR/BYZ 风味与西方整合 | 共享 `ffpa_flavor` namespace；新增 ID 先搜索冲突，不重编号旧事件。 |
| `events/ffpa_turkish_flavor_events.txt` | TUR 三路线、工程与地区治理 | 独占 `ffpa_tur_flavor` namespace；不向未来地区模块开放，也不覆盖上游事件。 |
| `localization/english/ffpa_l_english.yml` | 东地中海与未来地区模块 | 每组键归明确地区所有；改玩家可见技术对象时同步更新。 |
| `localization/simp_chinese/ffpa_l_simp_chinese.yml` | 东地中海与未来地区模块 | 与英文保持键集合一致，不得只补一种语言。 |
| `gfx/interface/icons/ffpa_icons/*.dds`、`gfx/interface/illustrations/journal/ffpa_je_group_illu_*.dds`、`gfx/event_pictures/ffpa/ffpa_scene_*.dds` | 自制美术表现层（各地区共用资产，引用归各地区） | 由 `tools/ffpa_png_to_dds.py` 从 `../ffpa-art-src/` 生成，不手改；改母图后运行转换并用 `--check` 确认。日志、事件与图标的对应见美术计划附录 A 与第 2 批记录；不得再用 `timed_modifier_icons` 作事件或日志图标。场景图只产出 `_wide`（宽屏事件窗，1920×756）与 `_event`（原版默认事件窗，1700×1200），`_letter` 已停用；改动后运行 `python3 tests/check_event_picture_sizes.py`。 |
| 两份 `ffpa_turkish_flavor_l_*.yml` | TUR 三路线、路线利益集团身份、工程与治理会议 | 两种语言保持完全相同的键集合与 UTF-8 BOM；不得把 TUR 新键回填为上游覆盖。 |
| `.metadata/metadata.json` | 风味合集发布外壳 | 只有发布身份或依赖变化才改；不得因内部模块增加而更换既有 Mod ID。 |

跨地区调用优先使用命名清晰的 scripted effect、scripted trigger 或稳定顶层对象。除明确登记的存档接口外，禁止直接读取另一个地区模块的临时变量。

## 6. 覆盖与冲突登记

以下对象不是普通新增定义，修改前必须对最终数据库做差异检查：

| 顶层键/数据库 | 方式 | 原因 | 必查上游 |
|---|---|---|---|
| `BYZ` 国家/成立/动态名/旗帜 | 新建或替换 | Firefall 最终库缺少/改变 BYZ | 原版、Firefall |
| `je_greek_nationalism` | 同路径单对象替换（静默停用） | 停用原版 19 世纪希腊民族主义及 `greece.5` 人口撤离，改由自有 `je_ffpa_gre_hellenic_destiny_v1` 承接 GRE → BYZ | 原版、Firefall |
| `formation.3` | 同名事件完整替换 | 保留原版通知与威望流程（保持超事件窗），通过 `ffpa_grant_byzantine_core_claims_v3` 仅授予巴尔干与安纳托利亚核心永久宣称，外围五战区改为开线按需授临时宣称 | 原版、Firefall |
| `je_ottoman_empire_collapse` | 同名日志完整替换 | 排除 FFPA 管理的 2050 TUR，并在旧活动实例失效时清理 T&R 崩溃运行状态；其余上游语义保持不变 | Tech & Res |
| 全球理念兼容清单中的对象与文件 | 生成的同键覆盖／四个同路径副本，详见 `docs/global-ig-compatibility.json` | 保持新旧理念在政党、事件、法律条件、后期转换及旗帜模板中的身份连续性；不新增这些内容 | 原版、CMF、Tech & Res、Firefall |
| `je_greek_nationalism_reason`、`je_greek_nationalism_lobby`、`greece.1.t/d/f/a/b`、`greece.4.t/d1/d2/f/a/b/c`、`greece.5.t/d/f/a/b` | 同名本地化键替换 | 将原版十九世纪希腊叙事改写为核战与大崩溃后新兴希腊国家对旧世界纲领的再解释，并按克制、伟大理想与东罗马路线显示不同结局 | 原版及任何后加载的希腊事件/本地化 Mod |
| `TUR_ADJ`、`GRE_ADJ` | 同名本地化键替换 | 将 Firefall 英文中误作国名的 `Turkey`、`Greece` 恢复为形容词 `Turkish`、`Greek`；简中同步登记同形词 | 原版、Firefall 及任何后加载的国家本地化 Mod |
| `party_agrarian`、`party_anarchist`、`party_communist`、`party_conservative`、`party_fascist`、`party_free_trade`、`party_liberal`、`party_military`、`party_radicals`、`party_religious`、`party_christian`、`revolutionary_party_name`、`party_social_democrats` | 同名本地化键替换 | 通过 scripted GUI 为 BYZ 返回专属党名，并为其他国家返回原版通用名称 | 原版及任何后加载的党名/本地化 Mod |

文件名前缀 `00_`、`zzz_`、`zzzz_` 只是加载排序工具，不等于安全覆盖。不得仅通过改文件名解决冲突；必须记录目标顶层键、操作语义和后加载者。

统一战争、殖民、制度和贸易中心覆盖登记归外部 Core Balance Adapter；自动 PM 的 40 个上游 replacement 归外部 Auto PM Adapter。若本项目需要消费外部结果，只能通过稳定的最终数据库对象，不得复制覆盖。

## 7. 命名、作用域与存档兼容

- 新增自有技术 ID 使用 `ffpa_` 前缀，并继续细分为地区或国家前缀。现有东地中海沿用 `ffpa_tur_`、`ffpa_byz_`、`ffpa_region_`；新地区不得复用这些空间。
- 新事件使用独立的地区 namespace；`ffpa_flavor` 保留给既有东地中海事件，`ffpa_tur_flavor` 保留给 TUR 新状态机，两者均不供未来地区模块复用。
- 覆盖上游 ID 时保留上游名字，并在文件头注释来源、目标版本、覆盖原因和预期差异。
- trigger 不产生副作用，effect 改状态，script value 算数值，modifier 描述叠加量；不能跨类别照搬语法。
- 每次跨 country/state/building/market/strategic region scope 时，在复杂实现旁写明进入和返回的 scope。
- Firefall 的可成立国家在开局可能没有全局 country 对象。凡“当前国家必须是 TUR/GRE/BYZ”的排他身份门控，必须在 country scope 使用 `country_definition = cd:TUR`、`cd:GRE` 或 `cd:BYZ`；不得把 `c:TAG ?= this` / `c:TAG ?= ROOT` 作为唯一身份断言。
- `?=` 只用于目标对象允许不存在的可选 scope，例如外部国家关系、战争对象、保存 scope、事件目标或已经先用 `exists` 保护的 actor。审查时必须按 scope 与意图区分，禁止对 `c:TAG ?=` 做全仓盲目替换。
- 标识符可能包含连字符；工具和正则不得只接受字母、数字和下划线。
- 持久变量、event target、JE 状态、动态 modifier、事件 ID 和生成 ID 都是存档 API。
- 旧键含义变化时创建新版本键并在幂等 ensure effect 中迁移；不要静默复用，也不要仅为“整洁”删除 `_v1` / `_v2` 键。
- 新游戏初始化、旧存档补发和周期刷新是三个入口，必须分别验证。
- 高频 AI 评分和月度 pulse 保持轻量；全世界、全州、全建筑遍历使用最低必要频率。

### 公司、国家集团与事件的六条约束

1. Victoria 3 `1.15.3` 的 `CGoodsPool::SPrestigeEntry::_Amounts[3]` 对每种 `base_good` 只提供槽位 0–2。按完整加载集核对，禁止新增第 4 项。满槽时共用有效名品，例如苏美尔埃蒂用 `prestige_good_generic_steel` 和 `prestige_good_generic_tools`，欧亚干线用 `prestige_good_oerlikon_engines` 和 `prestige_good_baku_oil`。
2. `create_power_bloc` 至少配一组匹配身份的 `primary_for_identity`。创建与 `add_principle` 都要检查 `unlocking_identity` 和 `blocking_identity`。贸易联盟以 `internal_trade` 或 `external_trade` 为主要原则组，禁用 `market_unification`。
3. 延迟或月度调度的一次性事件在 `immediate` 清除 `*_scheduled*` 时同步设置 `*_fired*`，调度与触发都要防重入。参见 `ffpa_tur_flavor.1`、`.40`、`.41`。
4. 选项的永久修正直接写入选项或显式预览。悬浮时尚未执行选项，不能靠本次才写入的变量决定是否显示奖励。
5. 事件 `desc` 和 `flavor` 不得复用 `option.name`。行政大典用 `.145.desc`、`.145.flavor`，保留 `.145.d`、`.145.f` 给第 4、6 项。
6. 路线终局逐区检查“已完成或已完整持有”（`complete OR owned`）。高门 `.139` 的七条边疆统一用 `ffpa_tur_front_prereq_*_satisfied_v2`，旧档迁移覆盖 `hejaz_red_sea`。只查 `*_complete_v1` 会卡住提前取得领土的存档。

### 旧档、公司和月度刷新

- 从变量写入点反查所有读者，包括公司 `attainable`、按钮、进度条、预测值、AI 和事件。搜索 `_choice_v`、`_terminal_v` 等存档键时不要限定政治路线前缀。阶段完成与玩家已经作答是两件事。
- 缺失表示“未选”时，数值相等判断沿用已验证的 `?=` 写法。大小比较、运算及跨对象读取先检查变量或目标是否存在。不能补写默认选择来消除报错。把派系或公司条件放在 `hidden_trigger` 中只改变显示。
- 移除修正的动作必须写在持有检查的分支内，在真正持有它的国家或州执行。补挂日志前同时核对活动和未激活实例。路线事件和旧档迁移共用恢复入口，连续调用两次要保持相同结果。
- 改动后按[回归表](docs/journal-regression.md)补测未选、已选、缺目标与重复刷新。模拟器若把缺值默认为 0，另加缺值读取断言或检查实际条件树。

## 8. 本地化与文件格式

- 新增或审校风味文本、日志表现与事件窗口前，优先阅读统一风格总纲 [docs/agent-style-guide.md](docs/agent-style-guide.md)、[2026-12-05 日志表现层与事件弹窗统一设计规约](docs/superpowers/specs/2026-12-05-je-ui-and-event-window-standard-design.md) 与 [风味设计工具箱第 7 节](docs/flavor-design-toolkit.md#7-叙事与本地化原则)。全面对标 Victoria 3 原版与 Victorian Century 的历史纵深、真实政治博弈与多体裁风味段，同时按文本槽位分层控制修辞密度：叙事槽位保留贴合现场与时代分量的庄重书面语（不为去修辞而削成干瘪简报），建筑/PM/决议/修正 `_desc` 采用庄重凝练的现代书面语平铺直叙，事件选项写成克制果断的政务/外交决断（禁用破折号喊话与成语口号）；彻底摒弃“科员账本风”、“大火/烈火/天火/核浩劫”与“复归/铁序”等中二词汇、“衙署/俱生怨怼”等错位古词与生硬半文言，以及“殿堂/高地/全面飙升”等宣传式拔高词；日志按钮 `_desc` 精简为 1–2 句 `#lore` 政策意图，不复述原生 `效果：` 已展示的修正、数值与时长。
- 新增或润色 JE、事件及其选项，或调整相关文本排版与内容链时，使用更新后的仓库技能 [Victorian Century 风味写作与组织](skills/victoria3-victorian-century-flavor/SKILL.md)。
- 样式、窗口与表现层遵循 [docs/agent-style-guide.md](docs/agent-style-guide.md) §3 及 `gui/ffpa_textformatting.gui`：全仓事件以 **V3 原版默认事件窗**为主力，统一使用深色底板语义色板；超事件与宽屏事件按该指南 §3.4 限量；`com_event_window_letter_paper` / `letter_image` / `telegram` 及浅色墨水色板 `#ffpa_ink_*` 已停用（本地化引用保持为 0，定义仅休眠保留）；日志正文不堆放文字效果墙、奖励剧透、失败全文或危机文字表，先核实同版本概念、图标与作用域安全再投入运行文件。
- 新增任何玩家可见对象时，同步添加英文和简体中文键，并检查两份文件的键集合。
- 保留现有文件的 BOM、换行符、缩进和编码；不要因小改动重写整份脚本或本地化文件。
- 技术 ID 用于脚本和日志，显示文本使用本地化键。
- 本地化文件首行语言头必须保持正确；Victoria 3 本地化通常要求 UTF-8 BOM。
- 不在本地化中承诺脚本没有实现的精确阈值、持续时间或覆盖数量。

## 9. 验证标准

### 9.1 每次修改的最低静态验证

- `.metadata/metadata.json` 能被 `ConvertFrom-Json` 解析。
- 修改文件的花括号、字符串、注释和顶层键结构正常。
- 新增引用能在“最终加载栈”中找到，而不只是本仓库。
- 新增玩家可见对象同时有英文和简体中文本地化。
- 同一 Mod 内没有意外重复顶层键；有意重复/注入要说明操作语义。
- 必跑 `python3 tests/check_playset_guardrails.py --game-root GAME --content-load CONTENT_LOAD_JSON`。清单须按实际顺序列出本机可读目录，本包只出现一次。五项检查覆盖名贵商品槽位、国家集团原则、进度条样式与单行说明、事件防重入、事件键冲突与占位文本。按每种基础商品最多 3 项审查，脚本允许上游已有超限清单原样保留，须单列报告。用 `--list-prose` 复核短文警告，另按[回归表](docs/journal-regression.md)核对悬浮与终局路径。
- 玩家可见入口、调度包装与其 readiness trigger 中的 TUR/GRE/BYZ 排他身份门控使用 strict `country_definition`；保留的 `c:TAG ?=` 必须能说明对象为何允许不存在。
- 全仓日志 `possible`、非隐藏 `outcome.trigger`、按钮 `possible` 与决议 `possible`（含嵌套 `scripted_trigger` 与 `REPLACE:` 替换定义）不得裸露 `has_variable` 或 `var:` 比较；运行 `python3 tests/check_visible_variable_conditions.py` 确认全仓可见条件树零泄漏。
- `git diff --check` 没有新增空白错误；但不要为通过检查而格式化用户无关文件。

### 9.2 Auto PM Adapter 拆分集成验证

- 本仓库不得再包含自动 PM 运行时、生成器、生成产物、覆盖报告、本地化键、持久变量引用或调度调用。
- 外部适配器必须独立携带全部 517 个顶层键、两种语言各 26 个键和 40 个上游 replacement。
- 迁移前后生成器、三个生成脚本和覆盖报告的 SHA-256 必须一致。
- 外部包与本项目不得互相依赖、调用或重复定义自有顶层键。
- 旧存档需启用外部适配器才能继续获得原自动 PM 状态机和界面。

### 9.3 建筑清理修改的额外验证

- 本仓库不得再包含建筑清理运行时文件、本地化键、持久变量引用或调度调用。
- 外部主包的私有/公有原版清单必须一致；外部兼容包的私有/公有 Tech & Res 清单也必须一致，且两包清单不得交叉。
- 主包单独启用时不得解析 Tech & Res 建筑 ID；兼容包只能替换两个已登记的可选扫描 effect。
- 同时启用两包时，战争、补贴、保护建筑、正利润和高雇佣率仍能分别阻止删除，且只在实际删除后发送通知。
- 新旧存档分别验证默认变量、日志挂载和原持久设置的继承。

### 9.4 东地中海模块修改的额外验证

- Firefall 开局尚无 TUR/GRE/BYZ country 对象时，其他国家不得获得其政府类型、决议、JE、事件、迁移变量或国家集团候选名称；对应 tag 形成后这些内容只对正确 country definition 开放。
- GRE 自有《爱琴海的十字路口》（`je_ffpa_gre_hellenic_destiny_v1`）现代希腊与新罗马雄心双路线互斥且不锁君主制，原版 `je_greek_nationalism` 与 `greece.5` 人口撤离不再生效；BYZ 成立保留已有宣称，`formation.3` 只授予巴尔干与安纳托利亚核心宣称；TUR 不被替换。
- BYZ《新罗马再加冕》不重复验收 10/12 领土，三条政体路线（`ffpa_byz_polity_route_v2`）互斥且均开启《罗马人的共同体》；共同体三轴支持各自加速因子，完成奖励不重复。
- BYZ 外围五大战区仅在御前会议开线时授予并清理未取得的自有临时宣称；月度计时在战争或承诺外交博弈中延缓到期，和平期主动撤回按钮施加 3 年较轻惩罚与冷却；七战区差异化州/国家永久奖励、5 年和议/凯旋选择与全七战区超事件 `ffpa_flavor.65` 分别可达。
- 运行 `python3 tests/check_byz_overhaul_v2.py`（附带 `--game-root` / `--upstream` 时核验安装库 modifier 类型、军事科技与军工建筑）。
- TUR 三条建国路线在新档中分别可达且互斥；旧档可从奥斯曼共同体/文化和安纳托利亚公民权可靠迁移，无法识别的重建总署旧档只出现一次人工确认入口。
- TUR 三条路线各自的三场里程碑事件、终局选择和临时状态只能触发一次；政体变化只暂停不符合条件的完成检查，不改写建国路线。
- 黑海、高原和丘库罗瓦—幼发拉底工程只奖励实际工程州，连同安纳托利亚干线满足四选三后计划大会只触发一次；海峡三种制度互斥并只作用于 TUR 拥有的东色雷斯。
- 鲁米利亚、东方水利贸易和非洲港口治理会议只消费既有地区完成查询，不授予宣称、不重复触发，也不读取地区 JE 内部字段。
- TUR 新旧档均补齐 Firefall 成立清单中的 11 州核心宣称；已有领土或其他来源宣称不被重写，核心宣称不因前线结束或标签变化清理。
- 共和国、重建总署和高门只显示各自前线及正确解锁顺序；活动或待结算前线占用唯一槽位，成功、部分超时、主动撤回、战争中延迟结算和五年重试均能幂等收尾。
- 临时宣称只在边疆委员会授权时添加；清理必须同时要求逐州来源标记，保留已取得州和启动前已有的宣称，前线成功不得自动完成地区建设。
- FFPA 管理的 TUR 不显示或完成 Tech & Res 奥斯曼崩溃日志；旧活动实例失效时不拆分领土，并在一年清理窗口吸收已排程事件对 TUR 崩溃变量的回写；未标记 TUR 保持上游行为。
- TUR 常驻央地日志的两个极端计时分别推进且离开极端会倒退；首都供应异常严格对应谷物、首都运输、首都电力和首都市场接入四项，失败后的首都地区与国家修正均随时间衰减，并固定留在失败时的首都州。
- BYZ 公共体的法统、全国福祉和公共认同条件不交叉复用，全国州判定每月只扫描一次已整合州（已整合州人口加权生活水平基线封顶 `18.0`）；单柱独立修复、24 月冷却双模按钮（健康态主动施政 / 异常态稳控修复）、五年失败冷却和重试初态分别可达。
- BYZ 权门压力按现代/扩张压力源（含活动战区、恶名、路线与强势集团）、旧式法律和三个改革阶段正确累加；提前解锁（再加冕完成或开战区即启）；三阶段 12 个月硬门槛改革完工后落实军制法、永久福利金与 `ffpa_flavor.66` 永久军制遗产并胜利关闭日志；违约暂停工程，改革疲劳与高压强制入口互斥，失败保留已完成阶段、军制法和永久福利修正。
- 所有失败、取消、政体变化、标签形成和旧存档路径都能清理或迁移状态。
- 地区建设只奖励实际覆盖州；完成状态可稳定触发一次西方整合事件。
- 公民权整合速度只作用于 BYZ 拥有的未整合西方白名单州，未来取得、失去、完成整合和身份变化路径能补发或清理。
- BYZ 新旧档分别获得五个专属 trait，虔信者忠诚槽归正为原版东正教回退的 `ig_trait_be_fruitful_and_multiply`，其余三个未替换槽位保持原版；高门 TUR 只在取得 `ffpa_ottoman` 后获得三个专属 trait，两个已改名集团的其余三个槽位及未改名虔诚集团的 Mecelle 等原版 trait 不受影响。
- 共和国与重建总署在各自终局前不得获得路线身份包；终局后分别改名两个利益集团并替换三个指定 trait 槽位，其他原版槽位保留，三个终局细分选项使用同一身份包。
- 五个 trait/身份迁移变量设置后不得在月度 pulse 重复写槽位；旧档已有名称或终局变量时仍必须补发对应 trait。
- 动态国名、政府称号、党名、旗帜、国家集团候选名称和两种语言在主要政体路径下显示正确。

### 9.5 Core Balance 拆分集成验证

- 本项目不得再包含统一战争、殖民塑形、通用平衡或对应本地化键。
- 新旧 Mod 的自有顶层键不得重复；原版 on_action 接缝只比较各自唯一的包装列表。
- 同时启用 Core Balance 与本项目时，创新刷新与东地中海迁移分别到达，且互不调用对方的 effect；建筑清理与自动 PM 分别由各自外部包独立调度。
- 旧存档需同时启用两个 Mod 才能保持拆分前的完整功能。

### 9.6 运行时证据

依次区分以下五层，不要把“定义存在”当成“功能生效”：

1. 文件被加载且没有被后加载内容覆盖。
2. 顶层定义成功解析。
3. on_action / JE / decision / event 调度入口实际到达。
4. trigger 在正确 scope 成立，effect 确实执行。
5. 最终状态未被上游或另一模块回写、回滚或覆盖。

检查 Victoria 3 用户目录下 `logs/debug*.log`、`error*.log`、`game*.log` 的最新文件和轮转文件。错误归因必须同时依据 script location、最终定义来源、触发时间和调用链。

无法启动游戏时，交付说明必须分别列出：已静态确认、已由生成器断言、已由日志确认、仍需游戏内验证。

## 10. Git 工作约定

- 本仓库可能长期有用户未提交工作；开工和交付都运行 `git status --short --branch`。
- 未经明确要求，不执行 `git add`、`git commit`、`git reset`、`git checkout --`、`git clean`、rebase 或 force push。
- 新分支默认使用 `codex/` 前缀。
- 不把 `.metadata/`、`localization/`、生成脚本、生成产物、覆盖报告、迁移文档或 `skills/` 加入 `.gitignore`。
- 大型生成文件是运行时产物，允许体积大；评审时重点看生成器差异、覆盖数字和哈希，而不是逐行阅读数十万行生成代码。
- 不把本机游戏路径、Workshop 路径、日志、存档、崩溃转储、编辑器状态或发布压缩包提交进仓库。

## 11. 风味合集扩展约定

统一战争、殖民塑形和全局平衡已经整体迁移到 `2050-firefall-core-balance`，建筑清理已经迁移到无依赖主包与可选 Tech & Res 兼容包，自动 PM 兼容已经迁移到 `ffpa-techres-auto-pm-adapter`。东地中海身份、状态机、地区建设和风味作为合集的第一个内部模块保留，不再进行物理拆分。

新增国家或地区风味时依次执行：

创作层先参考 `docs/flavor-design-toolkit.md` 提炼核心玩家幻想、独有矛盾并选择最小必要组件；工具箱不是强制流程。随后按以下硬性工程步骤实施：

1. 确认它继续以 Firefall 与 Tech & Res 为固定依赖；如需新的硬依赖或独立启停，先重新判断物理发布边界。
2. 登记地区所有者、文件前缀、事件 namespace、持久变量、本地化键和上游覆盖对象。
3. 分别设计新游戏初始化、旧存档补发和周期刷新入口，并使用唯一的轻量 on_action 包装 ID。
4. 仅在真实联动出现时导出 scripted trigger/effect；不得预建通用框架或直接读取另一地区的临时变量。
5. 建立新增前后的顶层键与本地化键清单，确认没有与东地中海或外部拆分包产生意外重复。

## 12. 交付格式

完成任务时简要报告：

- 修改了哪个模块及其文件。
- 是否改变跨模块接口、上游覆盖或存档 API。
- 执行了哪些静态、生成器和运行时验证。
- 哪些结论仍需游戏内确认。
- 当前 Git 分支与工作树状态；不得把用户原有修改冒充为本次改动。


## CMF 表现层接缝

### 地区工程与结果提示

- 先在外层绑定 `JournalEntry.GetCountry`，再在独立列表上使用 `Country.AccessStates`。保留活动态、空模型、逐州可见性和 `State.ZoomToCapital`。不要恢复引擎拒绝的 `JournalEntry.GetCountry.MakeScope.AccessCountry.AccessStates` 链。
- 正文用 `Country.GetCustom` 或 `State.GetCustom`。不要通过 `ExecuteTooltip()` 拼接正文。结果预览直接展开标题和详情，连同间接引用的双语键一起检查，阻止第二层悬停。进度条名的独立预测提示继续按下文处理。
- 州修正按真实持有条件和类型键显示。避免用翻译后的名称匹配或在横幅内嵌套州与定时修正列表。保留国家定时修正原有期限提示。
- 条件变动后执行 `python3 tools/generate_cmf_project_widgets.py`，再加 `--check` 复核。以生成器覆盖的全部工程、图标栏和预览为检查范围，不能只修复崩溃时显示的一个条目。

### 通用布局与进度条

完整规约见 [2026-12-05 日志表现层与事件弹窗统一设计规约](docs/superpowers/specs/2026-12-05-je-ui-and-event-window-standard-design.md) 与 [docs/agent-style-guide.md](docs/agent-style-guide.md) §3：

- CMF ID：`com.github.Victoria-3-Modding-Co-op.Community-Mod-Framework`；Workshop `3385002128`。本地核对版本 1.68.2，必须在本包前加载；不覆盖其源码。
- **共用布局基元（硬约束）**：`gui/ffpa_journal_layout.gui` 集中定义三个全仓共用 GUI type——`ffpa_journal_modifier_banner`（`560×120` 顶栏横幅右侧 `fade_left_simple` 渐变图标栏，单图标 `35×35`，`wrap_count = 4`，派生组件必须在 `blockoverride "buffs"` 最外层设 `visible` 防止空态残框）、`ffpa_journal_crisis_section`（`504×0` 零高度折叠、`504×2` 分隔线、区块间距 `6`、`#ffpa_crisis_header` 标头、危机条间距 `4`）与 `ffpa_journal_crisis_bar`（`504×30` 只读红条）。未来任何新模块凡需顶栏修正图标或危机倒计时区，**必须复用**上述三类共用基元，**禁止**各地区另抄独立布局、在同日志中复用相同占位图标，或再新增 `custom_widget_container_1` 挂载。
- **全面回归 V3/CMF 原生进度条与 VC 条面风格**：旧 `gui/ffpa_cmf_progress_bars.gui` 已删除，严禁再覆写 `com_custom_widget_container_scripted_progress_bars`（会导致 `ScriptedProgressBar.GetDesc` 无法解析 `[JournalEntry...]` 与红条变蓝）。全仓 35 条日志使用 42 条 FFPA 原生进度条（22 条绿条、1 条中性平衡条、19 条红条），采用 Victorian Century 风格（禁止整行 `#tooltippable` 下划线、整数统一 `|0` 省去 `.00`、危机条名不含内部冒号、冷却与关键数值统一 `#v` 高亮），条身用原生 `GetPeriodicProgressBreakdown`。其余常规条名由只读 `common/script_values/ffpa_journal_forecasts.txt`、`common/scripted_guis/ffpa_journal_forecasts.txt` 与双语 `localization/*/ffpa_journal_forecasts_l_*.yml` 在 country scope 通过 `#tooltip:...` 提供逐行月度预测（前置布尔条件行只示已满足/未满足不附 `+0`，末行为每月合计）。5 条常驻治理日志的 10 条危机计时独立渲染在 `custom_widget_container_4`。
- **纯净化日志分区**：当前生效修正使用原生 `modifiers_while_active`（静态生命周期修正，如 TUR 三条建国日志）或顶栏右侧 `custom_widget_container_je_icon` 紧凑 `35×35` 图标栏（国家修正沿用原生提示，同类州修正合并并显示静态说明）；移除 4 组与进度条或完成条件重复的常态 `status_desc`；完成与失败详情收归原生 `outcome`（`event_outcome_desc` 内同层显示事件名与详情）；正文与容器严禁再堆砌文字效果墙、完成剧透、失败全文或“危机计时·最近结算”文字块；玩家可见条件零裸变量（自然短句集中于 `localization/*/ffpa_journal_ui_l_*.yml`，由 `tests/check_visible_variable_conditions.py` 永久把关）。
- **事件窗口收口**：常规事件一律回归原版默认事件窗（省略 `gui_window`）；特殊窗口沿用统一名单（6 个超事件、10 个宽屏和 1 个上游 tabloid）；`com_event_window_letter_paper`、`letter_image`、`telegram` 与 `#ffpa_ink_*` 引用清零。
- `gui/ffpa_eastern_mediterranean_cmf.gui`、`common/customizable_localization/ffpa_eastern_mediterranean_cmf.txt` 和两份 `ffpa_eastern_mediterranean_cmf_l_*.yml` 归东地中海；北美对应 `gui/ffpa_north_american_cmf.gui`、`common/customizable_localization/ffpa_north_american_cmf.txt` 和两份 `ffpa_north_american_cmf_l_*.yml`，不得互读地区状态。
- `*_conditions_factor_*`、`*_healthy_v1_factor_*` 是从既有条件拆出的查询接口，模拟与显示共用；计算脚本的 `desc` 只命名实际贡献，不改变数值。粮仓分档公式由原月度入口调用，不能再添加一份原生周期增长。
- 改革/会议阶段格（BYZ 军制改革 `ffpa_byz_cmf_reform_phases`、USA 政治会议 `ffpa_usa_cmf_political_phases`）挂载于按钮上方的 `custom_widget_container_2`，直接读取既有 stage 并提供悬浮说明与下一步指引；禁止增加不存在的立法成功率或停滞抽签。
- 地区工程的 `ffpa_regional_development_cmf` GUI、scripted GUI、script values、customizable localization 与双语文本归地区建设模块；北美对应展示文件归北美模块。`tools/generate_cmf_project_widgets.py` 从原 JE 条件和北美建筑白名单生成这些只读文件，修改条件后重新生成，不手改生成物。地区逐州条件保留单个 state 的判定，建筑等级不能跨州汇总；北美贡献采用已建成 level 与原就业门槛，不能使用包含队列的扩建等级。
- 表现层改动必跑：`python3 tests/check_cmf_presentation.py`、`python3 tests/check_cmf_project_views.py`、`python3 tests/check_visible_variable_conditions.py` 与 `python3 tests/validate_localization.py`（配合对应模块回归）；改动事件场景图或其引用时追加 `python3 tests/check_event_picture_sizes.py`。静态检查不代表游戏内实机视觉效果。

### USA 日志表现层

- `ffpa_usa_journal_presentation` 同名 GUI、scripted GUI、script values、customizable localization 和双语文件归 USA，均为只读展示；不增加存档变量、计时器或调度。
- 顶部 `custom_widget_container_je_icon` 承载紧凑修正图标；政治阶段格位于按钮上方 `custom_widget_container_2`；条件与履约组件挂在 `custom_widget_container_3`。主进度条走原生渲染与条名预测悬浮；《联邦的承诺》的两项危机计时由 `custom_widget_container_4` 按条件显示；未解锁领域隐藏对应操作状态；近邻统一组件仅对 strict USA 显示，前身国家保留原描述。
- 条件行必须与原经济判定一致；修改门槛时同步更新展示。运行 `python3 tests/check_usa_journal_presentation.py --game-root GAME --cmf-root CMF`、`python3 tests/check_usa_event_presentation.py`，并执行原 CMF、可见变量、本地化和相关 USA 检查。静态检查不证明实际布局、悬浮作用域或读档。

### TUR / BYZ 共用准入条件

- `ffpa_byz_foundation_territory_ready_v1` 是无状态 country trigger，用于 BYZ 成立准入：10/12 完整地区且必须包含东色雷斯、阿提卡（不再锁定君主制；`je_ffpa_byz_new_rome` 已于 2026-12-05 去重，不再重复检查该领土条件）。不可仅修改原生成立比例而漏改精确条件。
- 共用较低门槛适用于玩家与 AI。主动共同体因子位于 `ffpa_eastern_mediterranean_triggers.txt` 的 `*_conditions_factor_*`；不得误改旧日志兼容条件或 0–60 进度机制。
- TUR 参数以 [2026-09-21 准入设计](docs/superpowers/specs/2026-09-21-eastern-accessibility-design.md) 为记录，GRE/BYZ 最新参数以 [2026-12-05 BYZ 重铸规约](docs/superpowers/specs/2026-12-05-byz-overhaul-design.md) 为准；追加运行 `python3 tests/check_eastern_accessibility.py` 与 `python3 tests/check_byz_overhaul_v2.py`。
