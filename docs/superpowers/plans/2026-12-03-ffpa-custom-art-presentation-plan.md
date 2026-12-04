# FFPA 自制美术表现层改造计划

- 日期：2026-12-03
- 资产需求：`docs/superpowers/specs/2026-12-03-ffpa-custom-art-assets-spec.md`
- 状态：第 0–2 批已于 2026-12-04 完成；62 件资产已定稿（见资产文档 §10）。下一步是第 3 批

## 1. 已定决策

| 项目 | 决定 |
|---|---|
| 人物肖像窗口（原方案 B） | **取消**。不改事件 `immediate`，不加 `save_scope_as` |
| 美术来源 | **全部自制 `.dds`**。不引用 VC 资产，不新增依赖。已在用的原版视频暂时保留，作为没有被自制图覆盖的事件的兜底；之后不再新增对原版美术的引用 |
| 日志分组 | 现有 6 组加横幅，并设 `themed = yes`；新建北美分组 `je_group_ffpa_north_america`，6 个北美 / USA 日志移入。TUR、BYZ、GRE 的基础日志继续留在 `je_group_historical_content`，`je_greek_nationalism` 不动 |
| 卡片式 GUI 组件（原方案 E） | 暂缓。需要另做底纹贴图，不在本期资产清单内 |

## 2. 改动范围

**会改的：**

- `common/journal_entry_groups/*`：`illustration`、`themed`，以及新分组定义
- 日志的 `icon` 和 `group` 字段（`group` 只改北美的 6 个）
- 事件的 `icon` 字段，以及有图片区的窗口里的 `event_image`
- 新分组的本地化
- 新增 `gfx/` 资产、转换脚本和校验测试
- 同步更新 `tests/check_north_america_preflight.py`、AGENTS 中的覆盖登记和相关文档

**不改的：**

- 事件的 `immediate`、`option`、`trigger`
- 日志的条件、效果、存档变量
- 平衡数值、`gui_window` 的选择
- 37 个没有 `gui_window` 的兼容覆盖事件

## 3. 已核实的技术事实

| 事实 | 依据 |
|---|---|
| 原版分组横幅都是 1108×200、DXT5、mips=11；写法是 `illustration = "..."` 加 `themed = yes` | 原版 `je_group_illu_*.dds`；`00_journal_entries.txt` 中的 `je_group_tanzimat` |
| `themed` 分组在日志列表里单独排在前面 | `gui/journal.gui` 517–552 |
| 横幅出现在两处：列表分组标题（`frame_small_mask_top`，左侧有组名），以及详情页顶部（alpha 0.65，中间叠 120×120 圆形图标框） | `journal.gui` 626–639；`journal_entry.gui` 167–186 |
| 日志图标的显示尺寸为 100（详情）、30、26、24、27（大纲栏）；原版事件图标是 150×150 RGB32、mips=8 | `journal.gui` 1013/1286/1343；`outliner_ongoing_types.gui` 1597 |
| 事件图标框 80×80，贴图显示 55×55 | 原版 `eventwindow.gui` 5–26 |
| 静态事件图分支只在 3 种窗口里有：`event_window_widescreen_classic`、`event_window_superevent_modern`、`com_event_window_letter_image`。超事件 modern 继承 `event_window_com_base`，只覆盖 `event_image_size`（1280×800）、`event_inner_shading`、`event_title_text_options` 三个块，基础模板 `event_image_content` 里的 `HasTexture` / `GetTexture` 分支保留 | CMF 3385002128 的 `com_widescreen_event_windows.gui`、`com_superevent_event_windows.gui`、`zz_com_base_game_event_windows.gui` |
| 宽屏窗口的图片区占屏幕 100%×70%，1920×1080 下为 1920×756，上下边缘渐隐。文字面板靠右、垂直居中，实色背景，宽约 600 px，盖住右侧约 31%（全宽裁切时对应母图 x ≈ 1760–2560） | `com_widescreen_event_windows.gui` |
| 超事件 modern 的文字面板靠右，宽约 550 px，盖住 1280 宽画面的右侧约 43% | `com_superevent_event_windows.gui` |
| 信纸配图窗口没有独立画框。静态图是文字列的第二层背景：alpha 0.5，横竖两向中心渐隐，`Corneredtiled` 且 `spriteborder = { 0 0 }`，即从左上角按原始像素平铺、不缩放。文字列约 630 px 宽（正文最宽 520，外层 margin 40×50，背景外扩 15×20），高度随正文和按钮数变化。90%×85% 的子组件只在 `Event.HasVideo` 时显示，只用于视频 | `com_letter_event_windows.gui` 8–372 |
| 电报窗口（`com_event_window_telegram`，10–199 行）和 `com_event_window_letter_paper` 都没有图片区。同文件 342 行的 `HasTexture` 属于 `com_event_window_newspaper` | `com_telegram_event_windows.gui`、`com_letter_event_windows.gui` |
| 本机的 Mod 2893069455（Realism AI Historical Flavor）自带一份 CMF 窗口副本，不是本包依赖。以上结论以 3385002128 为准 | 两个 Workshop 目录对比 |
| 已有先例：Mod 3585080181 在 `event_window_widescreen_classic` 中用 `event_image = { texture = ... }`，图是 1920×756 DXT5 | 该 Mod 的 `superevents_flavor_events.txt` |
| Pillow 11.3 能写 DXT1/3/5，但**不会生成 mipmap** | 本机写入测试 |
| 北美预检测试原先要求北美日志都在 `je_group_historical_content`；第 1 批起改为检查 `je_group_ffpa_north_america`、`themed = yes`、横幅文件存在且键名不与原版冲突 | `tests/check_north_america_preflight.py:183` |

**核实结论（2026-12-04，第 0 批）**：

1. 超事件 modern 支持静态图，D 类可以做。现有 8 个事件，分布在 3 个文件（4 + 3 + 1）。清单另补。
2. 信纸 paper 没有图片区，34 个事件只换图标。电报窗口也没有图片区，21 个事件只换图标，`_tele` 版取消。
3. 宽屏窗口右侧约 31% 被实色文字面板盖住。已定稿的 20 张场景图不返工，由转换脚本逐张调整裁切框（见资产文档 §5.1），裁切框在预览拼图上逐张确认。
4. 界面文字色值已登记到资产文档 §2.3。已定稿资产不因此改色。
5. 信纸配图窗口另裁竖版 `_letter`（640×1024），规格见资产文档 §5.1。

## 4. 分批

### 第 0 批：工具、核实与打样（不影响游戏内容）

- **已完成（2026-12-04）**：新增 `tools/ffpa_png_to_dds.py`，逐张裁切框写在 `tools/ffpa_art_crops.json`（10 张宽屏框、6 张信纸框，另有 2 张备用场景图设为跳过），已按预览拼图逐张确认，主体不再被裁切边切开。脚本要求如下：
  - 校验输入 PNG 的尺寸和模式；
  - 横幅和场景图输出 DXT5，图标输出未压缩 BGRA32；
  - 自己生成完整 mip 链：逐级缩小，每级单独编码后拼接，并写入 DDS 头的 `mipMapCount` 和 `DDSCAPS_MIPMAP` 标志；
  - 场景图按资产文档 §5.1 裁出 `_wide`（1920×756，支持逐张裁切框）和 `_letter`（640×1024）两种，裁切框参数放在一份逐张配置表里；
  - 图标中 alpha ≥ 240 的像素统一改为 255，边缘抗锯齿保留；
  - 跳过 `ffpa-art-src/previews/`；
  - 输出一张界面尺寸的预览拼图（PNG），用来对照检查。宽屏和超事件预览上画出文字面板的遮挡框。
- ~~完成 §3 的 4 项核实。~~ **已完成（2026-12-04）**，结论见 §3。
- ~~收到资产文档 §7 的 5 件打样后，转换并出预览拼图，由你确认风格，再通知制作方批量制作。~~ **已完成（2026-12-04）**：制作方一次交付全部 62 件，已确认为风格基准；3 个图标做了结构返工，其中 2 个又调了色。经过见资产文档 §10。

### 第 1 批：分组横幅 + 北美分组（A 类，7 张）

- **已完成（2026-12-04）**：7 张横幅已转换到 `gfx/interface/illustrations/journal/ffpa_je_group_illu_*.dds`（1108×200、DXT5、11 级 mip）；6 个分组改用自有横幅并设 `themed = yes`；新建 `common/journal_entry_groups/ffpa_north_american_group.txt`；6 个北美日志改组；预检测试、AGENTS 登记已同步。转换脚本修正：只转横幅或图标时不再校验场景裁切框。游戏内显示效果（含北美横幅正中被圆形图标框压住的情况）待确认。

- 6 个分组加 `illustration` 和 `themed = yes`。
- 新建 `je_group_ffpa_north_america`，`context = country`，带横幅。
- 中文、英文本地化：「大陆与联邦」/ "Continent and Union"。其他语言按 AGENTS 的约定处理。
- 6 个北美日志改 `group`，同步修改预检测试第 169–171 行。

### 第 2 批：图标（B 类，35 个）

- **已完成（2026-12-04）**：35 个图标转换到 `gfx/interface/icons/ffpa_icons/`（150×150、BGRA32、8 级 mip），全部被引用。55 个自有日志按附录 A 换图标；117 个自有事件中 110 个换成自制图标，其中包括全部 19 个 `timed_modifier_icons` 事件。对应规则：事件跟随所属日志的图标；选举、议会类事件用 `assembly`；地籍、税册类事件用 `treasury_census`；法令、宪章类事件用 `charter`；24 个边疆事件和边疆议事会都用 `frontier_front`。保留原版图标的 7 个：`ffpa_usa_flavor.40/.41`（联邦危机）、`ffpa_flavor.15/.25`（军团誓约）、`ffpa_flavor.30`（地中海投资大会）、`ffpa_flavor.47`（复归期限届满）、`ffpa_tur_flavor.22`（总参谋部入议会），都没有对应题材的自制图标。`check_usa_event_presentation`、`check_usa_governance` 的图标存在性检查改为同时查本仓库；前者原先要求“正好 4 种图标”，现改为只有 .40/.41 保留原版图标、且不得使用 `timed_modifier_icons`。图标在 24–30 px 下是否易认，待游戏内确认。

- 55 个自有日志按附录 A 换图标。
- 19 个用了 `timed_modifier_icons` 的事件全部换成自制图标。
- 其余事件：有对应自制图标的才换，没有的保留原版 `event_icons`。

### 第 3 批：事件场景图（C 类，20 张）

- 只处理有图片区的窗口：宽屏 32 个用 `_wide`，信纸配图 18 个用 `_letter`。电报 21 个、信纸 paper 34 个没有图片区，只换图标。
- S03 `frontier_stalled`、S04 `mandate_revoked` 原本只对应电报事件，本批暂不转换，留作备用（2026-12-04 决定）。母图保留在 `ffpa-art-src/`，转换脚本的逐张配置表里标为跳过；以后有宽屏或信纸配图事件用到时再加。
- `event_image = { video = ... }` 改为 `event_image = { texture = "gfx/event_pictures/ffpa/..." }`。按附录 B 的题材映射，用脚本生成逐事件对照表，先给你审阅，再落盘。
- 信纸配图窗口的静态图是文字列底图、按原始像素平铺（见 §3），所以另裁 `_letter` 版。

### 第 4 批：里程碑大图（D 类，有条件）

- 第 0 批已确认该窗口支持静态图。先补资产清单（最多 8 张，主体避开右侧约 43% 的文字面板），再交给制作方。

### 第 5 批：校验测试与登记

新增 `tests/check_ffpa_art_assets.py`，检查以下几项：

- 所有 `illustration`、`icon`、`texture` 路径都能在本仓库、原版或 CMF 中找到；
- `gfx/` 下的 DDS 尺寸、格式、mip 数量符合资产文档 §9；
- 不出现 VC 资产路径，也不出现 `timed_modifier_icons` 作事件图标；
- 所有 `je_group_ffpa_*` 都有横幅；
- `gfx/` 下没有未被引用的孤立资产。

另外：

- 更新 AGENTS 的覆盖登记和资产说明；
- `.gitattributes` 把 `*.dds` 标为二进制。

**每批都要跑**：本地化检查、北美 / USA 相关检查、新增的资产测试、`git diff --check`。

## 5. 游戏内待验证项（本机不启动游戏，由你验证）

1. 横幅在列表分组标题和详情页的显示效果：标题是否清晰，圆形图标是否挡住主体。
2. `themed` 分组在日志列表里的排序。
3. 图标在 24 px 和 100 px 下是否都清晰。
4. 静态场景图在宽屏窗口（逐张裁切框）和信纸配图窗口（`_letter` 平铺、只露上段）里的裁切与文字遮挡。
5. 自制 mip 链在不同 UI 缩放下有没有闪烁或发糊。
6. 北美横幅（已接受的例外）的远景穹顶，在详情页 65% 不透明度下是否显眼。
7. `federal_promise` 在 24–30 px 的日志列表里能否看出天平。

## 6. 风险

| 风险 | 应对 |
|---|---|
| 多模态模型产出风格不统一 | 先打样定基准；每批出预览拼图比对；不合格的退回重做 |
| 图里出现伪文字或 AI 瑕疵 | 资产文档 §8.2 自检清单，加上我这边的预览复核 |
| DXT5 压缩后横幅出现色带 | 必要时横幅改为未压缩 BGRA32，单张约 0.9 MB |
| 体积增加约 50 MB | 场景图控制在 20 张；需要时宽屏图降到 1600×630 |
| 静态图替换视频后少了动画 | 只替换被反复滥用的视频题材（比如 `signed_contract` 被用了 53 次） |

## 附录 A：日志 → 图标

| 日志 | 图标 |
|---|---|
| `je_ffpa_tur_front_*`（8 个） | `frontier_front` |
| `je_ffpa_byz_restore_{balkans,anatolia,oriens,aegyptus,africa,italia,spania}` | `imperial_restoration` |
| `je_ffpa_via_egnatia`、`je_ffpa_mauretanian_coastal_road` | `road` |
| `je_ffpa_danube_thrace_corridor`、`je_ffpa_anatolian_trunk_lines` | `rail_corridor` |
| `je_ffpa_southern_italian_harbors`、`je_ffpa_spanian_littoral`、`je_ffpa_ifriqiya_coastal_network` | `harbor` |
| `je_ffpa_aegean_maritime_network`、`je_ffpa_western_mediterranean_sea_lanes` | `sea_lanes` |
| `je_ffpa_nile_works`、`je_ffpa_mesopotamian_waterworks`、`je_ffpa_tur_cukurova_euphrates_works` | `waterworks` |
| `je_ffpa_levant_trade_corridor`、`je_ffpa_alexandria_sinai_axis` | `trade_corridor` |
| `je_ffpa_italian_urban_axis` | `urban_axis` |
| `je_ffpa_adriatic_arsenals` | `naval_arsenal` |
| `je_ffpa_tur_charter_of_the_porte` | `charter` |
| `je_ffpa_tur_second_foundation_of_ankara` | `assembly` |
| `je_ffpa_tur_reconstruction_directorate`、`je_ffpa_tur_rebuild_anatolia` | `directorate` |
| `je_ffpa_tur_black_sea_lifeline` | `lifeline` |
| `je_ffpa_tur_eastern_highlands_survey` | `survey` |
| `je_ffpa_tur_new_straits_convention`、`je_ffpa_tur_gate_of_two_continents` | `straits` |
| `je_ffpa_tur_imperial_registers_v1` | `registers` |
| `je_ffpa_tur_bread_and_capital_v1` | `bread` |
| `je_ffpa_byz_public_polity_v1` | `public_polity` |
| `je_ffpa_byz_military_households_v1` | `military_households` |
| `je_ffpa_byz_new_rome`、`je_ffpa_byz_restore_new_rome` | `imperial_crown` |
| `je_ffpa_byz_rhomaic_commonwealth`、`je_ffpa_byz_rhomaic_commonwealth_v2` | `rhomaic_commonwealth` |
| `je_ffpa_tur_ottoman_commonwealth` | `ottoman_commonwealth` |
| `je_ffpa_gre_islands_and_mainland` | `islands_mainland` |
| `je_ffpa_usa_continental_market_v1` | `continental_market` |
| `je_ffpa_usa_industrial_scale_v1` | `industrial_scale` |
| `je_ffpa_usa_federal_promise_v1` | `federal_promise` |
| `je_ffpa_na_local_recovery_v1` | `state_lines` |
| `je_ffpa_na_union_agenda_v1` | `union_agenda` |
| `je_ffpa_usa_federal_settlement_v1` | `federal_compact` |

兼容覆盖的日志不换图标：`je_greek_nationalism`、`je_meiji_restoration`、`je_red_summer`、`ztr_je_russian_absolutism`、`je_ottoman_empire_collapse`。

## 附录 B：事件题材 → 场景图（逐事件表在第 3 批生成）

| 事件族 | 窗口 | 场景 |
|---|---|---|
| `ffpa_tur_flavor.60–.68`（收复完成） | 宽屏 | `frontier_reclaimed` |
| `ffpa_tur_flavor.69–.76`（逾期） | 电报（无图片区，只换图标） | `frontier_stalled`：暂不转换，留作备用 |
| `ffpa_tur_flavor.77–.84`（撤回授权） | 电报（无图片区，只换图标） | `mandate_revoked`：暂不转换，留作备用 |
| `ffpa_tur_flavor.40`、`.32` | 宽屏 / 信纸 | `railway_construction` |
| `ffpa_tur_flavor.41` | 宽屏 | `straits_passage` |
| `ffpa_tur_flavor.50`、`.60` 一类治理会议 | 宽屏 | `council_debate` |
| `ffpa_tur_flavor.51` | 宽屏 | `waterworks` |
| `ffpa_tur_flavor.52` | 宽屏 | `port_and_trade` |
| `ffpa_tur_flavor.30`；`ffpa_flavor.21`、`.31` | 视窗口而定 | `land_survey` |
| `ffpa_tur_flavor.1`、`.11`、`.90`、`.91`；`ffpa_flavor.11`、`.13`、`.23` | 视窗口而定 | `archive_registry` |
| `ffpa_tur_flavor.92` 及面包类事件 | 视窗口而定 | `bread_and_capital` |
| `ffpa_tur_flavor.21` | 视窗口而定 | `village_school` |
| 东罗马公共体事件（如 `ffpa_flavor.50`） | 视窗口而定 | `roman_assembly` |
| `ffpa_flavor.53` 及军役户事件 | 视窗口而定 | `veterans_homestead` |
| 新罗马加冕类事件 | 视窗口而定 | `coronation_dome` |
| 美国经济事件 | 视窗口而定 | `na_continental_rail` / `engineering_works` |
| 美国政治与治理事件 | 视窗口而定 | `na_federal_hall` / `council_debate` / `public_address` |
| 北美地方事件 | 视窗口而定 | `na_main_street` |
| 超事件（`ffpa_tur_flavor.13`、`.23`、`.33` 等 8 个） | 超事件 | 保留视频，等第 4 批 |
