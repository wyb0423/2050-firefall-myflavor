# FFPA Firefall Flavor Pack — Agent 开发指南

## 适用范围与目标

本文件适用于仓库根目录及全部子目录。统一战争、殖民塑形和全局平衡已经剥离到同级的 `2050-firefall-core-balance`；建筑清理已经剥离到同级的 `ffpa-building-pruning` 与 `ffpa-building-pruning-techres`；自动 PM 兼容已经剥离到同级的 `ffpa-techres-auto-pm-adapter`。本文件约束当前的 Firefall 风味合集，并登记与这些外部模块的边界。

本项目是面向 Firefall 与 Tech & Res 固定加载环境的单一风味内容包。发布、启用和依赖管理以整个合集为单位，运行时代码、持久状态、本地化和覆盖登记按国家或地区明确归属。判断任何定义是否正确时，必须以“当前游戏版本 + 所有上游 Mod + 本项目”按实际加载顺序形成的最终数据库为准，不能只看本仓库中的同名文件。

目标版本与前置关系见 [.metadata/metadata.json](.metadata/metadata.json)，推荐顺序见 [README](README.md)。本版从新局开始，必须保证同一版存档读回、成立国家和重复月度调度正常。旧存档迁移不作为发布条件。遇到带版本号或 migration 字样的脚本，先核对当前入口和写入方。

## 模块规约

下列细则与本文件同等有效。修改前先读[模块依赖与覆盖登记](docs/development/modules.md)，再读涉及模块的整份规约。跨模块工作按涉及范围一起核对。

| 修改范围 | 必读细则 |
|---|---|
| 希腊、土耳其、拜占庭、地区建设与西方整合 | [东地中海与地区工程](docs/development/eastern-mediterranean.md) |
| 北美前身、近邻统一、美国政治经济与宪章 | [北美接续与美国路线](docs/development/north-america.md) |
| 日志、按钮、提示、进度条和事件窗口 | [CMF 与日志](docs/development/cmf.md)和[回归清单](docs/journal-regression.md) |
| 全球利益集团、发布、素材、跨包接口与新增地域 | [模块依赖、覆盖与发布](docs/development/modules.md) |

## 生成与核对

- `tools/ffpa_script.py` 提供按原顺序读取脚本、重复键与日志结局的函数。生成器直接导入，独立检查脚本使用 `tests/script_support.py`。禁止从回归用例导入生成逻辑。
- `python3 tools/generate_tur_claims.py --check` 核对土耳其 34 组三段宣称。只改模板或有序州表，再生成对应块。保留塞浦路斯和阿勒颇双来源标记以及各段之间的手写效果。
- `python3 tools/generate_cmf_project_widgets.py --check` 核对地区、北美和进度提示。涉及宣称或界面时，分别加跑 `tests/check_tur_overhaul_v2.py` 或 `tests/check_cmf_project_views.py`。
- 全球理念和美国宪章按实际顺序传入上游目录。可重建的运行文件与报告仍须纳入版本管理。

## 开工前必须执行

1. 运行 `git status --short --branch`，确认用户已有修改。不得覆盖、回退、暂存或提交不属于当前任务的改动。
2. 用 `rg --files -uu -g '!/.git/**'` 盘点文件，用 `rg -n` 同时搜索定义、引用、本地化键和持久变量。
3. 确认游戏根目录、Workshop 根目录、目标 Mod、依赖版本与真实加载顺序。路径是环境输入，不得把新的机器绝对路径写进可复用实现。
4. 对要改的顶层键，依次检查原版、Tech & Res、Firefall 和本项目的最终定义；只有外部 Auto PM Adapter 的变更才需要额外检查两个 Auto-Apply Mod。
5. 在当前安装版本的相同目录、相同脚本类别、相同 scope 中寻找已工作的语法先例。IDE 提示和旧 Wiki 只能作为线索。
6. 先核对模块所有者，再改文件。跨模块修改必须说明接口变化和拆分影响。

## 命名、作用域与状态

- 新增自有技术 ID 使用 `ffpa_` 前缀，并继续细分为地区或国家前缀。现有东地中海沿用 `ffpa_tur_`、`ffpa_byz_`、`ffpa_region_`；新地区不得复用这些空间。
- 新事件使用独立的地区 namespace；`ffpa_flavor` 保留给既有东地中海事件，`ffpa_tur_flavor` 保留给 TUR 新状态机，两者均不供未来地区模块复用。
- 覆盖上游 ID 时保留上游名字，并在文件头注释来源、目标版本、覆盖原因和预期差异。
- trigger 不产生副作用，effect 改状态，script value 算数值，modifier 描述叠加量；不能跨类别照搬语法。
- 每次跨 country/state/building/market/strategic region scope 时，在复杂实现旁写明进入和返回的 scope。
- Firefall 的可成立国家在开局可能没有全局 country 对象。凡“当前国家必须是 TUR/GRE/BYZ”的排他身份门控，必须在 country scope 使用 `country_definition = cd:TUR`、`cd:GRE` 或 `cd:BYZ`；不得把 `c:TAG ?= this` / `c:TAG ?= ROOT` 作为唯一身份断言。
- `?=` 只用于目标对象允许不存在的可选 scope，例如外部国家关系、战争对象、保存 scope、事件目标或已经先用 `exists` 保护的 actor。审查时必须按 scope 与意图区分，禁止对 `c:TAG ?=` 做全仓盲目替换。
- 标识符可能包含连字符；工具和正则不得只接受字母、数字和下划线。
- 持久变量、event target、JE 状态、动态 modifier、事件 ID 和生成 ID 都是存档 API。
- 禁止静默复用含义已变的键。不能仅凭名称删除 `_v1` / `_v2` 键。
- 新游戏初始化、同版读档补发和周期刷新是三个入口，必须分别验证。
- 高频 AI 评分和月度 pulse 保持轻量；全世界、全州、全建筑遍历使用最低必要频率。

### 公司、国家集团与事件的六条约束

1. Victoria 3 `1.15.3` 的 `CGoodsPool::SPrestigeEntry::_Amounts[3]` 对每种 `base_good` 只提供槽位 0–2。按完整加载集核对，禁止新增第 4 项。满槽时共用有效名品，例如苏美尔埃蒂用 `prestige_good_generic_steel` 和 `prestige_good_generic_tools`，欧亚干线用 `prestige_good_oerlikon_engines` 和 `prestige_good_baku_oil`。
2. `create_power_bloc` 至少配一组匹配身份的 `primary_for_identity`。创建与 `add_principle` 都要检查 `unlocking_identity` 和 `blocking_identity`。贸易联盟以 `internal_trade` 或 `external_trade` 为主要原则组，禁用 `market_unification`。
3. 延迟或月度调度的一次性事件在 `immediate` 清除 `*_scheduled*` 时同步设置 `*_fired*`，调度与触发都要防重入。参见 `ffpa_tur_flavor.1`、`.40`、`.41`。
4. 选项的永久修正直接写入选项或显式预览。悬浮时尚未执行选项，不能靠本次才写入的变量决定是否显示奖励。
5. 事件 `desc` 和 `flavor` 不得复用 `option.name`。行政大典用 `.145.desc`、`.145.flavor`，保留 `.145.d`、`.145.f` 给第 4、6 项。
6. 路线终局逐区检查“已完成或已完整持有”（`complete OR owned`）。高门 `.139` 的七条边疆统一用 `ffpa_tur_front_prereq_*_satisfied_v2`，恢复路径覆盖 `hejaz_red_sea`。只查 `*_complete_v1` 会卡住提前取得领土的存档。

### 同版读档、公司和月度刷新

- 从变量写入点反查所有读者，包括公司 `attainable`、按钮、进度条、预测值、AI 和事件。搜索 `_choice_v`、`_terminal_v` 等存档键时不要限定政治路线前缀。阶段完成与玩家已经作答是两件事。
- 缺失表示“未选”时，数值相等判断沿用已验证的 `?=` 写法。大小比较、运算及跨对象读取先检查变量或目标是否存在。不能补写默认选择来消除报错。把派系或公司条件放在 `hidden_trigger` 中只改变显示。
- 移除修正的动作必须写在持有检查的分支内，在真正持有它的国家或州执行。补挂日志前同时核对活动和未激活实例。路线事件和月度补发共用恢复入口，连续调用两次要保持相同结果。
- 改动后按[回归表](docs/journal-regression.md)补测未选、已选、缺目标与重复刷新。模拟器若把缺值默认为 0，另加缺值读取断言或检查实际条件树。

## 本地化与文件格式

- 新增或审校风味文本、日志表现与事件窗口前，优先阅读统一风格总纲 [docs/agent-style-guide.md](docs/agent-style-guide.md)、[2026-12-05 日志表现层与事件弹窗统一设计规约](docs/superpowers/specs/2026-12-05-je-ui-and-event-window-standard-design.md) 与 [风味设计工具箱第 7 节](docs/flavor-design-toolkit.md#7-叙事与本地化原则)。全面对标 Victoria 3 原版与 Victorian Century 的历史纵深、真实政治博弈与多体裁风味段，同时按文本槽位分层控制修辞密度：叙事槽位保留贴合现场与时代分量的庄重书面语（不为去修辞而削成干瘪简报），建筑/PM/决议/修正 `_desc` 采用庄重凝练的现代书面语平铺直叙，事件选项写成克制果断的政务/外交决断（禁用破折号喊话与成语口号）；彻底摒弃“科员账本风”、“大火/烈火/天火/核浩劫”与“复归/铁序”等中二词汇、“衙署/俱生怨怼”等错位古词与生硬半文言，以及“殿堂/高地/全面飙升”等宣传式拔高词；日志按钮 `_desc` 精简为 1–2 句 `#lore` 政策意图，不复述原生 `效果：` 已展示的修正、数值与时长。
- 新增或润色 JE、事件及其选项，或调整相关文本排版与内容链时，使用更新后的仓库技能 [Victorian Century 风味写作与组织](skills/victoria3-victorian-century-flavor/SKILL.md)。
- 样式、窗口与表现层遵循 [docs/agent-style-guide.md](docs/agent-style-guide.md) §3 及 `gui/ffpa_textformatting.gui`：全仓事件以 **V3 原版默认事件窗**为主力，统一使用深色底板语义色板；超事件与宽屏事件按该指南 §3.4 限量；`com_event_window_letter_paper` / `letter_image` / `telegram` 及浅色墨水色板 `#ffpa_ink_*` 已停用（本地化引用保持为 0，定义仅休眠保留）；日志正文不堆放文字效果墙、奖励剧透、失败全文或危机文字表，先核实同版本概念、图标与作用域安全再投入运行文件。
- 新增任何玩家可见对象时，同步添加英文和简体中文键，并检查两份文件的键集合。
- 保留现有文件的 BOM、换行符、缩进和编码；不要因小改动重写整份脚本或本地化文件。
- 技术 ID 用于脚本和日志，显示文本使用本地化键。
- 本地化文件首行语言头必须保持正确；Victoria 3 本地化通常要求 UTF-8 BOM。
- 不在本地化中承诺脚本没有实现的精确阈值、持续时间或覆盖数量。

## 验证标准

### 每次修改的最低静态验证

- `.metadata/metadata.json` 能被 `ConvertFrom-Json` 解析。
- 修改文件的花括号、字符串、注释和顶层键结构正常。
- 新增引用能在“最终加载栈”中找到，而不只是本仓库。
- 新增玩家可见对象同时有英文和简体中文本地化。
- 同一 Mod 内没有意外重复顶层键；有意重复/注入要说明操作语义。
- 必跑 `python3 tests/check_playset_guardrails.py --game-root GAME --content-load CONTENT_LOAD_JSON`。清单须按实际顺序列出本机可读目录，本包只出现一次。五项检查覆盖名贵商品槽位、国家集团原则、进度条样式与单行说明、事件防重入、事件键冲突与占位文本。按每种基础商品最多 3 项审查，脚本允许上游已有超限清单原样保留，须单列报告。用 `--list-prose` 复核短文警告，另按[回归表](docs/journal-regression.md)核对悬浮与终局路径。
- 玩家可见入口、调度包装与其 readiness trigger 中的 TUR/GRE/BYZ 排他身份门控使用 strict `country_definition`；保留的 `c:TAG ?=` 必须能说明对象为何允许不存在。
- 全仓日志 `possible`、非隐藏 `outcome.trigger`、按钮 `possible` 与决议 `possible`（含嵌套 `scripted_trigger` 与 `REPLACE:` 替换定义）不得裸露 `has_variable` 或 `var:` 比较；运行 `python3 tests/check_visible_variable_conditions.py` 确认全仓可见条件树零泄漏。
- `git diff --check` 没有新增空白错误；但不要为通过检查而格式化用户无关文件。

### 运行时证据

依次区分以下五层，不要把“定义存在”当成“功能生效”：

1. 文件被加载且没有被后加载内容覆盖。
2. 顶层定义成功解析。
3. on_action / JE / decision / event 调度入口实际到达。
4. trigger 在正确 scope 成立，effect 确实执行。
5. 最终状态未被上游或另一模块回写、回滚或覆盖。

检查 Victoria 3 用户目录下 `logs/debug*.log`、`error*.log`、`game*.log` 的最新文件和轮转文件。错误归因必须同时依据 script location、最终定义来源、触发时间和调用链。

无法启动游戏时，交付说明必须分别列出：已静态确认、已由生成器断言、已由日志确认、仍需游戏内验证。

## Git 工作约定

- 本仓库可能长期有用户未提交工作；开工和交付都运行 `git status --short --branch`。
- 先获用户确认再改代码。验证后提交本次修改，生成器与变动的产物同批提交。仅按用户要求推送，禁止强推。
- 新分支默认使用 `codex/` 前缀。
- 不把 `.metadata/`、`localization/`、生成脚本、生成产物、覆盖报告、迁移文档或 `skills/` 加入 `.gitignore`。
- 大型生成文件是运行时产物，允许体积大；评审时重点看生成器差异、覆盖数字和哈希，而不是逐行阅读数十万行生成代码。
- 不把本机游戏路径、Workshop 路径、日志、存档、崩溃转储、编辑器状态或发布压缩包提交进仓库。

## 交付格式

完成任务时简要报告：

- 修改了哪个模块及其文件。
- 是否改变跨模块接口、上游覆盖或存档 API。
- 执行了哪些静态、生成器和运行时验证。
- 哪些结论仍需游戏内确认。
- 当前 Git 分支与工作树状态；不得把用户原有修改冒充为本次改动。
