# 日志界面与补发回归

## 先判断故障发生在哪一层

2026 年 12 月 12 日，Victoria 3 1.15.3 的《两洲之门》和《新海峡公约》在打开或悬停时留下相同的主线程返回地址序列。第二次转储中的日志对象编号与自动档里的活动条目吻合。启动日志拒绝了旧取州表达式，进程启动又早于通用修复。完整重启后，玩家确认清单与跳转正常，后续存档写入了完成标记和选项。证据支持优先排查界面，尚不能把引擎异常归结到某一行。

1. 记录游戏版本、进程启动时间、加载顺序和修复版本。分别保留启动日志、复现操作附近的轮转日志及存档副本。同一批错误不要把 `error.log`、`game.log` 和不同时间点的重叠快照相加。
2. 崩溃先核对故障线程、访问类型（读、写或执行）、模块相对地址和调用栈。相同的异常码可能对应不同故障。把转储中的条目编号与同一战局存档的类型、所属国家和激活状态交叉核对。最后一条脚本报错只能提供线索。
3. 清单无法加载时先查 `Invalid promote`、`datamodel` 和出错的控件路径。预览报错时追踪中英文键的所有间接引用。修复后要完整重启，再复现同一界面操作。

## 修改入口

| 复现条件 | 正确的修改位置 | 通过标准 |
|---|---|---|
| 缺少施工州、分裂州、临时无有效行 | [工程生成器](../tools/generate_cmf_project_widgets.py)及其读取的日志条件 | 全国条件与州列表分开。国家用 `Country.GetCustom`，州行用 `State.GetCustom`。只有该州自己的建筑、就业和接入满足条件才达标，定位也指向同一实例。 |
| 州修正有多个持有者，或目标州已丢失 | 地中海与北美模块各自的 scripted GUI 和横幅 | 按修正 ID 判定实际持有。零项隐藏横幅，同类一图标，单州期限在州面板查看。国家定时修正仍可单独查看。 |
| 反复悬停结果，随后关闭或切换日志 | 双语 `ffpa_journal_ui` 的预览和详情键 | 预览直接展开事件名、换行和详情。检查完成和失败两条链，不能递归生成悬停提示。 |
| 还没有选择大会方案时浏览公司 | [土耳其公司](../common/company_types/ffpa_turkish_companies.txt)与奖励恢复 | 陆桥一期和大会选项一是两条独立解锁路径。大会未选、选一、选二、选三分别与一期有无组合测试。三期已完成但未作答时不能发放任一选项奖励。 |
| 路线切换、月度刷新或同版读档 | `ffpa_ensure_tur_ankara_journal_v1`、治理修正和拜占庭预测 | 先检查活动及未激活实例，再决定补挂。无选择时不读取终局值。相同流程连跑两次，日志、国家和州修正、财政支出各自不重复。预测不得写入实际状态。 |

## 土耳其路线与共用机制回归

下表按 Victoria 3 1.15.3 整理。静态检查核对脚本与加载集，涉及市场产出、窗口显示和读档的列项须在游戏内另验。

| 症状 | 根因 | 修复 | 复测 |
|---|---|---|---|
| 名贵商品在市场串名或产出为 0 | 同一基础商品的第 4 项挤入索引 2，与第 3 项共槽 | 按完整加载顺序查槽位，满槽改为共用已有名品 | 比较启停本包前后的清单，两家公司所用索引均为 0–2。投产后核对市场名称和数量。 |
| 贸易联盟凝聚力出现“没有主要原则组重心” −50% | 误选被该身份禁止的市场统一组 | `.115.b` 创建贸易联盟用 `principle_internal_trade_2`，追加原则前核对身份 | 分别从无集团和已有领导权进入，检查主要原则、原成员及凝聚力。 |
| 一次性事件重复弹窗 | `immediate` 已清排队标记，等待选项时没有触发锁 | 在同一块设置对应的 `*_fired*`，调度端排除已触发事件 | 对 `.1`、`.40`、`.41` 各留窗跨月并读档，确认不再排队，选择后只结算一次。 |
| 《新海峡公约》选项悬浮缺永久修正 | `if` 读取点击后才写入的选择变量 | 直接在选项发放或显式预览修正 | 选择前逐一悬停三个分支，分别结算并对照国家和州修正。 |
| 《国家行政大典》正文只剩六个字 | 正文与第 4、6 个选项共用 `.d`、`.f` | 正文改用 `.145.desc`、`.145.flavor` | 按三路线核对双语正文与六个选项，确认第 4、6 项仍是各自的制度名。 |
| 红金与绿色条面重叠，文字上下溢出 | 绿色预设混用拉锯条贴图或标记，说明含换行 | 单向条只用 `default_green = yes`，`desc`、`second_desc` 保持单行，明细移入悬浮 | 展开双语间接引用检查换行，查看区域协约的空条、半满和满条。 |
| 首都储备后期每月锁在 −2 | 外压分支先用 `max = 0` 抹去国内盈余，且小国禁运也计入 | 保留国内净额，再扣外压 2 点。禁运只计次级列强及以上，保留恶名 ≥ 50 的独立条件 | 和平、零异常、无饥荒及工程加成、低恶名时，基准与小国禁运均为 +3，次级列强或列强禁运为 +1。 |
| 提前吞并后高门终局无法触发 | 仅查前线完成标记，完整自持时已无法开线 | 七地分别接受已完成或完整持有，补齐汉志红海同版读档 | 其余条件满足时分别测试正常完成、提前全持、混合路径和同版读档。缺一州且未完成时不应触发，补齐后 `.139` 只触发一次。 |

## 东地中海 v3 回归样本

米迪耶林镇的《海峡的抉择》须分别悬停两个选项，未选时不读空变量。选择后只挂《成立土耳其》或《成立希腊》，无商道加成和三州事件。分别检查初始持有、分裂州、失地、超过原有 8 州和 6 州上限、同版读档与连续两次月检。分母取 Firefall 建国范围的全部 11 州或 9 州，满条不自动建国。成立目标国时完成，改建他国时静默失效。其他四个城邦仍在完整持有三州时触发各自的阶段事件。

1. 高门走黎凡特和埃及，共和国走西部誓约，总署走高加索。每次只结算一窗，不能再调度 `.170–179`。三线动员互斥。埃及直供测储备 30→55、89→100，悬浮第十行加 1，旧九行顺序不变。
2. 《新奥斯曼共同体整合》并列 `ffpa_tur_commonwealth_consensus_bar_v3` 和 `ffpa_tur_commonwealth_backlash_bar_v3`，共识上升为绿，阻力上升为红。和平、高合法性、核心低动乱且有调解时阻力每月减 2.5。测阻力 34/35、69/70、100、社会缓冲、反扑和冷却。分别用前线完成、完整持有和三个稳定外围州完成跨区实证。结算后核对三项传统、两种痴迷、故土范围及 20% 转化。
3. 中后期分别核对三条 TUR 路线和 BYZ 的永久国家修正，分别测试单项、分组和完整成果的即时换挂，对照悬浮数值、期限和同版读档。高门、共和国、总署、拜占庭的满额样本分别为 9、10、9、9 格，其他独立来源另计。检查行政八档、公共生活三项支柱的七种健康组合、储备安全档无单独维护费。六矢常驻收益在国家栏查看，施工阵痛在日志显示。
4. 《重建安纳托利亚》《群岛与大陆》与三支柱无重复顶部说明。两条增长条保留完成百分比，悬浮区分实际涨幅与目标，GDP 和大额拨款用 `@money![…|D]`。检查不足百万、千万和十亿量级及中英文换行。
5. 六矢未开工不推进，两项同时开工后第三项禁用。第 8 月留窗跨月，检查待选、违约暂停、失法暂停与完工卸载。陆桥四段逐一核对 12 月工期、第二和第三段第 6 月事件及第三段待选状态。再加冕的 `ffpa_byz_new_rome_consolidation_bar_v3` 从 0 到 24，测稳定 24 月、加速 16 月、失稳回退 0.5、巡视和读回 8.5。共同体另测三按钮各自的推进与财政成本。
6. 新局、成立、同版保存读回与连续月度刷新分别核对。旧 TUR 行政、公民、稳定三条 `ffpa_tur_commonwealth_{administration,civic,stability}_bar` 保留定义和标题，既无挂载也不生成预测。核对双语 2050 用语和 `.133–135.d` 经工程完成详情转到 CMF 正文的两层引用，不能只按原键长度判断弹窗。
7. 东罗马稳定轴和公共认同共用 65% 界线。测无运动、64.9%、65%、65.1% 和多个运动，比较预测与月结。政教协和另测合法性 74/75 和战时回退。公共认同逐组验证预警、12 点破裂、保护及修复第六个月中断。土耳其现役阻力仍按指定运动类型和 50% 判断。
8. 七个战区分别携带旧版、新版、两版或无和议尝试授权。第一、第二个名额授权成功均结束和议。取消、已开战、名额已满、目标冷却或已在进行时保留原状。选择和议时权门压力减 8，后续授权不追回。凯旋仍加 12，元老院路线保留三年反对修正。
9. 高门四项中央直管方案以 GDP 5200 万测试。无减免、仅中央任命总督、仅中央宪章、两项并用时每周分别支出 2500、2000、1875、1500。核对政策预览与事件实付比例。总署共用前线、共和国西部誓约、高加索和汉志地方基金仍按全额支付。读档和重复作答不得刷新原有五年期限。

## 复测顺序

- 按 [最低静态验证](../AGENTS.md#每次修改的最低静态验证) 运行 `tests/check_playset_guardrails.py`，记录上游已超限项目与本包实际使用的槽位。用 `--list-prose` 定位待审短文。

- 用 `tools/generate_cmf_project_widgets.py --check`、`tools/generate_consolidated_modifiers.py --check` 和 `tools/generate_tur_claims.py --check` 核对生成物。按实际依赖顺序向 `tests/check_tur_byz_refinement_v3.py` 传入 `--game-root` 和多项 `--upstream`，CMF 表现层检查另传 `--cmf-root`。按 [东地中海细则](development/eastern-mediterranean.md) 的根目录参数运行 `tests/check_cmf_project_views.py`、`tests/check_cmf_presentation.py`、`tests/check_visible_variable_conditions.py` 和 `tests/validate_localization.py`。改动涉及土耳其、拜占庭或北美时，再跑各模块测试。东地中海基线有 19 个工程、63 组逐州条件，全仓至少保留 59 个同层结果预览。美国另有 8 个工程、38 州和 148 条设施明细，新增内容要同步更新测试样本。
- 用本版新局中条目还在进行的存档测试打开、悬停、关闭、切换、跳转和返回。月度结算后核对奖励，保存副本再读档。已完结的档适合检查重复补发，不能代替活动条目的复测。
- 将静态检查、重启后的操作结果、存档中的持久结果分开记录。新内容若复用同一生成器，复测还要覆盖另一个国家或地区的同类条目。

## 日志挂载和界面对照

含停用定义，全仓 46 条日志使用原生进度展示，挂载的进度条共 52 条。米迪耶的两条建国统计日志只挂原生条。美国施政压力单列危机区。下列两表覆盖 42 个自定义修正横幅挂载和 12 个原生持续修正挂载，两类有 6 条日志重合。十条 TUR 前线和七个 BYZ 战区分别共用各自的横幅。

| 日志 | 技术 ID | 横幅组件或原生持续修正 | 第 4 槽危机组件 |
|---|---|---|---|
| 收复多瑙河与巴尔干 | `je_ffpa_byz_restore_balkans` | `ffpa_byz_restoration_cmf_icons` | — |
| 收复安纳托利亚 | `je_ffpa_byz_restore_anatolia` | `ffpa_byz_restoration_cmf_icons` | — |
| 重建东方大区 | `je_ffpa_byz_restore_oriens` | `ffpa_byz_restoration_cmf_icons` | — |
| 重返埃及行省 | `je_ffpa_byz_restore_aegyptus` | `ffpa_byz_restoration_cmf_icons` | — |
| 收复罗马阿非利加 | `je_ffpa_byz_restore_africa` | `ffpa_byz_restoration_cmf_icons` | — |
| 收复意大利 | `je_ffpa_byz_restore_italia` | `ffpa_byz_restoration_cmf_icons` | — |
| 远征西班尼亚 | `je_ffpa_byz_restore_spania` | `ffpa_byz_restoration_cmf_icons` | — |
| 十条边疆前线 | `je_ffpa_tur_front_<地区>` | `ffpa_tur_frontier_cmf_icons` | — |
| 重建安纳托利亚 | `je_ffpa_tur_rebuild_anatolia` | `ffpa_tur_anatolia_postwar_disorder_v3`（原生） | — |
| 新奥斯曼共同体整合 | `je_ffpa_tur_ottoman_commonwealth` | `ffpa_tur_commonwealth_cmf_icons` + 原生过渡负担 | — |
| 安卡拉的六矢纲领 | `je_ffpa_tur_republic_modernization_v2` | `ffpa_tur_republic_modernization_cmf_icons` + 原生负担 | — |
| 两海与近东和平协约 | `je_ffpa_tur_republic_regional_pact_v2` | `ffpa_tur_republic_regional_pact_cmf_icons` + 原生负担 | — |
| 欧亚大陆陆桥总纲 | `je_ffpa_tur_directorate_landbridge_v2` | `ffpa_tur_directorate_landbridge_cmf_icons` + 原生负担 | — |
| 新罗马再加冕 | `je_ffpa_byz_new_rome` | `ffpa_byz_new_rome_consolidation_strain_v3`（原生） | — |
| 罗马人的共同体 | `je_ffpa_byz_rhomaic_commonwealth_v2` | `ffpa_byz_commonwealth_admin_cost_v3`（原生） | — |
| 两洲之门 | `je_ffpa_tur_gate_of_two_continents` | `ffpa_tur_gate_cmf_icons` + 原生工程负担 | — |
| 复兴新罗马 | `je_ffpa_byz_restore_new_rome` | `ffpa_byz_restore_new_rome_cmf_icons` + 原生工程负担 | — |
| 大陆市场 | `je_ffpa_usa_continental_market_v1` | `ffpa_usa_ui_market_effects` | — |
| 规模的力量 | `je_ffpa_usa_industrial_scale_v1` | `ffpa_usa_ui_industry_effects` | — |
| 联邦的承诺 | `je_ffpa_usa_federal_promise_v1` | `ffpa_usa_ui_governance_effects` | `ffpa_usa_federal_promise_v1_crisis_section` |
| 州界之间 | `je_ffpa_na_local_recovery_v1` | `ffpa_usa_ui_local_effects` | — |
| 一个更大的共同体 | `je_ffpa_na_union_agenda_v1` | `ffpa_usa_ui_union_effects` | — |
| 重新缔结联邦 | `je_ffpa_usa_federal_settlement_v1` | `ffpa_usa_ui_politics_effects` | — |
| 中枢与行省 | `je_ffpa_tur_imperial_registers_v1` | `ffpa_tur_register_cmf_icons` | `ffpa_tur_imperial_registers_v1_crisis_section` |
| 面包与首都 | `je_ffpa_tur_bread_and_capital_v1` | `ffpa_tur_capital_cmf_icons` | `ffpa_tur_bread_and_capital_v1_crisis_section` |
| 新罗马的公共生活 | `je_ffpa_byz_public_polity_v1` | `ffpa_byz_public_cmf_icons` | `ffpa_byz_public_polity_v1_crisis_section` |
| 军役户与权门 | `je_ffpa_byz_military_households_v1` | `ffpa_byz_pressure_cmf_icons` | `ffpa_byz_military_households_v1_crisis_section` |
| 高门宪章 | `je_ffpa_tur_charter_of_the_porte` | `ffpa_tur_porte_charter_deliberations_active`（原生） | — |
| 安卡拉的第二次建国 | `je_ffpa_tur_second_foundation_of_ankara` | `ffpa_tur_republic_foundation_convention_active`（原生） | — |
| 安纳托利亚重建总署 | `je_ffpa_tur_reconstruction_directorate` | `ffpa_tur_directorate_reconstruction_mobilization_active`（原生） | — |

### 北美 v2 专项

上表六项北美 v1 仅供旧定义回归，新局不得激活。下表九项挂在 `je_group_ffpa_north_america`，横幅均占 `custom_widget_container_je_icon`。下表完整 ID 都以 `_v2` 收尾。前两行自动加 `ffpa_na_`，其余加 `ffpa_usa_`。日志还要在最前面加 `je_`。

| 日志 | 横幅 | 原生条 | 预测与边界 |
|---|---|---|---|
| `frontier_foundation` | `ui_foundation_effects` | `homebase_progress_bar` | 工程州丢失、改选、未达标暂停，达标 +6，100 封顶 |
| `interstate_compact` | `ui_compact_effects` | `readiness_bar` | 首府 +0.25，每份合格条约 +0.5，最多三份。核对 25/50/75 档与建国 40/70 档 |
| `federal_settlement` | `ui_settlement_effects` | `settlement_bar` | 合法性 50 和官僚余额 0 的两侧，月增 2，四会与稳定度分别检查 |
| `charter` | `ui_charter_effects` | 无 | 单按钮，普通立法中止、保留草案、签署前后冲突、修订计费 |
| `continental_grid` | `grid_effects` | `grid_bar` | 人口加权覆盖与达标设施同时满足才加 3。验收时重查 owner |
| `advanced_industry` | `industry_effects` | `industry_bar` | 基数只取一次。拆厂时显示负变动，恢复不覆盖目标 |
| `science_frontier` | `science_effects` | `science_bar` | 达标 +2，33/66/100 挡位。`container_2` 的 `science_phases` 按实际批复亮起 |
| `continental_union` | `ui_union_effects` | `mainland_bar` | 0–49，分裂州不计，周检不推进施政。40 区与统一后均可选方针 |
| `federal_mandate` | `ui_mandate_effects` | `mandate_cycle_bar` | 0–48，签署后每月 +1，24 听证，48 验收。无在途法案或修复时暂停 |

- 九条定义在 `common/scripted_progress_bars/ffpa_usa_v2_progress_bars.txt`。原生条用 `default_green`，由国家数值镜像，月增量为零。预测只读。中英文均由 `desc` 单行显示一次读数，省略 `second_desc`。核对 0、20、满值时分母完整，读档首帧与下月没有重复加点。
- 原乡实业从日志按钮打开 `ffpa_na_flavor.100`，首次选业和零进度时不提示损失。选农牧与食品并拨款后再选，核对正文行业与 20 点进度，留在原行业或暂缓均保留 20 点，改选铁路与港运应先提示损失再归零，拨款冷却不变。
- 大陆州际协约在建国前显示月增量、下一档和建国影响。检查没有“永不”和逐国资格列表，通商与标准按钮仍解释各自的伙伴条件和冷却。协调标准后在 `ffpa_na_flavor.123` 采用邻州标准，核对预备度增加 15 再加 5，建国后仍走原有结算。
- 施政压力 `ffpa_usa_mandate_strain_bar_v2` 只挂 `custom_widget_container_4`，使用 `default_bad` 与反向语义。复用危机区和红条模板，标题无冒号，进度为压力除以 12。零值整区隐藏。依次复测审计抵消、连续风险、健康清零、12 停摆、修复每月减 1 与 48 个月原处罚期限。
- `je_group_ffpa_usa_regional_works` 另列 `je_ffpa_usa_region_*` 八项。依次检查 `northeast_corridor`、`great_lakes`、`tva_grid`、`gulf_energy`、`heartland_grain`、`pacific_silicon`、`sunbelt_aerospace`、`rocky_minerals`。在 `gui/ffpa_north_american_cmf.gui` 的第 4 槽逐州跳转，缺州、缺建筑或归属变化均不得误发永久州修正。
- 运行 `tests/check_usa_overhaul_v2.py` 和 `tests/check_cmf_presentation.py`。另按[北美细则](development/north-america.md)检查占位图片、财政支出隔离、按钮门槛和同版连续恢复。

模板尺寸、位置、渐变、危机分割线与红条文字对齐集中在 [共用 GUI](../gui/ffpa_journal_layout.gui)。三个共用 type 为 `ffpa_journal_modifier_banner`、`ffpa_journal_crisis_section`、`ffpa_journal_crisis_bar`。

两表的 27 个横幅 type 和 6 个危机 type 分布在[东地中海 GUI](../gui/ffpa_eastern_mediterranean_cmf.gui)、[三支柱 GUI](../gui/ffpa_turkish_route_pillars.gui) 和[北美 GUI](../gui/ffpa_usa_journal_presentation.gui)。六矢与陆桥占用阶段槽，在对应日志内单独显示原生持续修正。

- 横幅右侧图标全部隐藏时，渐变底框也要隐藏。检查 120 px 宽度下的换行、健康时第 4 槽留白及读档首帧。
- 常规条仅名称打开预测悬浮。前置条件行只显示是否满足，金额行和每月合计保留。七个战区显示经过月数，三支柱显示状态和计数。
- 危机标题保持 `#ffpa_crisis_header`，十一条危机行按月展示，核对间距、文字对齐和换行。旧 USA 治理的六项效果提示保持冷却时长高亮。
- 修改后同时检查 [共用规则](development/cmf.md)、[生成器](../tools/generate_cmf_project_widgets.py) 和两种语言的实际显示。
