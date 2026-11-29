# Victorian Century 源码观察与借鉴边界

## 来源与验证范围

读取日期：2026-09-25。来源：本地 Workshop `529340/3219394272`，`.metadata/metadata.json:2–7` 名称为 **Victorian Century**，ID、版本和支持游戏版本均为空。因此本文不为它推定版本号或兼容性。

下文 `VC/` 表示该 Mod 根目录，`GAME/` 表示本地 Victoria 3 的 `game/`。实际位置从 Steam 库或用户给出的目录定位，不将本机绝对路径固化到技能中。行号仅对应本次快照；更新后优先搜索键名，再重走引用链。

本次宿主游戏的 `launcher/launcher-settings.json` 报告 `1.13.11 (Matcha)`；项目 metadata 目标为 `1.13.*`。读取到的 `content_load.json` 未启用 VC；相关实际顺序为 CMF 1.65.0 → Tech & Res（version 原文 `1.6'`）→ Firefall 0.1.1 → 外部 Auto PM Adapter → FFPA Flavor Pack → Core Balance，期间还有其他 Mod。这是研究时快照，不代替下一次实施时重新核对最终加载栈。

研究抽样覆盖 USA、TUR、JAP 的完整链条，另对 CHI、FRA、GBR、RUS 的日志、事件或展示片段交叉阅读。结论限于**源码中的写法与组织**；没有启动 VC、验证历史引文出处或进行游戏内排版验收，也不是对整个 Mod 的质量审计。

为无版本号来源保留几个主要文件的 SHA-256，供判断案例是否已经变化；它们不是整个 Mod 的内容指纹：

| `VC/` 相对路径 | SHA-256 |
|---|---|
| `common/journal_entries/united_states.txt` | `8f50331b2073ea4f4e6a88931a6d112d6ad0caf704f906a2c1b026983fde939c` |
| `common/journal_entries/japan_empire.txt` | `b7e2c920aeebf52113f642e35ca637be7f839bf79fb49326b2684ee39884ac1c` |
| `common/journal_entries/ottoman_empire.txt` | `6f7a7d8211bcf323ac2604baa90d5f2903374fbf8866be735d43c85270d85452` |
| `events/joi_flavor_usa.txt` | `e48ec7b068b67032d5430471d00d4040f4edfbedfe68671b8c1b5103098540a4` |
| `localization/simp_chinese/usa/usa_events_l_simp_chinese.yml` | `845eef7e594f36cc3026f1a4695474b1aa2adf14843eb631e875ce3eff23894f` |

## 1. 文本如何分工

### 一场事件里有两种距离

`VC/localization/simp_chinese/usa/usa_events_l_simp_chinese.yml:3–7` 的 `joi_flavor_usa.1`：`.d` 交代银行特许状即将到期，`.f` 转入反对银行的政治演说，`.a/.b` 表达延续或废除的立场。英文对应在 `VC/localization/english/usa/usa_events_l_english.yml:3–7`。脚本 `VC/events/joi_flavor_usa.txt:6–8` 分别绑定 `title`、`desc`、`flavor`。

可学的是**近处的决定与更深的声音互补**。并非所有 `.f` 都是对白：同一中文文件 `:21–28` 中，`.4.f` 解释银行结算关系，`.5.f` 用一座关闭的银行收束制度变化。可以选制度解释、材料或场景中最有价值的一种。

原生界面也支持这种分工：`GAME/gui/eventwindow.gui:231–255` 的 description 使用较大字号并自动包在 `#bold ...#!` 中，之后有分隔线和 flavor 文本。它支持把 `.d` 写短的建议，**不证明所有 CMF 或自定义窗口都采用同样布局**；FFPA 应检查实际 `gui_window`。

### 国家差异来自声音与制度关系

| 来源 | 观察到的体裁 | 值得复用的处理 |
|---|---|---|
| `VC/localization/simp_chinese/chi/chi_events_l_simp_chinese.yml:3–6`，`joi_flavor_chi.1` | 奏折式改革主张 | 让推动改革的机构或群体说出自己的理由。 |
| `VC/localization/simp_chinese/fra/fra_events_l_simp_chinese.yml:9–13`，`joi_flavor_fra.2` | 议会交锋 | 同一个问题可以有相互冲突的政治声音。 |
| `VC/localization/simp_chinese/tur/tur_events_l_simp_chinese.yml:3–17`，`joi_flavor_tur.1/2` | 御诏与城市生活 | 政策的官方表述和社会中的实际场景可以形成层次。 |
| 同一 TUR 文件 `:90–99`，`joi_flavor_tur.17/18` | 文官、地方地主与征兵场景 | 通过实际角色、城市和权力冲突形成地方感。 |
| `VC/localization/simp_chinese/usa/usa_events_l_simp_chinese.yml:25–28`，`joi_flavor_usa.5` | 关闭银行的见闻 | 抽象制度结果可以由一个物理场景承载。 |

这些是文体观察，不是已核实出处的史料摘录。新写作不需要复制原文，也不能把未核实材料归到真实人物名下。

### 长期议题与短状态分开

`VC/localization/simp_chinese/tur/turkey_journal_entries_l_simp_chinese.yml:15–28` 的坦齐马特主线与财政、信仰子题，采用总议题与具体任务相区分的标题；`VC/localization/simp_chinese/chi/china_journal_entries_l_simp_chinese.yml:3–20` 的洋务运动也按外交、实业、铁路等子题展开。

`VC/localization/simp_chinese/usa/usa_journal_entries_l_simp_chinese.yml:62–86` 的国会正文则把当前席位、下月变化与原因提示放在前部，再讲制度背景；独立状态文本说明主导党派，按钮说明与冷却提示另列。可借鉴**当前信息先可见，背景可以继续细读**，但短 JE 不必做成仪表盘。

## 2. 三种已经追通的结构

### A. 先表态，再检验，最后赋予结果意义：银行战争

| 环节 | 当前源码位置 |
|---|---|
| 开局入口 | `VC/common/history/countries/usa - usa.txt:175–183`，添加银行限时修正并触发 `joi_flavor_usa.1`。 |
| 初始表态 | `VC/events/joi_flavor_usa.txt:64–99`，两选项挂同一 `us_bank_war` JE；废行选项另设选择标记并移除银行修正。 |
| JE 追踪过程 | `VC/common/journal_entries/united_states.txt:303–337,369–379`，初始化计数，废行标记存在时按月加一，目标 6，超时字段 361。 |
| 成功、失败与超时 | 同文件 `:339–367`，成功派发 `.5`，失败与超时派发 `.4`。 |
| 分支结果 | `VC/events/joi_flavor_usa.txt:246–317`，`.4` 恢复银行修正；`.5` 的选项实施法律及对应修正案。 |
| 玩家文本 | `VC/localization/simp_chinese/usa/usa_journal_entries_l_simp_chinese.yml:98–103`；`VC/localization/simp_chinese/usa/usa_events_l_simp_chinese.yml:3–7,21–28`。 |

归纳：开场让玩家表态，JE 承担等待和过程条件，结局事件写结果的政治含义。成功与失败都有叙事反馈，不需要每个月增加弹窗。

移植边界：这是 history 开局入口；本项目还要处理成立与旧存档。案例中的计数、法律变化与银行实体不是推荐数值或通用 API。

### B. 政策按钮与过程事件并存：日本兰学

| 环节 | 当前源码位置 |
|---|---|
| 入口与 JE | `VC/common/history/countries/jap - japan.txt:76–78` 挂 `edo_rangaku`；`VC/common/journal_entries/japan_empire.txt:279–338` 定义主体。 |
| 操作 | `VC/common/scripted_buttons/joi_jap_buttons.txt:37–140`，抑制、鼓励两个政策按钮及请求荷兰海军技术帮助的一次性工程。 |
| 过程节奏 | `VC/common/journal_entries/japan_empire.txt:300–307`，月度加权池包含空结果与 `.10/.11/.12`；这些是权重，不是直接百分比。 |
| 一个过程事件 | `VC/events/joi_flavor_jap.txt:912–958`，`.11` 荷兰报告检查存在性、闭关和冷却，建立国家 scope，再提供不同回应。 |
| 阶段收束 | `VC/common/journal_entries/japan_empire.txt:309–332`，三项条件满足其一后完成，清理政策修正并派发 `.4`。 |
| 终局及文本 | `VC/events/joi_flavor_jap.txt:460–502`；`VC/localization/simp_chinese/jap/jap_journal_entries_l_simp_chinese.yml:60–68`；`VC/localization/simp_chinese/jap/jap_events_l_simp_chinese.yml:21–25,63–67`。 |

归纳：可逆政策和一次性工程可以属于同一议题，但操作语义不同；过程事件提供社会反馈，完成事件转向“如何处理已经传入的知识”。按钮 `selected`、可见性、可用性和效果各司其职。

移植边界：不照搬整个随机池与 modifier 管理。本项目应复用实际需要的按钮与调度，核对失败、失效和取消清理，不能只设计成功出口。

### C. 时间与准备程度分开：奥斯曼改革遗产

| 环节 | 当前源码位置 |
|---|---|
| 入口 | `VC/common/history/countries/tur - ottoman empire.txt:53` 添加 `peter_the_great_of_turkey`。 |
| 时间进度 | `VC/common/journal_entries/ottoman_empire.txt:18,51–90`，月度累计，目标 43，完成转入 `.1`。 |
| 玩家延时操作 | `VC/common/scripted_buttons/joi_tur_buttons.txt:2–32`，医师按钮以条件、费用和进度回退表达延缓。 |
| 正文中的改革清单 | `VC/localization/simp_chinese/tur/turkey_journal_entries_l_simp_chinese.yml:3`，八项 `GetCustom` 查询；`VC/common/customizable_localization/joi_01_custom_loc.txt:59–202` 提供状态。 |
| 图标与分数 | `VC/localization/simp_chinese/expand/expand_journal_entries_l_simp_chinese.yml:204–205`，`joi_this_unticked/joi_this_ticked`；`VC/common/script_values/joi_flavor_values.txt:1–60`，八项各计一分。 |
| 评价与下一阶段 | `VC/events/joi_flavor_tur.txt:3–126`，`.1` 的条件化选项与分数奖励；`VC/common/journal_entries/ottoman_empire.txt:97–136` 用完成标记开放坦齐马特及子 JE。 |

归纳：一根条表示时间推进，清单表示准备程度；前一阶段留下的成果改变下一阶段评价。几行动态清单可以由本地化完成，不必新建 GUI。

移植边界：`.1` 的四套选项按两种法律组合互斥显示，**不是四条自由选择的路线**。原作在 custom loc 与 script value 中重复条件；FFPA 优先复用查询 trigger。它还直接杀死完成时的现任统治者（JE `:63–67`），这类强历史安排不能套到灾后动态国家上。

### 补充：建设完成后，议题可以转为制度问题

`VC/common/journal_entries/china_dynasty.txt:20–85` 的洋务运动串联开场、六项子日志、过程反对声音与完成后的 `.2`；`VC/events/joi_flavor_chi.txt:92–143` 再提供制度取向分歧。可学“工程完成后的政治含义”，不应推成每个工程都必须有政治续篇或新的全国增益。

## 3. 文件与显示结构

VC 将国家内容分组到 `common/journal_entries/united_states.txt`、`events/joi_flavor_usa.txt`、`common/scripted_buttons/joi_usa_buttons.txt` 等技术类别，再在本地化使用国家子目录。这让**国家所有权**与**脚本职责**同时清楚；FFPA 已有自己的国家前缀和文件边界，采用原则即可，不迁移整个目录布局。

JE、按钮、加权事件、保存 scope、`.t/.d/.f`、`status_desc` 和原生窗口都是游戏通用能力，不属于 VC 独创框架。源码中观察到的排版主要来自字段分工、原生窗口及富文本；学这些案例不需要导入它的 GUI 或 DLC 标记。

### 可核对的排版与动态信息

| 能力 | 当前依据 | 使用判断 |
|---|---|---|
| “当前值—变化—原因”三层 | `VC/localization/simp_chinese/fra/france_journal_entries_l_simp_chinese.yml:12–15`，巴黎政坛按钮含当前变量值、`\|1+=` 月变化及原因 tooltip；原版 JE tooltip 先例见 `GAME/localization/english/brazil_1_l_english.yml:9` | 适合常驻系统，变量由机制维护，展示只读；tooltip 的 country accessor 依上下文确认。 |
| 进度数值与状态分开 | `VC/localization/simp_chinese/jap/jap_journal_entries_l_simp_chinese.yml:3–14,42–44`；`VC/common/journal_entries/japan_empire.txt:143–168` | 比例、原始值和当前领先状态分别表达；动态状态必须检查相等时先命中哪个分支。 |
| 同类按钮保留地域差异 | `VC/localization/simp_chinese/gbr/british_journal_entries_l_simp_chinese.yml:682–700` 的帝国要塞 | 标题统一行动类别，说明写当地战略意义，tooltip 写实际建筑条件；不是批量替换地名。 |
| 肖像与主体插图 | `VC/events/russia_events.txt:3–34,653–679`；原版同类 `GAME/events/acceptance_events.txt:3–20,59`、`GAME/events/autocracy_events.txt:3–17` | 肖像需要真实人物 scope；`event_image` 是主体插图，`icon` 是事件标识，不能混用。 |
| 原生人物窗口 | `GAME/gui/eventwindow.gui:384,416,574` | `event_window_1char_tabloid`、`event_window_1char_propaganda`、`event_window_1char_tabloid_halloween` 均有本地原版定义，不应误判为 VC 自制；具体选择还要看宿主窗口。 |

富文本依据：`GAME/gui/textformatting.gui:80–91,131–148,163–179,226–240` 定义 gold/O、variable/V、header/h1、positive/P、negative/N、instruction/I 与 lore；原版 `GAME/localization/english/agitators_1_l_english.yml:20,24` 有 `#bold`，`GAME/localization/english/brazil_1_l_english.yml:289` 有 `#italic` 先例。图标如 `money`、`green_checkmark`、`red_cross` 见 `GAME/gui/texticons.gui:305,1615,1633`。这些是核对入口，不是建议把全部标签与图标用一遍。

## 4. 不作为范本的部分

| 静态观察 | 来源 | 本技能的处理 |
|---|---|---|
| 用大量空格让诗歌伪居中，英文布局不同 | `VC/localization/simp_chinese/gbr/gbr_events_l_simp_chinese.yml:6`，对照 `VC/localization/english/gbr/gbr_events_l_english.yml:5` | 用自然段和窗口布局，不把空格对齐作为跨语言方案。 |
| 大段颜色和强调嵌套 | `VC/localization/simp_chinese/gbr/british_journal_entries_l_simp_chinese.yml:7` 等 | 学强调的对象，降低密度；闭合正确仍需检查可读性。 |
| 英文夹杂残留中文 | `VC/localization/english/tur/turkey_journal_entries_l_english.yml:16`；`VC/localization/english/fra/france_journal_entries_l_english.yml:430` | 分别审校两种语言，不把英文目录存在视为完成。 |
| `joi_flavor_chi.2.c` 脚本和中文有、整个英文目录未找到 | `VC/events/joi_flavor_chi.txt:126–143`；`VC/localization/simp_chinese/chi/chi_events_l_simp_chinese.yml:12`；英文对应文件 `:8–14` | 从实际脚本引用验双语覆盖。结论仅指本地 VC 英文目录，不推断外部回退结果。 |
| 殖民宣传使用未明确归属的第一人称 | `VC/localization/simp_chinese/usa/usa_journal_entries_l_simp_chinese.yml:94`，`westward_movement_reason` | 让这种声音属于人物、机构或文献，不当作中性旁白。 |
| `supreme_court` 内出现两次 `on_monthly_pulse` | `VC/common/journal_entries/united_states.txt:61,95` | 不将重复键处理结果视为可移植约定；沿用宿主的唯一调度入口。 |
| 兰学政策清理写在完成出口，未见对应失败清理 | `VC/common/journal_entries/japan_empire.txt:317–332` | 写新逻辑时覆盖真实结束路径；这里不下运行时 bug 结论。 |
| 商船候选存在性与实际随机选择过滤不同 | `VC/events/joi_flavor_jap.txt:844–871` | 选中对象需满足文案/肖像所需条件，不能只证明世界上存在某个有效对象。 |

所有语法、资源和 scope 仍需按目标版本核对。尤其 `dlc = dlc_vc`、`joi_icons`、人物保存 scope、历史年月和持久变量都不随写作方法自动移植。

## 5. 如何再次利用这些材料

需要复查时，以键名找到当前文件，成组读取 **调用入口 → JE → 事件 → 选项效果 → 两种语言文本 → 实际窗口**。只研究所需案例，不因学排版扩大到它的地图、经济、AI 或全部历史设置。

记录观察与建议的区别：例如“原作用了八项勾选清单”是事实，“本项目三个条件直接用现有组件更合适”是设计判断。先证明文本对应什么机制，再选择适合本次题材的写法。
