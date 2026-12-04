# FFPA 自制美术表现层改造计划

- 日期：2026-12-03
- 资产需求：`docs/superpowers/specs/2026-12-03-ffpa-custom-art-assets-spec.md`
- 状态：计划已定。62 件资产已于 2026-12-04 定稿（见资产文档 §10），下一步是第 0 批的转换脚本和 4 项核实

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
| 静态事件图可用：窗口里有 `Event.HasTexture` / `GetTexture` 分支；`event_window_widescreen_classic`、`com_event_window_letter_image`、`com_event_window_telegram`（440×292）都有这个分支 | CMF 的 `com_widescreen` / `com_letter` / `com_telegram_event_windows.gui` |
| 已有先例：Mod 3585080181 在 `event_window_widescreen_classic` 中用 `event_image = { texture = ... }`，图是 1920×756 DXT5 | 该 Mod 的 `superevents_flavor_events.txt` |
| Pillow 11.3 能写 DXT1/3/5，但**不会生成 mipmap** | 本机写入测试 |
| 北美预检测试要求北美日志都在 `je_group_historical_content` | `tests/check_north_america_preflight.py:169` |

**待核实**（放在第 0 批）：

1. CMF 的 `com_superevent_event_windows.gui` 里没找到 `GetTexture`，`event_window_superevent_modern` 是否支持静态图还不确定。这决定 D 类资产做不做。
2. `com_event_window_letter_paper` 有没有图片区。如果没有，这 34 个事件只换图标，不换配图。
3. 宽屏窗口里文字面板压在图上的哪个位置，据此修正 C 类的安全框。
4. 从 `gui/ffpa_textformatting.gui` 读出实际色值，用来校准资产文档 §2.3 的色板。

## 4. 分批

### 第 0 批：工具、核实与打样（不影响游戏内容）

- 新增 `tools/ffpa_png_to_dds.py`：
  - 校验输入 PNG 的尺寸和模式；
  - 横幅和场景图输出 DXT5，图标输出未压缩 BGRA32；
  - 自己生成完整 mip 链：逐级缩小，每级单独编码后拼接，并写入 DDS 头的 `mipMapCount` 和 `DDSCAPS_MIPMAP` 标志；
  - 场景图按资产文档 §5.1 自动裁出 `_wide`（1920×756）和 `_tele`（880×584）两种；
  - 图标中 alpha ≥ 240 的像素统一改为 255，边缘抗锯齿保留；
  - 跳过 `ffpa-art-src/previews/`；
  - 输出一张界面尺寸的预览拼图（PNG），用来对照检查。
- 完成 §3 的 4 项核实。
- ~~收到资产文档 §7 的 5 件打样后，转换并出预览拼图，由你确认风格，再通知制作方批量制作。~~ **已完成（2026-12-04）**：制作方一次交付全部 62 件，已确认为风格基准；3 个图标做了结构返工，其中 2 个又调了色。经过见资产文档 §10。

### 第 1 批：分组横幅 + 北美分组（A 类，7 张）

- 6 个分组加 `illustration` 和 `themed = yes`。
- 新建 `je_group_ffpa_north_america`，`context = country`，带横幅。
- 中文、英文本地化：「大陆与联邦」/ "Continent and Union"。其他语言按 AGENTS 的约定处理。
- 6 个北美日志改 `group`，同步修改预检测试第 169–171 行。

### 第 2 批：图标（B 类，35 个）

- 55 个自有日志按附录 A 换图标。
- 19 个用了 `timed_modifier_icons` 的事件全部换成自制图标。
- 其余事件：有对应自制图标的才换，没有的保留原版 `event_icons`。

### 第 3 批：事件场景图（C 类，20 张）

- 只处理有图片区的窗口：宽屏 32 个、电报 21 个、信纸配图 18 个。信纸是否处理，取决于第 0 批第 2 项的结果。
- `event_image = { video = ... }` 改为 `event_image = { texture = "gfx/event_pictures/ffpa/..." }`。按附录 B 的题材映射，用脚本生成逐事件对照表，先给你审阅，再落盘。
- `com_event_window_letter_image` 的图片区是比例尺寸（90%×85%），第 0 批确认实际像素后，再决定沿用 `_tele` 版还是另裁 `_letter` 版。

### 第 4 批：里程碑大图（D 类，有条件）

- 只有在第 0 批第 1 项确认可用后才做。到时补充资产清单，再交给制作方。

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
4. 静态场景图在宽屏、电报、信纸配图窗口里的裁切与文字遮挡。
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
| `ffpa_tur_flavor.69–.76`（逾期） | 电报 | `frontier_stalled` |
| `ffpa_tur_flavor.77–.84`（撤回授权） | 电报 | `mandate_revoked` |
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
