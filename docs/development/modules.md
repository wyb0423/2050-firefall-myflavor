# 模块依赖、覆盖与发布

本文件是[仓库规约](../../AGENTS.md)的一部分。代码路径相对仓库根目录。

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

## 总体依赖方向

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
  ├─ 北美模块：前身与美国共享六区事件，美国独立推进三支柱、八区工程、大陆统一与施政
  └─ 未来国家或地区模块（共享相同依赖，内部状态相互隔离）
```

`localization/`、`.metadata/metadata.json` 和 on_action 数据库是共享接缝，不是可随意堆放业务逻辑的“公共模块”。共享文件中的每一组键仍归对应功能模块所有。

## 发布元数据与项目说明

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

## 外部 Core Balance Adapter 接口

以下功能及其运行时定义已经迁移到同级 `2050-firefall-core-balance`，不再由本仓库拥有：

- 50 年战后人口恢复、创新上限动态镜像和科技扩散；
- 七个制度顶层定义与贸易中心 PM 注入；
- 统一战争 10% 恶名；
- 殖民 AI 地区评分与 `NDiplomacy` 殖民形状。

外部 Mod ID 为 `com.wyb.2050-firefall-core-balance`，依赖 Firefall 与 Tech & Res，不依赖本项目。本项目也不声明对它的依赖；玩家同时启用两者时恢复拆分前的完整功能。

本项目不得重新定义、复制或调用该 Mod 的 `ffpa_refresh_innovation_cap`、统一战争对象、制度、贸易 PM、殖民评分或 define。双方只分别向原版启动/月度 on_action 登记唯一的模块包装入口。

### 战后过渡法接口

`tools/generate_postwar_compat.py` 读取实际播放集，以 Core Balance 的 Mod ID 判断六法是否启用。Core 必须先于本包加载。切换时按 [README](../../README.md#战后过渡法兼容) 同时重建理念和美国制宪文件。未启用 Core 时，理念补丁只含注释，制宪按其余依赖生成。

`tools/postwar_ideologies.tsv` 管理 33 个理念的 55 处立场。生成的 `common/ideologies/zzzz_ffpa_postwar_ideologies.txt` 只对本包的 `ideology_ffpa_*` 做 `INJECT`，逐组保留源立场与顺序。52 组追加一项意见。新设三组仅含该过渡法意见，分别是共和保守主义的配给和医疗站、乡村自治主义的医疗站。小市民不新增军制立场。Core 管理其他来源的理念和法律，双方不互相重复注入。三国的 `00_ffpa_*_governments.txt` 在通用看守委员会政府之前匹配。

## 外部 Tech & Res Auto PM Adapter 接口

Tech & Res 自动生产兼容已经完整迁移到同级 `ffpa-techres-auto-pm-adapter`：

- Mod ID：`com.wyb.ffpa-techres-auto-pm-adapter`；
- metadata 硬依赖：`tech.res`；
- 必要运行前置：Auto-Apply PMs `3353797125`、Auto-Apply Automation PMs `3344726320`；
- 独立拥有生成器、三份生成运行时、覆盖报告、决议、JE、按钮、阈值、状态机、on_action 和两种语言本地化。

两个 Auto-Apply Mod 是彼此及 Tech & Res 均独立的通用 Mod；只有外部适配器同时消费三者。外部适配器必须最后加载，当前两个 Auto-Apply Mod 的空 metadata ID 通过 README 和 AGENTS 登记，而不是伪造 Launcher dependency。

本仓库不依赖该适配器，也不得重新定义、复制或调用其 `ffpa_auto_pm_*`、`je_ffpa_auto_pm_*`、生成 ID、持久变量、guard 或上游 `REPLACE:` 对象。自动 PM 功能需启用外部适配器；技术 ID 和存档变量由外部包原样保留。

## 外部 Building Pruning 接口

低人力亏损建筑清理已经完整迁移到两个同级 Mod：

- `ffpa-building-pruning` / `com.wyb.ffpa-building-pruning`：无依赖主包，拥有日志、按钮、判定、通知、半年调度、玩家/AI 初始化和 44 个原版建筑清单。
- `ffpa-building-pruning-techres` / `com.wyb.ffpa-building-pruning-techres`：只依赖主包与 Tech & Res，通过替换两个可选扫描 effect 增加 28 个 Tech & Res 建筑。

主包导出 `ffpa_prune_private_optional_buildings` 与 `ffpa_prune_government_optional_buildings` 两个稳定扩展槽；兼容包是当前唯一替换者。本仓库不依赖上述两个 Mod，也不得重新定义、复制或调用其清理 effect、JE、消息、持久变量和扩展槽。

原有 `ffpa_private_building_pruning_active`、`ffpa_government_building_pruning_active` 等持久 ID 由主包原样保留；自动 PM 的初始化与 on_action 已与建筑清理完全解耦。

## 调研与设计文档

**所有文件**

- `docs/`

**职责与边界**

- 开发代理技能统一维护在全局技能库（`victoria3-mod-development`、`victoria3-cmf`），不再在仓库内保存副本。
- `docs/flavor-design-toolkit.md` 是新增国家或地区风味时的长期创作参考；其中组件均为可选项，不构成内容规模或栏目齐全度的验收门槛。
- `docs/` 中的调研和拆分设计必须注明上游、版本、差异、有意排除项和验证限制。
- 实际模块产生新的可复用风味要素时，可以继续扩展工具箱；不得要求既有模块为形式统一而反向补齐。
- 自动 PM 生成器、生成产物与覆盖报告归外部 Auto PM Adapter，不得复制回本仓库。
- 这些文件应纳入版本控制，不要因为不是运行时脚本就加入 `.gitignore`。

## 全球政治风味：利益集团立场

- 独占 `common/ideologies/ffpa_global_ig_ideologies.txt`、`common/{scripted_effects,scripted_triggers,on_actions}/ffpa_global_ig_*.txt`、两份 `ffpa_global_ig_l_*.yml`、`tools/generate_global_ig_compat.py`、`tests/check_global_ig_positions.py` 和 `docs/global-ig-compatibility.json` 登记的生成副本。
- 八项 `ideology_ffpa_global_ig_*` 对象是存档 ID；只替换指定集团中的已知通用来源，不重建集团、不改 `on_enable`、人口、领袖、特质或法律效果。月度入口仅访问八个固定映射，无人口、州、建筑遍历。
- `ffpa_global_ig_has_*` / `add_*` / `remove_*` 是 IG scope 身份接续接口；`ffpa_global_ig_ensure_positions_v1` 为 country scope。国家模块通过明确源映射消费接口，不改写全球定义。已知国家专属理念和后期新自由主义优先；无关国家变体不视为默认来源。
- TUR/BYZ 继续拥有国家理念转换。新增 `ffpa_tur_global_ig_bridge_v1`、`ffpa_byz_global_ig_bridge_v1`、`ffpa_tur_provincial_compact_global_ig_bridge_v1`、`ffpa_byz_imperial_symphonia_global_ig_bridge_v1` 是一次性接续标记；不得清除原迁移标记、猜测路线、重播事件或重发奖励。
- USA 身份归[北美模块](north-america.md)。全球 helper 保留两个旧专属来源，并按下面的八项优先映射识别新理念，避免月检覆盖美国的开局与演进。名称省略 `ideology_ffpa_usa_` 与 `_v2`。分配与演进由国家脚本负责。

| 全局源 | 美国优先理念 |
|---|---|
| `paternalistic`、`hierarchic` | `states_rights` |
| `laissez_faire` | `commerce_recovery`、`commerce_modern` |
| `reactionary` | `local_autonomy`、`open_civic` |
| `patriotic` | `civic_order` |
| `isolationist` | `agrarian_protection`、`modern_farm_coop` |
| `moralist` | `denominational_tradition`、`civic_charity` |
| `proletarian` | `labor_defensive`、`labor_modern` |

- 生成器按原版 → CMF → KAI → Tech & Res → WWR → Firefall → Firefall 兼容包解析同路径遮蔽、`replace_paths` 和普通/REPLACE 顶层对象；有关 INJECT 必须先合并审查，不得静默忽略。兼容副本只改三类精确理念读写命令，源摘要与逆向等价检查保护其余字段。
- 旗帜模板桶及 `00_code_on_actions.txt` 使用同路径文件遮蔽；原生 `_on_actions.md` 禁止同名入口叠加 effect，不得将其改为额外 effect 块。修正案、决议、日志、政党、游说团体和进度条用显式 REPLACE 覆盖已有对象。其余类别沿用各自的输出格式。所有覆盖均在 JSON 清单登记，不手改生成结果。
- 原版 IG 初始化留给原生机制，随后补挂；俄语专用 `99_ru_custom_loc.txt` 不在英中支持范围。上游更新后运行生成器 `--check` 和新检查，参数均为 `--game-root GAME --upstream CMF --upstream KAI --upstream TECHRES --upstream WWR --upstream FIREFALL --upstream FIREFALL_COMPAT`；人工复核后才重新生成。另跑本地化、东地中海可达性及 TUR 路线身份回归。检查不证明引擎合并、理念优先级、AI 或读档。

## 共享接缝与唯一所有者规则

| 共享接缝 | 当前使用者 | 规则 |
|---|---|---|
| `common/on_actions/ffpa_eastern_mediterranean_on_actions.txt` | 东地中海成立、TUR/BYZ 迁移、选举、公民权州同步、战区前所有者快照 | 仅调度 TUR/BYZ；州所有权变化先以十五组 tracking 标记过滤，新州按活动 JE 与地区白名单补建快照，其他州所有权、新州和整合入口仍须先用白名单、owner 或既有 modifier 轻量过滤，不得吸收全局经济功能。 |
| `common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt` | 风味、共同体、地区建设 | 技术 ID 前缀决定内部所有者；整理文件时按定义完整移动，不复制。 |
| `common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt` | 风味与地区建设 | 地区模块导出查询 trigger，风味模块消费；禁止反向读取风味内部变量。 |
| `events/ffpa_eastern_mediterranean_events.txt` | TUR/BYZ 风味与西方整合 | 共享 `ffpa_flavor` namespace；新增 ID 先搜索冲突，不重编号旧事件。 |
| `common/on_actions/ffpa_north_american_on_actions.txt` | 前身与美国 | 只追加建国、国家月检和立法起止四个包装。恢复与推进分离，前身只参与六区月检，建国和读档无前身状态依赖。 |
| `gui/ffpa_usa_journal_presentation.gui`、`gui/ffpa_north_american_cmf.gui` | 七条主线与八区工程 | 横幅按持有修正显示。清单和月度预测从 `tools/generate_cmf_project_widgets.py` 生成。 |
| `events/ffpa_turkish_flavor_events.txt` | TUR 三路线、工程与地区治理 | 独占 `ffpa_tur_flavor` namespace；不向未来地区模块开放，也不覆盖上游事件。 |
| `localization/english/ffpa_l_english.yml` | 东地中海与未来地区模块 | 每组键归明确地区所有；改玩家可见技术对象时同步更新。 |
| `localization/simp_chinese/ffpa_l_simp_chinese.yml` | 东地中海与未来地区模块 | 与英文保持键集合一致，不得只补一种语言。 |
| `gfx/interface/icons/ffpa_icons/*.dds`、`gfx/interface/illustrations/journal/ffpa_je_group_illu_*.dds`、`gfx/event_pictures/ffpa/ffpa_scene_*.dds` | 自制美术表现层（各地区共用资产，引用归各地区） | 由 `tools/ffpa_png_to_dds.py` 从 `../ffpa-art-src/` 生成，不手改；改母图后运行转换并用 `--check` 确认。日志、事件与图标的对应见美术计划附录 A 与第 2 批记录；不得再用 `timed_modifier_icons` 作事件或日志图标。场景图只产出 `_wide`（宽屏事件窗，1920×756）与 `_event`（原版默认事件窗，1700×1200），`_letter` 已停用；改动后运行 `python3 tests/check_event_picture_sizes.py`。 |
| 两份 `ffpa_turkish_flavor_l_*.yml` | TUR 三路线、路线利益集团身份、工程与治理会议 | 两种语言保持完全相同的键集合与 UTF-8 BOM；不得把 TUR 新键回填为上游覆盖。 |
| `.metadata/metadata.json` | 风味合集发布外壳 | 只有发布身份或依赖变化才改；不得因内部模块增加而更换既有 Mod ID。 |

跨地区调用优先使用命名清晰的 scripted effect、scripted trigger 或稳定顶层对象。除明确登记的存档接口外，禁止直接读取另一个地区模块的临时变量。

## 覆盖与冲突登记

以下对象不是普通新增定义，修改前必须对最终数据库做差异检查：

| 顶层键/数据库 | 方式 | 原因 | 必查上游 |
|---|---|---|---|
| `BYZ` 国家/成立/动态名/旗帜 | 新建或替换 | Firefall 最终库缺少/改变 BYZ | 原版、Firefall |
| `je_greek_nationalism` | 同路径单对象替换（静默停用） | 停用原版 19 世纪希腊民族主义及 `greece.5` 人口撤离，改由自有 `je_ffpa_gre_hellenic_destiny_v1` 承接 GRE → BYZ | 原版、Firefall |
| `formation.3` | 同名事件完整替换 | 保留原版通知与威望流程（保持超事件窗），通过 `ffpa_grant_byzantine_core_claims_v3` 仅授予巴尔干与安纳托利亚核心永久宣称，外围五战区改为开线按需授临时宣称 | 原版、Firefall |
| `je_ottoman_empire_collapse` | 同名日志完整替换 | 排除 FFPA 管理的 2050 TUR，并在旧活动实例失效时清理 T&R 崩溃运行状态；其余上游语义保持不变 | Tech & Res |
| `events/colonial_administration_events.txt` | 全球理念兼容生成器的同路径副本 | 仅改六条理念命令。事件 `.1` 的 a、b、e 保留 `firefall_grant_colonial_exploitation`，c 保留直接授法。还原理念命令后逐项对比上游全文 | 基础兼容包 1.1.x 提供默认效果，故土拓殖可覆盖 |
| 全球理念兼容清单中的对象与文件 | 生成的同键覆盖／四个同路径副本，详见 `docs/global-ig-compatibility.json` | 保持新旧理念在政党、事件、法律条件、后期转换及旗帜模板中的身份连续性；不新增这些内容 | 原版、CMF、Tech & Res、Firefall |
| `je_greek_nationalism_reason`、`je_greek_nationalism_lobby`、`greece.1.t/d/f/a/b`、`greece.4.t/d1/d2/f/a/b/c`、`greece.5.t/d/f/a/b` | 同名本地化键替换 | 将原版十九世纪希腊叙事改写为核战与大崩溃后新兴希腊国家对旧世界纲领的再解释，并按克制、伟大理想与东罗马路线显示不同结局 | 原版及任何后加载的希腊事件/本地化 Mod |
| `TUR_ADJ`、`GRE_ADJ` | 同名本地化键替换 | 将 Firefall 英文中误作国名的 `Turkey`、`Greece` 恢复为形容词 `Turkish`、`Greek`；简中同步登记同形词 | 原版、Firefall 及任何后加载的国家本地化 Mod |
| `party_agrarian`、`party_anarchist`、`party_communist`、`party_conservative`、`party_fascist`、`party_free_trade`、`party_liberal`、`party_military`、`party_radicals`、`party_religious`、`party_christian`、`revolutionary_party_name`、`party_social_democrats` | 同名本地化键替换 | 按 BYZ、TUR、USA 顺序选择专属党名，其余国家返回原版通用名称 | 原版及任何后加载的党名/本地化 Mod |
| `party_us_democrats`、`party_silver_legion`、`party_whig_party`、`party_republicans`、`party_peoples_party`、`party_constitutional_union_party`、`party_progressive_party` | 优先党名本地化 | `first_valid` 可先于通用党名命中。由 `common/scripted_guis/ffpa_usa_party_names_v2.txt` 仅对 `cd:USA` 返回现代名称，其他国家按双语原文回退 | 原版、CMF |
| `party_american_party`、`party_liberal_republican_party`、`party_radical_democracy_party`、`party_socialist_labor_party`、`party_workingmens_party`、`party_democratic_party`、`party_socialist_party_of_america`、`party_know_nothing_party`、`party_radical_liberal_party` | 同上 | 覆盖其他文化或 USFP 条件下可能优先命中的名称，不改 `common/parties/zzzz_ffpa_global_ig_compat.txt` 的政党逻辑 | 原版、CMF |

### 美国公司与名贵商品

`common/company_types/ffpa_usa_companies.txt` 与 `common/prestige_goods/ffpa_usa_prestige_goods.txt` 只新增自有对象。索引从 0 起，以下为本次完整加载集的静态结果。更新上游后先重算同一基础商品的全部定义，已有超槽项不能扩容。

| 公司（省略 `company_ffpa_usa_`） | 特许 | 商品与索引 |
|---|---|---|
| `continental_grid` | 电网完成 | `grid_electricity` 2、`continental_transit` 1 |
| `advanced_mobility` | 制造完成 | 复用 `prestige_good_ford_automobiles` 0、新增 `industrial_robotics` 1 |
| `frontier_computing` | 科研二期 | `frontier_ai` 0、`microchips` 0 |

五个新键统一加 `prestige_good_ffpa_usa_` 前缀。名品检查 `mp1_content`。三家公司、五件商品和八区日志均已接入专图。工程分组使用独立的港区横幅。美国 16 场事件的两张里程碑与四组场景见[美术规格 §5.3 和 §6](../superpowers/specs/2026-12-03-ffpa-custom-art-assets-spec.md)。`frontier_ai` 使用 ChatGPT 标志，仍由 `ffpa_usa_frontier_ai_prestige.dds` 提供。资源映射由 `tests/check_usa_overhaul_v2.py` 校验。

文件名前缀 `00_`、`zzz_`、`zzzz_` 只是加载排序工具，不等于安全覆盖。不得仅通过改文件名解决冲突；必须记录目标顶层键、操作语义和后加载者。

统一战争、开局殖民法分配、制度和贸易中心覆盖登记归外部 Core Balance Adapter。故土拓殖负责殖民剥削屏蔽。自动 PM 的 40 个上游 replacement 归外部 Auto PM Adapter。若本项目需要消费外部结果，只能通过稳定的最终数据库对象，不得复制覆盖。

## Auto PM Adapter 拆分集成验证

- 本仓库不得再包含自动 PM 运行时、生成器、生成产物、覆盖报告、本地化键、持久变量引用或调度调用。
- 外部适配器必须独立携带全部 517 个顶层键、两种语言各 26 个键和 40 个上游 replacement。
- 迁移前后生成器、三个生成脚本和覆盖报告的 SHA-256 必须一致。
- 外部包与本项目不得互相依赖、调用或重复定义自有顶层键。
- 自动 PM 状态机和界面由外部适配器提供。

## 建筑清理修改的额外验证

- 本仓库不得再包含建筑清理运行时文件、本地化键、持久变量引用或调度调用。
- 外部主包的私有/公有原版清单必须一致；外部兼容包的私有/公有 Tech & Res 清单也必须一致，且两包清单不得交叉。
- 主包单独启用时不得解析 Tech & Res 建筑 ID；兼容包只能替换两个已登记的可选扫描 effect。
- 同时启用两包时，战争、补贴、保护建筑、正利润和高雇佣率仍能分别阻止删除，且只在实际删除后发送通知。
- 新局和同版读回分别验证默认变量、日志挂载和原持久设置的继承。

## Core Balance 拆分集成验证

- 本项目不得再包含统一战争、殖民塑形、通用平衡或对应本地化键。
- 新旧 Mod 的自有顶层键不得重复；原版 on_action 接缝只比较各自唯一的包装列表。
- 同时启用 Core Balance 与本项目时，创新刷新与东地中海迁移分别到达，且互不调用对方的 effect；建筑清理与自动 PM 分别由各自外部包独立调度。
- 核对两个 Mod 同时启用和独立启用的边界。

## 风味合集扩展约定

统一战争、殖民塑形和全局平衡已经整体迁移到 `2050-firefall-core-balance`，建筑清理已经迁移到无依赖主包与可选 Tech & Res 兼容包，自动 PM 兼容已经迁移到 `ffpa-techres-auto-pm-adapter`。东地中海身份、状态机、地区建设和风味作为合集的第一个内部模块保留，不再进行物理拆分。

新增国家或地区风味时依次执行：

创作层先参考 `docs/flavor-design-toolkit.md` 提炼核心玩家幻想、独有矛盾并选择最小必要组件；工具箱不是强制流程。随后按以下硬性工程步骤实施：

1. 确认它继续以 Firefall 与 Tech & Res 为固定依赖；如需新的硬依赖或独立启停，先重新判断物理发布边界。
2. 登记地区所有者、文件前缀、事件 namespace、持久变量、本地化键和上游覆盖对象。
3. 分别设计新游戏初始化、同版读档补发和周期刷新入口，并使用唯一的轻量 on_action 包装 ID。
4. 仅在真实联动出现时导出 scripted trigger/effect；不得预建通用框架或直接读取另一地区的临时变量。
5. 建立新增前后的顶层键与本地化键清单，确认没有与东地中海或外部拆分包产生意外重复。
