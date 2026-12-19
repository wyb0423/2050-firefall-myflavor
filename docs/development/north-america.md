# 北美前身与美国 v2

适用 Victoria 3 1.15.3 和本包固定加载集。从新局起步，只支持同版读档。前身 2 项、美国 7 项、地方工程 8 项，共 17 项日志。Firefall 负责成立条件。FFPA 不改建国版图、不加拓殖速度，不给 WAK、WHY 或波多黎各添加路线。

## 入口与生命周期

`common/on_actions/ffpa_north_american_on_actions.txt` 是唯一调度文件。原生入口各追加一个 on_action，恢复包装见 `common/scripted_effects/ffpa_usa_v2_dispatch.txt`。以下接口均在本国 country scope 运行。

| 时点 | 行为 | 重入边界 |
|---|---|---|
| 新局、首次月检、同版读回 | `ffpa_na_ensure_all_v2` 或 `ffpa_usa_ensure_all_v2` 校正身份、计数、日志、制约和永久奖励 | 先查活动和未激活实例。恢复不推进月份，不补写选择。已持有 49 区时领土刷新仍可首次结算 |
| `on_country_formed` | `ffpa_na_v2_on_country_formed` 先冻结预备度和十年遗产，再清理前身。美国依次确认身份、同步三层制约、调用政治、经济科研、大陆与施政的 `_on_formed` | 前身日志失效也可能先到，复用同一快照。建国 .100 与特区 .101 分别有预约及已触发标记。迁都只归政治模块 |
| `on_monthly_pulse_country` | 过滤十五前身、非革命美国及待清理状态。美国先恢复，再依次推进政治、经济科研、施政各一次。两类国家独立查六区 | 前身两项只由各自 JE 月脉冲推进。美国 JE 无月推进，大陆周检只刷新领土。退出身份时暂停在途事务并保留已得成果 |
| `on_law_enactment_started/ended` | 对非革命 `cd:USA` 调用 `ffpa_usa_charter_v2_enactment_started/ended` | 普通立法令旧制宪票据失效，保留草案，由玩家续议 |

旧六项 JE 和旧决议恒否。v1 调度、近邻省份快照和 49×36 生活水平轮询不接入新链。保留旧静态定义与回归工具供比较，不折算旧进度。`ffpa_usa_ensure_journals_v2` 和 `ffpa_na_ensure_predecessor_journals_v2` 虽有 v2 后缀，仍是旧入口。

## 文件与存档接口

同一主名的文件在 `common/` 下按类型分目录。事件在 `events/<主名>_events.txt`。未选时不写变量。持久变量、事件号、票据序号、保存的州对象与修正 ID 不得重用。

| 主名 | 所有权和关键字段 |
|---|---|
| `ffpa_usa_v2_common_{triggers,values,effects}` | `ffpa_na_is_predecessor_v2` 严格匹配 15 个非革命前身。`ffpa_usa_is_mainland_state_v2` 在州 scope 使用，所有权计数在国家 scope。49 区取 Firefall 成立州表去掉波多黎各。`ffpa_usa_sync_opening_strains_v2` 按继承值 40/70 分档，政治两会、电网过半、科研一期转半档，政治完成、电网完成、科研二期分别解除 |
| `ffpa_na_predecessor_v2` | `ffpa_na_flavor.100–105/.110–115/.120–125`。`ffpa_na_origin_v2` 1–4 为州政权、城邦、农庄、林矿镇。`ffpa_na_homebase_state_v2` 保存州实例，丢失时重选。`ffpa_na_readiness_v2` 取值 0–100，冻结一次为 `ffpa_usa_inherited_readiness_v2`。互助需对方确认并复核真实条约。改选、外交和标准会议各有序号，分区结算标记跨建国保留 |
| `ffpa_north_american_identity` | `ffpa_usa_ensure_identity_v2` 按名称、理念、特质分别初始化。八集团十个开局理念，七条选项演进。`ffpa_usa_evolve_ig_*_v2` 只替换约定来源。优先级及党名回退见[模块登记](modules.md) |
| `ffpa_usa_politics_v2` | `ffpa_usa_flavor.100–106/.110–114`。`ffpa_usa_const_{works,titles,rep,oversight}_v2` 各 1/2，`capital_choice` 1–3。四编草案 0 为明确保留，1–4 为候选，阶段 5 才能签署。按经济、基本法、权力分配、政体实施，前后复核，失败保留草案，重试同编只计一次 |
| `ffpa_usa_economy_tech_v2` | .120–125、.130–135 中已登记事件及 .128/.129/.138 特许提示。`ffpa_usa_et_pending_v2` 和序号锁定在途事件。电网完成解锁制造基数，目标锁定。`industry_policy` 1/2 为开放/整合。科研三段分别保存 `science_stageN_complete` 与 `science_stageN_choice`，到达上限不代替选择。州奖励按名单复核 owner |
| `ffpa_usa_union_mandate_v2` | .140–144、.150–156、.160–167。统一后保留外交。`americas_doctrine` 1/2 为合作/本土。政治完成开四年施政。`mandate_act` 1–5，`mandate_cycle` 0–48，`mandate_strain` 0–12。四项 `amendment_*` 各由独立按钮扣 1 资本批准。恢复不缩短停摆处罚 |
| `ffpa_usa_regional_works` | 政治或电网完成后按完整所有权开放独立分组。8 工程、38 州、148 条设施明细。逐州验收，清单只读 |
| `ffpa_usa_companies`、`ffpa_usa_prestige_goods` | 电网、制造、科研二期分别给三家公司特许资格。创办条件、名品 DLC、实际生产另验。汽车只用 Ford |

上表省略的美国变量前后缀为 `ffpa_usa_` 与 `_v2`。财政成本在授予时使用 `ffpa_fiscal_weekly_*_v1` 快照，倍率只挂纯支出修正。`ffpa_sync_usa_*_v2` 收拢宪政（两格）、经济、科研、修正案和大陆五组，满配至多六格。限时、州级与公司效果分开统计。

## 生成与验收

- `tools/generate_usa_consolidated_modifiers.py` 生成五组效果、修正和双语文本。`tools/generate_usa_charter_rules.py` 由终态法律库生成四编 16 法的结构检查和原因。第四编只换公民权、高教或电力其中一组。与 `tools/generate_global_ig_compat.py` 同用 `--game-root GAME`，依次传 `--upstream` CMF、KAI、Tech & Res、WWR、Firefall、兼容包。
- `common/scripted_progress_bars/ffpa_usa_v2_progress_bars.txt` 登记九条，原生月增量为零。`tools/generate_cmf_project_widgets.py` 生成逐州清单和只读预测。条、横幅及危机区见[回归清单](../journal-regression.md)。上述生成器均运行 `--check`。
- 运行 `python3 tests/check_usa_overhaul_v2.py --game-root GAME --firefall-root FIREFALL --techres-root TECHRES`。`CONTENT_LOAD` 指向实际清单以核对全栈槽位。无清单时专项只核四个目录，仍须单跑 `tests/check_playset_guardrails.py`。保留 `tests/check_usa_governance.py` 的 `Script` 及旧专项覆盖。
- 按[验收计划第 5 节](../superpowers/plans/2026-12-19-usa-overhaul-codex-execution-plan.md)复验全部五组。静态模拟不能证明原生激活、存档、外交、生产、政党选名、画面或弹窗顺序。
