# FFPA 风味文本重铸与 CMF 表现层升级设计规范

日期：2026-11-29  
状态：待用户审阅确认（确认后进入实施计划与 Batch 0 打样校准）

---

## 1. 背景诊断与核心目标

当前仓库（`FFPA — Firefall Flavor Pack`）已完成东地中海（GRE / BYZ / TUR + 15 项帝国地区开发）与北美（15 前身 + USA 政治、宪章、经济、常驻治理）及全球政治风味（利益集团立场）的完整机制闭环，但在**叙事文风**与**界面视觉表现**上存在三项明显短板：

1. **旧内部规约造成的「基层科员 / 账本对账味」**：
   - 早期 `docs/flavor-design-toolkit.md`（7.5–7.8 节）与 `skills/victoria3-victorian-century-flavor/` 为防止浮夸，矫枉过正地排斥国家主视角（「我国 / 我们」）与大历史纵深，导致上至帝国复辟、共和制宪，下至大陆统一、工业扩张，几乎全部写成*“书记员翻账册、测绘员看折痕、办事员问这道印谁来盖”*，以及高度同质化的*“A 关心……，B 要求……，政府需要决定……”*公文摘要；事件选项也沦为审批按钮（如*“把授权登记为已完成”*）。
2. **灾难指代词汇机械中二**：
   - 既有文本生硬直译上游标题，大量重复使用`“大火”`、`“烈火”`、`“天火”`、`“灰烬之中”`（及英文 `the Fire` / `from the ashes`），既缺乏真实政治史书的冷峻质感，又显得廉价中二。
3. **富文本表现偏素、跨模块 CMF 容器不统一**：
   - 正文内联样式几乎仅有零星 `#bold ...#!`，极少调用原版与 Victorian Century 成熟的 `[concept_...]` 概念锚点、动态利益集团/法律/州/都会引用、字号层级、语义色高光与文本图标。
   - 北美/USA 日志已将机制数值与叙事分离至 CMF 容器，而东地中海大量日志仍将静态修正列表直接拼在 `*_reason` 叙事字符串末尾；CMF 浅色信纸/电报窗口（`paper_bg_light`）与深色面板混用高光时，缺少专门的深色墨水高光适配。

### 本次改造总目标
- **文风重铸**：废止旧规约中的“科员账本风”限制，同步修订仓库内过时的写作规约文档；全面对标 **Victoria 3 原版**与 **Victorian Century**（取其厚重历史纵深、真实政治博弈、多段式文书/演说/人物群像，去其十九世纪空洞口号），彻底清除“大火/烈火/天火”等中二套话。
- **全量覆盖**：不仅重写全部约 60 个日志、110+ 场事件（标题、`.d`、`.f`、选项），还将全部配套的**决议、日志按钮、静态修正、利益集团特质与意识形态 `_desc`** 逐条扩写润色，双语（简中 + 英文）100% 同步。
- **表现样式与 CMF 全套升级**：新增轻量 `gui/ffpa_textformatting.gui`（字号层级 + 深色面板/浅色信纸双套高光色板），全面接入概念/动态对象/图标，将东地中海日志中的静态数值列表抽离至只读 CMF 容器，并按事件文书体裁统一梳理 CMF 事件窗口。
- **零机制破坏**：不改任何持久变量（`_v1`/`_v2`）、触发器、奖励数值、月度调度或跨模块接口，100% 保持旧存档兼容。

---

## 2. 文风与叙事规范（去中二、去科员味的原版 + VC 纪实长风）

### 2.1 禁用词与反模式黑名单

| 类别 | 明确禁用 / 淘汰的旧写法 | 替代写法与原则 |
|---|---|---|
| **灾难指代黑名单** | 统一禁用 `“大火”`、`“烈火”`、`“天火”`，严控机械重复的 `“灰烬之中”` / `the Fire` / `from the ashes` | 需要交代断代背景时，按语境自然采用平实冷峻的政治史词汇：**「核战」「二十一世纪中叶的核浩劫」「大崩溃」「旧秩序解体」「战前时代」「漫长的分裂岁月」**（英文：*the nuclear war / the mid-century devastation / the Great Collapse / the pre-war era / the long interregnum*）。进入中后期宪政、经济与外交议题时，直接聚焦当下矛盾，不再每篇重提核战。 |
| **科员账本癖黑名单** | 淘汰满篇雷同的*“书记员翻开账簿”*、*“两张凭据并排放下”*、*“谁来签字盖章”*，以及*“A关心……B要求……政府需要决定……”*模板句 | 回到国家政治、阶级利益、军事战略、法统之争、企业扩张与社会思潮本身；细节服务于权力博弈与时代风貌，而非基层窗口办证。 |
| **审批式选项黑名单** | 淘汰*“把授权登记为已完成”*、*“按能够交付的顺序重排合同”*、*“先承认两岸现有的凭据”* | 采用原版与 VC 式的**鲜明政治决断与历史表态**（如*“议院的权力来自选票，不来自宫廷的恩赐。”*、*“让共和国的旗帜重返爱琴海！”*、*“把订单交给真正能开动机器的工业巨头。”*）。 |
| **死板旁白黑名单** | 废除“禁止使用‘我们/我国’”的旧限制 | 自然结合执政主视角（**「我国 / 我们 / [ROOT.GetCountry.GetName]」**）与冷峻的历史叙事口吻，让玩家真正代入重塑文明的国家意志。 |

### 2.2 各文本槽位的篇幅与结构标准

1. **日志主文（`*_reason`，中文约 `220–320` 字，2–3 自然段）**
   - **开篇（引子或历史诊断）**：可按题材选用一句精炼的宪章条文、历史论断或直击要害的地缘/制度诊断切入（如原版《整合巴西民族》或 VC《最高法院》《大陆政策》）。
   - **中段（力量博弈与结构困局）**：写清战前遗产断裂后，当前国内各股政治势力（自然嵌入动态 `[GetInterestGroupVariant(...)]`、现行或目标 `[GetLawType(...)]`、关键州与都会）为何在此议题上针锋相对，各自的利益诉求与现实筹码是什么。
   - **收束（国家使命与赌注）**：点明我国推进此项国策将如何重塑国家政体、大陆市场或地缘格局，不堆砌数值，把精确条件与奖励交给 CMF 容器与原生条件区。

2. **事件局势段（`.d`，中文约 `80–160` 字，1–2 自然段）**
   - 直入眼下的政治危机、历史拐点、立法交锋或战略决断。交代清楚谁在发难、核心分歧何在、国家站在怎样的十字路口，为下方选项提供清晰的决策语境。

3. **事件风味段（`.f`，中文约 `120–260` 字，2–3 自然段）**
   - 参考 Victorian Century 与原版 DLC 的多体裁长风味写法，按事件性质灵活切换，拒绝千篇一律：
     - **议会演说 / 廷议交锋**：执政党与反对派、文官部长与总参谋部将领、改革派帕夏与保守显贵在议事厅内的正面辩驳；
     - **宪章 / 法典 / 条约摘录**：拟真且具法律分量的《高门基本法》《合众国重建宪章》《新罗马军役敕令》《海峡通航公约》正式条文节选；
     - **时代人物切片与纪实场景**：如原版佩德罗事件集或 VC 大选事件——失势地主在庄园日落时写信串联、罢工工人在高炉旁传阅传单、老兵在君士坦丁堡码头仰望重新升起的双头鹰旗、工程师在贯通高原的隧道口发回通车电讯；
     - **政论报刊 / 调查听证录**：针对垄断托拉斯、地方截留税款、选举舞弊或边疆危机的犀利社论与质询实录。

4. **决议、日志按钮、静态修正、集团特质与意识形态描述（`_desc`，中文约 `45–100` 字）**
   - **决议与按钮 `_desc`**：写明这项政治行动背后的战略意图与紧迫感（如原版与 VC 按钮文案），机制冷却与费用由结构化后缀/悬浮提示清晰承接。
   - **静态修正 `_desc`**：告别单句功能复述，扩写为 2 句富有历史因果与社会画面的说明，揭示该政策或工程在国家运行中留下的真实印记。
   - **利益集团特质与意识形态 `_desc`**：统一采用 `#lore ...#!`（或适配样式），刻画该集团在战后重塑国家进程中的政治信条、历史包袱与权力手腕。

### 2.3 各政体差异化历史语感

- **希腊 / 东罗马（GRE / BYZ）**：兼具现代民族国家再造的焦虑与千年罗马公法、普世牧首区、军区（军役户）传统的深沉回响。语言庄重典雅、富于法统思辨与地中海地缘气魄，避免写成滑稽的“中世纪古人穿越”。
- **奥斯曼 / 土耳其（TUR）**：高门立宪派、安卡拉共和派与重建总署技术官僚三股现代建国路线交锋激烈。兼有奥斯曼多民族帝国改革（坦志麦特式宪政与教团博弈）的厚重感，以及现代共和国军政关系、国家主义工业化的凌厉锋芒。
- **北美前身与美利坚合众国（NA / USA）**：从割据邦州、边境关卡与铁路商团的现实利益整合，走向国会山宪政重缔、大陆级垄断资本崛起与联邦履约危机。语言直率犀利，充满宪政法理辩论、商业帝国野心与镀金/重建时代的社会张力。

---

## 3. 排版、字号与双底色富文本架构

### 3.1 新增独立样式表 `gui/ffpa_textformatting.gui`

Victoria 3 允许在 Mod 的 `gui/` 目录下新增独立的 `textformatting = { ... }` 文件，与原版 `gui/textformatting.gui` 和 CMF `gui/com_textformatting.gui` 叠加合并，无需覆盖任何上游文件。

我们将新增以下语义化格式标签，解决**字号层级缺失**与**浅色信纸底板（`paper_bg_light`）高光发虚**两大核心问题：

| 格式标签名 | 底层定义（草案，实装核对字号缩放） | 适用底色 | 用途说明 |
|---|---|---|---|
| `ffpa_section_header` | `size:19;bold;white;shadow` | 深色面板（JE/原版窗/宽屏） | 日志容器与长提示中的分区主标题（高于默认 `17px` 正文，形成清晰视觉锚点） |
| `ffpa_gold_header` | `size:19;bold;gold;shadow` | 深色面板 | 关键国策纲领、核心路线分支小标题 |
| `ffpa_sub_note` | `size:15;grey;shadow` | 深色面板 | 档案出处署名、规则补充尾注、次要说明 |
| `ffpa_epigraph` | `size:16;italic;darker_white;shadow` | 深色面板 | 日志开篇题记、法典引语（兼顾中文可读性，不发暗） |
| `ffpa_ink_header` | `size:19;bold;color:{0.12,0.12,0.14}` | **浅色信纸 / 电报窗** | 信纸/电报窗口内的文书抬头、法令条款号 |
| `ffpa_ink_bold` | `bold;color:{0.10,0.10,0.12}` | **浅色信纸 / 电报窗** | 信纸/电报正文中的核心论断与关键制度强调 |
| `ffpa_ink_crimson` | `bold;color:{0.58,0.12,0.12}` | **浅色信纸 / 电报窗** | 信纸/电报中的危机警示、核心争议焦点或红章批注（替代在白纸上刺眼的亮红） |
| `ffpa_ink_navy` | `bold;color:{0.12,0.26,0.46}` | **浅色信纸 / 电报窗** | 信纸/电报中的机构、法典、条约与地标高光（替代在白纸上看不清的 `#V` 白字与 `#yellow`） |
| `ffpa_ink_bronze` | `bold;color:{0.48,0.30,0.08}` | **浅色信纸 / 电报窗** | 信纸/电报中的历史名号、纲领与专名高光（替代深色底专用的 `#O` 亮金） |
| `ffpa_ink_cite` | `size:15;color:{0.35,0.33,0.30}` | **浅色信纸 / 电报窗** | 信纸/电报末尾的虚构文献出处、电讯发报落款 |

### 3.2 内联富文本、概念链接与图标使用准则

1. **游戏概念与动态对象优先于手写死文本**：
   - 涉及核心机制处自然接入 `[concept_legitimacy]`、`[concept_market]`、`[concept_market_access]`、`[concept_incorporation]`、`[concept_law]`、`[concept_great_power]`、`[concept_company]`、`[concept_radicals]`、`[concept_loyalists]`、`[concept_turmoil]`、`[concept_authority]`、`[concept_bureaucracy]`、`[concept_prestige]`、`[concept_infamy]` 等已核实原版概念（同段不重复刷屏）。
   - 在作用域明确成立的前提下，优先使用动态对象引用：`[ROOT.GetCountry.GetName]`、`[ROOT.GetCountry.GetCapital.GetCityHubName]`、`[ROOT.GetCountry.GetRuler.GetFullName]`、`[GetInterestGroupVariant('ig_...', GetPlayer).GetName]`（仅用于纯本地化风味指代且核对非玩家安全回退，或优先用基于 `ROOT.GetCountry` 的安全访问器 / `[GetLawType('...').GetName]` / `[GetBuildingType('...').GetName]` / `$STATE_...$`）。
   - **严格保护历史参与者语义**：凡涉及“前所有者”或“已签署历史选择”的动态变量（如 `*_completion_predecessor_v1`、`ffpa_usa_contract_company`），严格保留既有安全分支与无记录降级文本，绝不用现任统治者冒充多年前的签署人。
2. **高光密度控制（借鉴 VC 但拒绝“彩虹字”）**：
   - 每段约 `100–140` 字正文中，控制 `2–4` 处高光锚点（含概念链接与颜色强调），让读者一眼扫出**「谁 — 争什么 — 赌注是什么」**，不整句套双层亮色，不用空格伪居中。
3. **文本图标（`@icon!`）**：
   - 在效果面板、按钮提示、资源与财政说明中规范使用原版已验证图标（如 `@money!`、`@bur!`、`@aut!`、`@inf!`、`@con!`、`@green_checkmark!`、`@red_cross!`、`@warning!` 等，实装前逐一对照 `GAME/gui/texticons.gui` 核验键名），正文叙事中不滥插图标破坏阅读连贯感。

---

## 4. CMF 日志容器统一与事件窗口映射

### 4.1 东地中海日志「叙事 / 数值解耦」容器升级

参照 `com_gui_journal_entry.gui` 的真实纵向布局顺序（`status_desc` → `custom_widget_container_2` → `按钮` → `container_3` → `进度条` → `container_4` → `GetReason` → `container_5` → `完成条件`）：

- **问题现状**：北美/USA 日志及 4 项常驻治理日志已使用 `custom_widget_container_2` 展示当前/未来收益，但东地中海的以下日志仍把大段静态 `#bold 完成后择一...#!` 修正数字直接塞在 `*_reason` 里：
  - 基础重建与共同体（6 项：`je_ffpa_tur_rebuild_anatolia`、`je_ffpa_tur_ottoman_commonwealth`、`je_ffpa_tur_gate_of_two_continents`、`je_ffpa_gre_islands_and_mainland`、`je_ffpa_byz_new_rome`、`je_ffpa_byz_rhomaic_commonwealth`）
  - TUR 路线、工程与海峡（7 项：`je_ffpa_tur_charter_of_the_porte`、`je_ffpa_tur_second_foundation_of_ankara`、`je_ffpa_tur_reconstruction_directorate`、三项安纳托利亚工程、`je_ffpa_tur_new_straits_convention`）
  - 15 项帝国地区开发（`je_ffpa_via_egnatia` 等 15 项，已有 `container_4` 逐州工程进度，但永久州奖励仍塞在 `*_reason` 末尾）
  - TUR 8 条边疆收复前线与 BYZ 7 场复归战役（共 15 项，授权规则与胜利/和议/凯旋/超时结果仍塞在 `*_reason` 末尾）
- **升级方案**：
  - 在东地中海所属的只读 GUI 文件（`gui/ffpa_eastern_mediterranean_cmf.gui` 与 `gui/ffpa_regional_development_cmf.gui` / 生成器 `tools/generate_cmf_project_widgets.py`）中，为上述日志补充轻量、无状态的**「国策收益与结算概览」卡片组件**（挂载于 `custom_widget_container_2` 或 `custom_widget_container_5`，配备 `divider_clean.dds`、`#ffpa_section_header` 标题与清晰的分支/范围标注）。
  - 将静态奖励表彻底移出 `*_reason`，使全 Mod 所有 60 个日志的 `*_reason` 成为纯粹的叙事区，同时玩家无需翻找或死记即可在独立面板清晰对比各路线收益与代价。
  - **严格只读约束**：新增 GUI 组件不创建任何持久变量、不绑定业务 effect、不改变 CMF 进度条（`com_custom_widget_container_scripted_progress_bars`）既有挂载。

### 4.2 CMF 事件窗口（`gui_window`）体裁统一矩阵

全包事件按叙事量级与文书载体统一映射窗口，并确保**窗口底色与内联高光色板严格匹配**：

| 事件性质与体裁 | 选用窗口 `gui_window` | 底色属性与对应色板 | 典型适用范围 |
|---|---|---|---|
| **文明重铸 / 政权奠基里程碑** | `event_window_superevent_modern` | 深色底板 → 深色色板（`#V`/`#O`/`#yellow`） | 成立拜占庭《紫凤凰》、奥斯曼/罗马共同体达成、新罗马二次奠基、TUR 三路线终局宪章定稿、USA 合众国重缔或重大终局（核对现有弹窗与图片适配） |
| **跨省大会 / 战略决议 / 战役结算** | `event_window_widescreen_classic` | 深色底板 → 深色色板 | 复归会议与七大战役凯旋/和议、边疆委员会、计划大会、新海峡公约、西方整合四大盛会、地区治理会议 |
| **宪章草案 / 议会辩论 / 政治听证 / 企业契约** | `com_event_window_letter_image` 或 `com_event_window_letter_paper` | `letter_image` 为深色暗纹底 → 深色色板；`letter_paper` 为浅色纸底 → **墨水色板（`#ffpa_ink_*`）** | 制宪辩论、国民议会交锋、地籍/选票/官署语言法案、战后行省安置、北美与 USA 政治/宪章/经济/听证事件 |
| **前线交割 / 突发危机 / 紧急通告** | `com_event_window_telegram` | 浅色电报纸底 → **墨水色板（`#ffpa_ink_*`）** | 边疆前线完成/到期/撤回电讯、复归受挫、粮仓告罄、公共体断裂、联邦失信与繁荣破裂危机通报 |

> 注：北美宪章四场草案选择事件若保留原版窗口以确保长规则与按钮稳定展示，同样按深色底板色板精修排版；`tests/check_usa_event_presentation.py` 与 `tests/check_cmf_presentation.py` 中的纯样式机械断言将随新设计同步更新，保留所有数值、作用域、防重与资产存在性检查。

---

## 5. 模块拆解与五阶段推进计划

为保证近 5,500 条双语键值与 UI 改造的高质量落地，严格按**「先打样定标，再分批全量推进」**执行：

### Batch 0：排版底座实装 + 三大政体代表性打样校准包（本阶段完成后暂停请用户验收）
1. 创建 `gui/ffpa_textformatting.gui`（实装字号层级与深浅双色板，核验游戏图标与概念键名）。
2. 同步修订仓库内部文档 `docs/flavor-design-toolkit.md`（第 7 节）与 `skills/victoria3-victorian-century-flavor/`，清除“科员账本风”与“大火/烈火”旧教条。
3. 完成 **3 组跨政体、跨窗口的完整双语样稿 + CMF 容器示范**：
   - **样稿 1（BYZ 帝国与常驻治理）**：成立事件 `ffpa_formation_byzantium`《紫凤凰》（超事件窗）+ 主线日志 `je_ffpa_byz_new_rome`《新罗马再加冕》（含 CMF 收益容器抽离）+ 常驻日志 `je_ffpa_byz_military_households_v1`《军役户与权门》及电报/信纸事件 + 配套修正与特质 `_desc`。
   - **样稿 2（TUR 宪政路线与辩论链）**：路线日志 `je_ffpa_tur_charter_of_the_porte`《高门宪章》（含 CMF 收益容器抽离）+ 制宪事件 `ffpa_tur_flavor.10–13`（信纸窗墨水色板示范 + 终局超事件窗）+ 配套修正与特质 `_desc`。
   - **样稿 3（USA 联邦重缔与工业市场）**：日志 `je_ffpa_usa_federal_settlement_v1`《重新缔结联邦》+ 事件 `ffpa_usa_flavor.1–3` 与经济代表事件 `ffpa_usa_flavor.10` + 配套修正与集团理念 `_desc`。
4. **校准门禁**：展示样稿对比并请用户确认（可在游戏内直接查看这三组实际渲染效果），根据反馈微调字号、颜色浓度与叙事力度后，锁定最终标尺。

### Batch 1：东地中海 — 希腊与东罗马（GRE / BYZ）全量重铸
- 覆盖文件与切片：`ffpa_l_*.yml` 中 GRE 民族纲领覆盖键、BYZ 基础日志与一次性政治事件（`.5–.8`、`.20–.25`）、7 场复归战役日志与事件（`.39–.47`、`.100–.106`）、`ffpa_permanent_governance_l_*.yml` 与 `ffpa_eastern_mediterranean_cmf_l_*.yml` 中 BYZ 常驻治理，以及全部 BYZ 决议、按钮、修正、特质与理念 `_desc`；同步接入东地中海只读 CMF 收益面板。

### Batch 2：东地中海 — 奥斯曼与土耳其（TUR）全量重铸
- 覆盖文件与切片：`ffpa_l_*.yml` 中 TUR 基础重建/共同体/海峡与一次性政治事件（`.2–.4`、`.10–.15`）、`ffpa_turkish_flavor_l_*.yml` 全部内容（三条建国路线、三项安纳托利亚工程、计划大会、新海峡公约、三场地区治理会议、8 条边疆前线及 25 场前线事件）、`ffpa_permanent_governance_l_*.yml` 与 `ffpa_eastern_mediterranean_cmf_l_*.yml` 中 TUR 常驻治理，以及全部 TUR 决议、按钮、修正、特质与理念 `_desc`；同步接入 CMF 收益面板。

### Batch 3：东地中海 — 15 项帝国地区开发、西方整合与全球政治风味全量重铸
- 覆盖文件与切片：15 项地区开发日志与永久州修正 `_desc`（同步更新 `tools/generate_cmf_project_widgets.py` 及生成物 `ffpa_regional_development_cmf*`，将静态州奖励优雅并入 CMF 工程面板）、西方整合四大事件（`.30–.33`）及全部 v1/v2 修正 `_desc`、`ffpa_global_ig_l_*.yml` 八项全球利益集团理念名称/描述检查润色。

### Batch 4：北美前身与美利坚合众国（NA / USA）全量重铸与总验收
- 覆盖文件与切片：`ffpa_north_american_l_*.yml`（《州界之间》《一个更大的共同体》与 `ffpa_na_flavor.1–5`；USA《重新缔结联邦》、建国宪章与 `ffpa_usa_flavor.1–9, 16`）、`ffpa_north_american_economy_l_*.yml`（《大陆市场》《规模的力量》与 `.10–15`）、`ffpa_north_american_governance_l_*.yml`（《联邦的承诺》与 `.30–31, 40–41, 43–44`）、`ffpa_north_american_identity_l_*.yml`、`ffpa_usa_journal_presentation_l_*.yml`、`ffpa_north_american_cmf_l_*.yml`、`ffpa_north_american_projects_cmf_l_*.yml` 及 `tools/generate_usa_charter_rules.py` 规则润色。

---

## 6. 验证与工程安全护栏

1. **存档与机制零侵入校验**：
   - 不重命名任何持久变量、修正 ID、事件 ID、日志 ID 或自定义本地化入口；
   - 新增 CMF GUI 组件严格只读，不修改 `complete`、`fail`、`on_monthly_pulse`、`immediate` 或选项结算逻辑。
2. **底色—标签一致性自动化检查**：
   - 扩展 `tests/validate_localization.py`（或在表现层检查中验证）：所有格式标签严格闭合；绑定到 `com_event_window_letter_paper` / `com_event_window_telegram` 的事件文本不得误用浅色纸面上不可读的 `#V` / `#white` / `#yellow`；中英双语键值集合与动态 `$key$` / `[Scope...]` 引用 100% 对齐；保持 UTF-8 BOM。
3. **全套回归脚本**：
   - 每批次运行 `validate_localization.py`，并在涉及对应模块时运行 `check_cmf_presentation.py`、`check_cmf_project_views.py`、`check_eastern_accessibility.py`、`check_byz_reform_notification.py`、`check_north_america_*.py`、`check_usa_*.py`、`check_global_ig_positions.py` 及 `git diff --check`。
   - 遵守不在本机自动启动游戏的约束，清晰区分「静态与脚本子集检查通过」与「待游戏内实机视觉验收项」。
