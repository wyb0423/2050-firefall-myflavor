# TUR 美术资产与外部音乐接入计划

- 日期：2026-12-09
- 配套文档：
  - 总设计规约：[2026-12-09 TUR 土耳其系统全面重铸设计规约](2026-12-09-tur-overhaul-design.md)
  - 施工计划：[2026-12-09 TUR 重铸 Codex 分阶段施工说明书](../plans/2026-12-09-tur-overhaul-codex-execution-plan.md)
  - 仓库美术基准规范：[2026-12-03 FFPA 自制美术资产需求与制作说明](2026-12-03-ffpa-custom-art-assets-spec.md)
- 文档定位：明确新增美术资产的技术规格与主题边界、既有备用图启用方案，以及外部音乐音源的选曲规划与 Victoria 3 原生 `music/` 接入规约；构图细节、转换脚本优化与具体音频剪辑留给下游制作方与施工 Agent 适度发挥。

---

## 1. 既有备用图即时启用（零新增制作成本）

仓库同级母图目录 `../ffpa-art-src/scenes/` 中已有 **3 张先前已验收的备用母图**（已在 TUR 重铸中解除 `skip` 并转换）。已接入以下 TUR 事件，其中央地动态事件改用本轮专图：

| 资产 ID | 画面主题 | 已接入目标 |
|---|---|---|
| `ffpa_scene_village_school` | 安纳托利亚高原乡村学堂 | `ffpa_tur_flavor.21`（重议村庄学院）、`.111`（国民语言与扫盲网） |
| `ffpa_scene_archive_registry` | 高大档案架与伏案抄录 | `ffpa_tur_flavor.1`（散佚宪档）、`.145`（国家行政大典） |
| `ffpa_scene_mandate_revoked` | 合上捆好的卷宗与熄灭台灯 | 10 条边疆前线主动撤回事件（`.77–.84`、`.165–.166`） |

同时将 `ffpa_flavor.2`（安纳托利亚重建定线）、`ffpa_tur_flavor.40`（总规划大会）、`ffpa_tur_flavor.41`（新海峡公约）、`ffpa_tur_flavor.60`（边疆最高会议）四场宽屏事件统一改用已存在的 `_wide.dds`（`public_address`、`engineering_works`、`straits_passage`、`council_debate`），告别原版通用齿轮视频。

---

## 2. 新增美术资产需求规格

全部新增资产须沿用 `2026-12-03` 基准规范：**19 世纪油画/水粉+轻版画笔触绘制 21 世纪重建场景**、**土耳其色板为主**（赭石 `#9C5B2E`、陶土红 `#A4442F`、高原橄榄 `#6B6B3A`、晨雾灰蓝 `#7E8C96` + 暖金/黄铜 `#A8873F`）、**禁止任何文字/伪文字、真实国旗国徽、可辨认面孔与赛博朋克/废土风格**。E1 按基准规范 §6.1 执行唯一短铭文例外，E1/E2 采用真实工业铭牌与商品实物风格，不套用日志暖金图标范式。

### 2.1 技术规格总表（按 V3 `1.15` 本地原版资产核对）

| 类别 | 交付母图（PNG） | 游戏内目标路径与最终 DDS 规格 | 关键构图边界 |
|---|---|---|---|
| **B+ 日志图标** | `600×600` 透明 RGBA | `gfx/interface/icons/ffpa_icons/<id>.dds`<br>`150×150` 未压缩 BGRA32，带 mip，主体实心占比 25%–40% | 无自带圆框，24px 可辨认，暖金/黄铜金属 |
| **C+ 事件场景图** | `2560×1440` 不透明 RGB | `gfx/event_pictures/ffpa/<id>_{event,wide}.dds`<br>`1700×1200` / `1920×756` DXT5，带 mip | 主体放 `x 230–1700`（避让宽屏右侧文字栏） |
| **D 超事件里程碑大图** | `2560×1600` 不透明 RGB | `gfx/event_pictures/ffpa/ffpa_milestone_<id>.dds`<br>`1280×800` DXT5，带 mip | 右侧约 43% 被文字栏遮盖，**主体放 `x 0–1460`** |
| **E1 公司徽章图标** | `512×512` 透明 RGBA | `gfx/interface/icons/company_icons/ffpa_company_<id>.dds`<br>**`256×256` 未压缩 BGRA32，完整 mip** | 做旧铸造金属/珐琅铭牌，极短准确铸字逐字母核对，深浅底均清晰 |
| **E2 名贵商品图标** | `512×512` 透明 RGBA | `gfx/interface/icons/goods_icons/prestige_goods/ffpa_<id>_prestige.dds`<br>**`256×256` 未压缩 BGRA32，带完整 mip 链**（对齐原版 `krupp_guns_prestige.dds`） | 单一基础商品实物居中，不自画桂冠框，64px 原版 frame 合成与 32/24px 核验 |

> **施工解耦红线**：在新增 `.dds` 交付并放进仓库之前，脚本不得直接引用尚未存在的自定义路径（避免触发 `tests/check_event_picture_sizes.py` 失败）；施工 Agent 须先使用既有已验证资源临时占位并标记 `# TODO(art): <asset_id>`，新图落位后统一替换并跑通校验。

### 2.2 新增资产定稿清单（按优先级）

**2026-12-10 定稿并接入：18 件 PNG → 22 份 DDS**（P0 六件、P1 四件、P2 八件）。母图在同级 `ffpa-art-src/`；DDS 接入与格式经静态校验，不等同于实机渲染。

#### P0：公司与名贵商品图标（6 件，总署陆桥与工业核心识别）

| 资产 ID | 类别 | 对应游戏对象 | 定稿画面 |
|---|---|---|---|
| `ffpa_company_sumer_eti` | E1 公司图标 | 苏美尔—埃蒂国家实业联合体 | v4 绿珐琅黄铜圆铭牌，三环几何中心徽记，铸字 SÜMER-ETİ / ANKARA |
| `ffpa_company_eurasian_corridor` | E1 公司图标 | 欧亚干线与能源总公司 | v4 蓝珐琅黄铜菱形铭牌，带翼车轮徽记，铸字 AVRASYA / ENERJİ |
| `ffpa_anatolian_alloy_steel_prestige` | E2 名贵商品 | 安纳托利亚特种合金钢（`steel`） | v2 三层精轧合金钢板，无生铁锭或自带边框 |
| `ffpa_bosphorus_turbines_prestige` | E2 名贵商品 | 博斯普鲁斯重型涡轮机组（`engines`） | v2 精密多级精钢涡轮转子（3/4 视角），无自带装饰 |
| `ffpa_anatolian_precision_tools_prestige` | E2 名贵商品 | 安纳托利亚精密工具（`tools`） | v2 卡尺及精密刀具组合，同一工具主题 |
| `ffpa_caucasus_refined_crude_prestige` | E2 名贵商品 | 高加索精制原油（`oil`） | v2 单一写实油桶（桶身工业色带，无外加桂冠） |

#### P1：超事件里程碑大图（4 件，单局最多见 2 件）

| 资产 ID | 对应超事件 | 画面方向建议（主体靠左 `x 0–1460`） |
|---|---|---|
| `ffpa_milestone_tur_formation` | `ffpa_tur_flavor.102`《安纳托利亚的再统一》 | 晨曦中的安纳托利亚高原古城与新立铁路栈桥，人群远景仰望泛化红白双色旗帜升起 |
| `ffpa_milestone_tur_republic_peace` | `ffpa_tur_flavor.119`《安卡拉和平秩序》 | 晴朗日光下宏伟的安卡拉石砌现代议会广场与各国代表车队，远处高原连绵 |
| `ffpa_milestone_tur_directorate_bridge` | `ffpa_tur_flavor.129`《欧亚动脉合龙》 | 跨越海峡的巨型公铁两用悬索桥与灯火通明的集装箱码头、高压电网绵延向远方山脉 |
| `ffpa_milestone_tur_porte_sovereign` | `ffpa_tur_flavor.139`《两海与两陆之主》 | 暮色金色余晖下的海峡穹顶宫城与万帆/现代货轮云集的海面，气势恢宏庄严 |

#### P2：新增日志图标与关键场景图（8 件，已定稿）

- **日志图标（B+，4 件）**：
  - `ffpa_icon_anatolian_precursor`（破碎高原前身：石拱桥连接起伏高原剪影；`je_ffpa_pre_anatolian_unification_v2`）
  - `ffpa_icon_six_arrows_reform`（共和国六矢纲领：六支汇聚向上的黄铜箭簇；`je_ffpa_tur_republic_modernization_v2`）
  - `ffpa_icon_ankara_pact`（两海安全协约：橄榄枝环绕海峡双岸与盾徽；`je_ffpa_tur_republic_regional_pact_v2`）
  - `ffpa_icon_eurasian_bridge`（欧亚大陆陆桥：钢桁架大桥与输油管道；`je_ffpa_tur_directorate_landbridge_v2`）
- **事件场景图（C+，4 件）**：
  - `ffpa_scene_ankara_summit`（安卡拉多边峰会：外交圆桌与高窗透光；`ffpa_tur_flavor.115/.117/.118`）
  - `ffpa_scene_caucasus_pipeline`（高加索能源走廊：雪峰峡谷、油气管道与铁路；`ffpa_tur_flavor.161/.178`）
  - `ffpa_scene_red_sea_port`（汉志与红海港埠：赭红海岸与防波堤港口；`ffpa_tur_flavor.162/.179`）
  - `ffpa_scene_center_provinces_hall`（中枢与行省议事：中央长案与各地行省代表地图；`ffpa_tur_flavor.140–143`；行政大典 .145 保留档案专图）

---

## 3. 外部音乐接入计划（Victoria 3 原生 `music/` 方案）

### 3.1 引擎接入边界（无需 FMOD Studio）

经本地 Victoria 3 `1.15`（`game/music/music.md`）与 `Morgenröte` 实证，Mod 可直接通过纯文本 + `.ogg` 音频文件接入自定义情绪音乐与事件触发曲，**完全不需要 FMOD `.bank` 编译**：

1. **音频目录与格式**：
   - 文件路径：`music/ffpa_tur_<slug>.ogg`；
   - 转码标准（供制作方或用户下载外部音源后用 `ffmpeg` 统一处理）：**Ogg Vorbis，44.1 kHz，立体声，质量 `-q:a 5`（约 160 kbps），响度归一化至 `-16 LUFS`**（峰值 `-1.5 dBTP`），确保与原版交响乐音量无缝衔接。
2. **脚本接线文件**：
   - `music/ffpa_tur_music.txt`：声明全部常规情绪曲（`mood = yes`，使用 `is_valid = { country_definition = cd:TUR ... }` 仅在游玩/观察 TUR 或安纳托利亚前身时触发）与里程碑提示曲（`mood = no`，由超事件 `immediate` 中的 `play_music_cue = ffpa_tur_cue_<id>` 即时播放）；
   - `music/music_player_categories/ffpa_tur_music_category.txt`：向游戏内置音乐播放器注册独立分类 `ffpa_tur_soundtrack`（便于玩家随时勾选、开关或点播）；
   - 本地化：`localization/{english,simp_chinese}/ffpa_tur_music_l_*.yml` 登记分类名与每首曲名。
3. **无音源安全降级约束**：
   - 在外部 `.ogg` 文件实际落位到 `music/` 之前，Codex **不得启用指向不存在 `.ogg` 文件的活动曲目定义**（可在 `music/ffpa_tur_music.txt` 中提供完整结构模板并默认注释，待 `.ogg` 放入后一键取消注释激活；事件中亦可保留短音效 `event:/SFX/UI/Alerts/event_appear` 与注释化 `play_music_cue` 挂点）。

### 3.2 推荐外部音源曲目清单（8 首，公版 / CC0 / CC-BY 可合法获取）

按 TUR 四种情绪氛围与超事件仪式感规划 **5 首常规情绪曲 + 3 首里程碑提示曲**。下游获取音源时可优先检索 **IMSLP（国际乐谱图书馆公版录音）、Musopen（CC0）、Internet Archive（78rpm/公版古典）、Wikimedia Commons（CC0/CC-BY）或 CC-BY 独立器乐库**，在不偏离曲风定位的前提下可自由替换为同品质公版/授权录音：

| 曲目 ID | 类型 | 触发条件 / 场景 | 推荐曲目方向与外部音源参考 |
|---|---|---|---|
| `ffpa_tur_mood_anatolia_dawn` | 情绪曲（`mood = yes`） | 安纳托利亚前身或 `TUR` 重建期通用 | **舒缓高原管弦/乌德琴与弦乐**：如经典安纳托利亚民谣交响改编（*Katibim / Üsküdar'a Gider İken* 或 *Sarı Gelin* 器乐室内乐公版/CC 演奏版），营造战后高原复苏氛围 |
| `ffpa_tur_mood_porte_court` | 情绪曲（`mood = yes`） | 高门路线（`ffpa_tur_state_project_v1 = 1`）加权优先 | **奥斯曼古典宫廷器乐（*Peşrev / Saz Semaisi*）**：如 Tanburi Cemil Bey 或 Kantemiroğlu（Dimitrie Cantemir）作品的公版/CC 器乐录音（乌德琴、奈伊笛、卡农琴），庄重典雅 |
| `ffpa_tur_mood_ankara_modern` | 情绪曲（`mood = yes`） | 安卡拉共和国路线（`= 2`）加权优先 | **现代土耳其交响/室内乐**：参考土耳其五人组（*Türk Beşleri*，如 Ulvi Cemal Erkin / Cemal Reşit Rey 风格）或现代地中海新古典弦乐（CC0/CC-BY 管弦乐），明快锐利 |
| `ffpa_tur_mood_directorate_steel` | 情绪曲（`mood = yes`） | 重建总署路线（`= 3`）加权优先 | **工业建设律动交响**：节奏感鲜明的 20 世纪工业/铁路主题交响小品（如 Arthur Honegger *Pacific 231* 风格或 CC0 现代极简弦乐脉冲），契合基建与规划张力 |
| `ffpa_tur_mood_frontier_march` | 情绪曲（`mood = yes`） | `TUR` 处于战争或存在活动边疆前线时高权重 | **军乐与边疆行进曲**：传统奥斯曼军乐（*Ceddin Deden* / *Hücum Marşı* 器乐改编）或公版土耳其进行曲风管弦乐，避免人声喧宾夺主 |
| `ffpa_tur_cue_formation` | 触发曲（`mood = no`） | `ffpa_tur_flavor.102` TUR 建国超事件（25–45 秒） | 庄严铜管与定音鼓渐强号角 + 弦乐齐奏（可选公版/CC0 庆典序曲高潮片段剪辑） |
| `ffpa_tur_cue_republic_directorate_finale` | 触发曲（`mood = no`） | `.119` 安卡拉和平秩序 / `.129` 欧亚动脉合龙终局超事件（30–50 秒） | 宏大明亮的现代交响终章片段（如经典公版交响曲辉煌尾声或现代新古典凯旋弦乐） |
| `ffpa_tur_cue_porte_finale` | 触发曲（`mood = no`） | `.139` 高门《两海与两陆之主》终局超事件（30–50 秒） | 浑厚东地中海铜管与弦乐大合奏（带传统奥斯曼音阶色彩的史诗终章） |

### 3.3 统一音频转码命令参考（供音源落位后执行）

```bash
# 示例：将任意外部 WAV/MP3/FLAC 转为 V3 规范 Ogg Vorbis（-16 LUFS）
ffmpeg -i input.flac -af "loudnorm=I=-16:TP=-1.5:LRA=11" \
  -ar 44100 -ac 2 -c:a libvorbis -q:a 5 music/ffpa_tur_mood_anatolia_dawn.ogg
```

### 3.4 版权与归属登记边界

凡引入外部 CC-BY 音源，须在 `music/ffpa_tur_music.txt` 顶部注释块及仓库 `README.md` 致谢区登记曲目名、作者、来源 URL 与许可证类型（与 `Morgenröte` 做法一致）；CC0 / 公共领域录音亦应留存来源记录，避免发布合规隐患。
