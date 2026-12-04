# BYZ 路线与数值系统深度重构实施规划（Gemini 叙事文本与本地化篇）

> **日期**：2026-12-04  
> **执行分工**：本规划文档专供 **Gemini** 在 `codex-executor` 完成脚本逻辑落地后，负责全部新增与重写内容的**英文 + 简体中文双语风味文本、CMF 只读展示文案与双底色排版精修**。  
> **配套逻辑文档**：所有脚本机制、精确数值与变量契约见 [2026-12-04-byz-overhaul-logic-and-mechanics-plan.md](2026-12-04-byz-overhaul-logic-and-mechanics-plan.md)。  
> **铁律**：
> 1. 100% 遵循 [docs/agent-style-guide.md](../../agent-style-guide.md)（对标 Victoria 3 原版与 Victorian Century 的大历史纵深与真实政治博弈；禁用“大火/烈火/天火”、禁用科员账本味、禁用审批式选项）；
> 2. **零逻辑侵入**：本阶段只修改 `localization/english/` 与 `localization/simp_chinese/` 下对应文件，绝不改动任何 `common/`、`events/`、`gui/` 脚本逻辑或变量名；
> 3. 所有涉及数值、期限、州范围的描述必须以 `codex-executor` 实际落地的最终脚本为唯一事实来源，严禁文本超前承诺。

---

## 1. 整体叙事定调与政体语感升级

本次重构解除“只允许君主制成立 BYZ”的硬锁，并新增三条国本路线与全战区终局，因此 BYZ 文本需同步完成三项语感升级：

1. **兼容君主制与非君主制（共和/元老院）**：
   - 在 `GRE → BYZ` 成立链、共同体、复归战役与公共体文本中，**不再默认皇帝或王室必然存在**；
   - 凡涉及国家元首或最高机关处，优先使用中性而庄重的制度称谓（如“君士坦丁堡的最高议事厅”“新罗马的执政中枢”“国都的法统机关”），或在确实限定皇权语境（如“紫衣与牧首”路线）时再明确提及冠冕与皇座。
2. **三条国本各自立声**：
   - **紫衣与牧首**：普世牧首区、帝国礼仪、千年公法与皇权正统的庄严厚重；
   - **元老院与公法**：公民大会、罗马法典、行省代表与宪政制衡的明晰思辨；
   - **军区与统帅**：边疆军区、统帅部军令、老兵军籍与地中海陆海铁血投射的凌厉刚劲。
3. **双底色严格隔离（`gui/ffpa_textformatting.gui`）**：
   - 深色窗口（JE 面板、原版窗、`event_window_widescreen_classic`、`event_window_superevent_modern`、`com_event_window_letter_image`）→ 使用 `#ffpa_section_header`、`#ffpa_gold_header`、`#ffpa_epigraph`、`#ffpa_sub_note` + `#V` / `#O` / `#yellow` / `#P` / `#N` / `#lore`；
   - 浅色纸面窗口（`com_event_window_letter_paper`、`com_event_window_telegram`）→ **严禁 `#V`/`#white`/`#yellow`**，全部使用 `#ffpa_ink_header`、`#ffpa_ink_bold`、`#ffpa_ink_navy`、`#ffpa_ink_bronze`、`#ffpa_ink_crimson`、`#ffpa_ink_cite`。

---

## 2. 分批施工清单与窗口/色板映射

### Batch 1：自定义 `GRE → BYZ` 链与《新罗马再加冕》国本大议

**目标文件**：`localization/{english,simp_chinese}/ffpa_l_*.yml`、`ffpa_eastern_mediterranean_cmf_l_*.yml`

| 内容对象 | 键范围 / 类型 | 窗口与色板 | 叙事与体裁要求 |
|---|---|---|---|
| **新日志：《爱琴海的十字路口》** | `je_ffpa_gre_hellenic_destiny_v1`（标题、`_reason`、`_status`） | JE 深色面板 → 深色色板 | 220–320 字纯叙事：交代核战与大崩溃后重建的希腊面临“固守爱琴海现代邦国”还是“重扛新罗马千年法统”的历史抉择；**绝不提 19 世纪科莱蒂斯演说，不预设君主制**。 |
| **开场事件 `ffpa_flavor.60`** | `.t / .d / .f / .a / .b` | `event_window_widescreen_classic` → 深色色板 | `.d`（100–150字）切入雅典议院/国政大会的路线摊牌；`.f`（160–240字）以**议会辩论实录**呈现稳健派与新罗马派的正面交锋；`.a`/`.b` 为鲜明政治决断。 |
| **现代希腊线完结 `ffpa_flavor.61` + 修正** | `.t / .d / .f / .a` + `ffpa_gre_modern_hellas_v1`（名与 `_desc`） | `event_window_superevent_modern` → 深色色板 | 写出拒绝帝国扩张、建成爱琴海现代海贸与学术强国的厚重历史自豪感，不写成“懦弱退缩”。 |
| **成立事件 `formation.3`（更新）** | `ffpa_formation_byzantium.t/.d/.f/.a` | `event_window_superevent_modern` → 深色色板 | 同步修改事实表述：仅陈述重申巴尔干与安纳托利亚法统核心，不再声称一步宣索全地中海；兼容非君主制成立者。 |
| **《新罗马再加冕》与国本大议 `ffpa_flavor.6`（重写）** | `je_ffpa_byz_new_rome_reason` + `ffpa_flavor.6.t/.d/.f/.a/.b/.c` + 3 项国本修正 `_desc` | JE 深色面板 + `event_window_superevent_modern` → 深色色板 | 日志主文聚焦“从战时拼合政权到确立新罗马首都与国本”；`ffpa_flavor.6` 扩展为**三选一**（紫衣与牧首 / 元老院与公法 / 军区与统帅），`.f` 采用**三方宪制辩词/档案摘录**，每项修正 `_desc` 写明其历史制度印记（45–100字）。 |

---

### Batch 2：《罗马共同体》提速说明 & 七大战区复归战役重构

**目标文件**：`localization/{english,simp_chinese}/ffpa_l_*.yml`、`ffpa_eastern_mediterranean_cmf_l_*.yml`

| 内容对象 | 键范围 / 类型 | 窗口与色板 | 叙事与体裁要求 |
|---|---|---|---|
| **《罗马共同体》CMF 提速提示** | `ffpa_eastern_mediterranean_cmf_l_*` 中三轴加速因子与进度条悬浮说明 | JE 深色面板 → 深色色板 | 清晰列出基础 `+1/月` 与国本/法律/合法性加速项来源，不塞回 `*_reason`。 |
| **御前复归会议 `ffpa_flavor.39`（更新）** | `.d / .f` 及各战区授权选项 tooltip | `event_window_widescreen_classic` → 深色色板 | 明确传达“外围五大战区由本次会议正式授予限时法理宣称”，体现帝国战略推演的仪式感与权衡。 |
| **七大战区 JE 与主动撤回按钮 + `ffpa_flavor.64`** | 7 条战区状态（新增“战时延后结算”状态）+ 撤回按钮名/`_desc` + `ffpa_flavor.64.t/.d/.f/.a` | JE 深色面板 + `com_event_window_telegram` → **浅色墨水色板（`#ffpa_ink_*`）** | `ffpa_flavor.64` 写成前线司令部发回君士坦丁堡的**止损撤回电讯**，克制体面地交代保留已占领土、撤回未竞宣称。 |
| **七大战区胜利 `.40–.46` + 差异化州/国修正** | 7 场胜利事件的和议/凯旋选项与 `.45`《重返七丘之城》升格重写 + 14 个州/国永久修正 `_desc` | `event_window_widescreen_classic`（`.45` 可用 `superevent_modern`）→ 深色色板 | **严格保留既有直接前所有者动态变量与无记录降级分支**；`.45` 重点写出重返意大利与罗马城的历史震动；清晰呈现“稳健和议（降恶名、缓权门） vs 凯旋乘胜（强军事、推权门）”的政治张力；14 项修正 `_desc` 各自凸显战区地理产业特征。 |
| **全战区终局超事件 `ffpa_flavor.65`《重铸地中海秩序》** | `.t / .d / .f / .a` + `ffpa_byz_renovatio_imperii_v1`（名与 `_desc`） | `event_window_superevent_modern` → 深色色板 | 全线最高潮：`.d`（120–160字）勾勒自直布罗陀至黎凡特重归一统的地缘图景；`.f`（200–260字）以**地中海沿岸诸港电讯与元老院/大教堂钟声交织的时代全景切片**收束，宏大冷峻、不落俗套。 |

---

### Batch 3：两项常驻治理重构（《军役户与权门》+《罗马人的公共体》）

**目标文件**：`localization/{english,simp_chinese}/ffpa_permanent_governance_l_*.yml`、`ffpa_eastern_mediterranean_cmf_l_*.yml`

| 内容对象 | 键范围 / 类型 | 窗口与色板 | 叙事与体裁要求 |
|---|---|---|---|
| **《军役户与权门》日志、压力因子与新档位** | `je_ffpa_byz_military_households_v1_reason`、压力因子名（复归战区/恶名/军方强势/国本等）、5 档修正 `_desc` | JE 深色面板 → 深色色板 | 主文（220–320字）彻底脱离“中世纪封建地主”单一叙事，聚焦**“复归战争催生的现代军功权门与行省强人集团”**；档位说明如实交代高压力的“军事/权威甜头”与“税容/官僚侵蚀”。 |
| **三阶段军制改革按钮 & 终局事件 `ffpa_flavor.66`《帝国军制大典》** | 3 个改革按钮 `_desc` + `ffpa_flavor.66.t/.d/.f/.a/.b` + 2 项永久军制遗产修正 `_desc` | JE 深色面板 + `event_window_superevent_modern` → 深色色板 | `ffpa_flavor.66` 写出历经多场复归大战与清丈整编后，终于彻底驯服军功权门、确立百年帝国军制的收官成就感；清晰对比“禁卫常备军团”与“现代军区防卫体系”的战略分野。 |
| **《罗马人的公共体》平战双态按钮与新修正** | `je_ffpa_byz_public_polity_v1_reason` + 3 个按钮的双态 `_desc`（健康主动施政 vs 危机救火）+ 3 项主动施政修正 `_desc` + CMF 面板（含已整合州 SoL 封顶说明） | JE 深色面板 → 深色色板 | 按钮与 CMF 面板让玩家一眼分清“支柱健康时点击发动 12 个月帝国施政（《帝国新敕令》/《行省公共赈济》/《帝国代表大会》）”与“预警/破裂时点击应急止损”；修正 `_desc` 补足厚重史笔。 |

---

### Batch 4：15 项帝国地区建设重规划 & 西方整合同步校订

**目标文件**：`localization/{english,simp_chinese}/ffpa_l_*.yml`、`ffpa_regional_development_cmf_l_*.yml`

| 内容对象 | 键范围 / 类型 | 窗口与色板 | 叙事与体裁要求 |
|---|---|---|---|
| **15 项地区建设修正 `_desc` 与 CMF 收益卡片** | 15 项 `ffpa_region_*_desc` + `ffpa_regional_development_cmf_l_*` | JE 深色面板 → 深色色板 | 同步更新 15 项特色州 buff 的描述，凸显各地区独特定位（如美索不达米亚油农双引擎、亚得里亚主力军港、意大利头号工业学术都会、西班尼亚矿冶带等），同时确保 `TUR` 与 `BYZ` 视角均自然贴合。 |
| **西方整合四大事件（`.30–.33`）微调校订** | 检查 `.30–.33` 正文与触发前提表述 | `event_window_widescreen_classic` → 深色色板 | 确保事件正文不再声称“全西方大工程均已完工”，与提前后的实际触发时机（如刚站稳西地中海/意大利立足点即可议定西方公民权章程）100% 事实一致。 |

---

## 3. Gemini 交付前硬性检查清单

每次完成一个 Batch 的双语文本写入后，必须逐项核对并运行验证：

1. **文风红线扫描**：全文 grep 确认零新增 `大火`、`烈火`、`天火`、`书记员翻开账簿`、`登记为已完成` 等黑名单表达。
2. **底色—标签一致性**：
   - 所有 `com_event_window_telegram`（如 `ffpa_flavor.64`、`.50`）与 `com_event_window_letter_paper`（如 `.51`、`.52`）事件文本，严禁出现 `#V`、`#white`、`#yellow`；
   - 深色面板/超事件/宽屏事件严禁误用 `#ffpa_ink_*`。
3. **事实与数值对齐**：逐条核对日志 CMF 面板、按钮 tooltip 与修正 `_desc` 中提及的百分比、年限、冷却（如公共体 12 个月冷却、SoL 基线 18.0 封顶、战区 10/12/15 年与撤回 3 年冷却），与 `codex-executor` 最终脚本完全一致。
4. **动态对象与降级**：确认所有 `[ROOT.GetCountry.GetName]`、前所有者动态分支、非君主制称谓均无作用域错配，旧档无历史记录时能自然降级。
5. **自动化校验**：
   - 运行 `python3 tests/validate_localization.py`（检查 UTF-8 BOM、双语键集合 100% 一致、格式标签闭合、动态 token 对齐）；
   - 运行 `git diff --check`；
   - 交付报告中明确列出已完成的 Batch、修改的本地化文件与键数，并注明游戏内换行/排版/悬浮效果仍待实机验收。

---

## 4. Opus 第三棒专项打磨指引（视觉风格与富文本重点标识）

在 Gemini 完成双语初稿与事实对齐后，交由 **Opus** 执行最终的**风格升华与富文本视觉精修**。本阶段不规定死板句式，充分依托 Opus 自身审美，但需锚定以下风格标尺与护栏：

### 4.1 风格标尺：对标 Victoria 3 原版 DLC 与 Victorian Century
- **视觉重点标识（Visual Focal Anchors）**：借鉴原版 DLC 与 Victorian Century 极强的“扫读可读性”——通过字号层级（`#ffpa_section_header` / `#ffpa_gold_header` / `#ffpa_epigraph` / `#ffpa_sub_note`）、概念链接（`[concept_...]`）与语义色高光（`#V` / `#O` / `#yellow` / `#P` / `#N` / `#lore` 及浅色底专用的 `#ffpa_ink_*`），让玩家一眼抓住每段的**权力主体、核心法案/机构、历史纲领与赌注**，既有视觉冲击力又不沦为“全段彩虹字”。
- **文书与版式仪式感**：在超事件（如 `ffpa_flavor.65`、`ffpa_flavor.6`、`ffpa_flavor.66`）、宽屏大会（`ffpa_flavor.60`、`.39–.46`）与信纸/电报窗（`.64`、`.50–.52`）中，灵活运用**题记引语、宪章条文编号、演说引号分段、档案/电讯落款尾注**，营造原版与 VC 式的厚重时代载体感。
- **政体气韵与情绪张力**：强化东罗马公法、普世牧首区、元老院宪政与军区统帅部的文辞分野，打磨事件选项的政治锋芒与历史回响。

### 4.2 Opus 施工护栏与推荐流程
1. **参考底座**：通读 [docs/agent-style-guide.md](../../agent-style-guide.md) 与 [gui/ffpa_textformatting.gui](../../../gui/ffpa_textformatting.gui)（允许视排版需要对 `ffpa_textformatting.gui` 做克制的字号/色值微调，不改其他 `gui/` 布局与脚本逻辑）。
2. **三条防翻车红线**：
   - **双底色隔离**：`com_event_window_telegram` 与 `com_event_window_letter_paper` 浅色纸面**禁用** `#V`、`#white`、`#yellow`，统一使用 `#ffpa_ink_*` 墨水色板；
   - **零幻觉与保结构**：不删改已有动态作用域 token，不编造原版不存在的 `[concept_...]` 或 `@icon!`，不把已抽离到 CMF 容器的数值表塞回 `*_reason`；
   - **先打样再批量**：先挑 3 个代表样本（如超事件 `ffpa_flavor.65` + 浅色电报 `ffpa_flavor.64` + 《军役户与权门》日志）定标富文本密度与视觉节奏，确认后再按 Batch 通润。
3. **收尾兜底**：完成后运行 `python3 tests/validate_localization.py`、`python3 tests/check_cmf_presentation.py` 与 `git diff --check`，确保所有富文本标签闭合、UTF-8 BOM 完整且双语键 100% 同步。
