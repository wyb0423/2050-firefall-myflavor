# 北美接续与美国路线

本文件是[仓库规约](../../AGENTS.md)的一部分。代码路径相对仓库根目录。

## 北美模块：本地工程、近邻统一与美国政治经济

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
- `ffpa_usa_ensure_journals_v2` 由建国回调（前身议程清理后）与既有宪章月度包装调用，只给 strict USA 补挂缺失且符合条件的政治／近邻日志；不得重开已完成政治日志、重发奖励或额外推进月数。建国自动宪章入口检查 requested 而非 initialized，允许 JE 先初始化；缺失时补挂仍不自动申请宪章。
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
- `tools/generate_north_american_provinces.py` 拥有两个 `ffpa_north_american_union_provinces.txt` 生成表（effect 与 trigger）；更新地图时从真实上游重新生成并运行 `--check`，不得手抄省份或改变快照语义。`common/ai_strategies/ffpa_north_american_strategies.txt` 只新增自有战略。
- `je_ffpa_na_union_agenda_v1` 是重复议程界面，内部状态 0/1/2/3 固定为待议/活动/待接收/结算中；`ffpa_na_union_p_<province>_v1` 是启动领土快照。serial 为旧弹窗防重标识，cleanup 保留 serial/cooldown，成立国家时清理未结算议程。
- USA 直接完整持有49个大陆区域且状态0、无待答复提案时正式完成；新增永久 `ffpa_usa_union_complete_v1` 阻止补挂。`ffpa_usa_union_integration_v1` 为日志激活期间 USA 专属整合速度 +25%，冷却仍有效，失效／完成移除；不要在单轮 cleanup 移除常驻效果或已获五年奖励。
- 轮换、提案及接收入口与事件选项共用实时条件。`ffpa_na_union_reply_cooldown_v2` 仅限制接收会议每月重开一次；重开递增既有 serial，使旧答复失效。省份生成器同时拥有本土完整归属、候选有界查询和单目标实时所有权 guard，不手改生成表。
- 月度在十年期限内验收完整领土后进入状态2，战争仅延迟接收；状态1期限已过则锁定取消。状态2领土再丢失恢复活动检查，状态 2 在同版读档后保留待接收资格。终局必须等最后一轮接收结算完成，不因暂无候选结束。
- 月度只核对活动目标所在州的快照；AI 空闲重选最多每年一次。严格 15 前身或 USA 门控；任何战争/已参与博弈期间保守延迟结算，不在后台自动转移领土。
- 完整取得全部快照省份才能结算。接收州获得完整五年奖励；省份访问中的临时州标记防止同州重复发放，结束后清理。全国红利刷新不叠加；同州市场/政府修正互斥。
- 独立 on_claim_added 包装只给匹配 claimant/region 的活动来源标记外部重授；若本模块自身通知延后到达也保守保留宣称。重复已有宣称可能不回调，尚不能证明所有外部来源都可识别。消亡国家的 JE 失效回调与州修正继承仍须实机验证。
- 每次修改运行上述三个检查和 `tests/validate_localization.py`。静态检查不证明原生激活、变量索引选州、AI、读档或分裂/合并继承；用户明确禁止本机启动游戏，保留这些待验项。开发测试包不会由主 Mod 自动加载。
