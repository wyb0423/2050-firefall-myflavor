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

横幅、场景和里程碑执行通用规范 §2.1。地区色板用于局部材料，光线按现场天气与工作照明区分。日志图标按 2026-12-21 修订的[通用美术规范](2026-12-03-ffpa-custom-art-assets-spec.md#4-b-类图标52-个)制作。TUR 公司铭牌按 §6.1 验收。公司沿用游戏已有名贵商品。

### 2.1 技术规格总表（按 V3 `1.15` 本地原版资产核对）

| 类别 | 交付母图（PNG） | 游戏内目标路径与最终 DDS 规格 | 关键构图边界 |
|---|---|---|---|
| **B+ 日志图标** | `600×600` 透明 RGBA | `gfx/interface/icons/ffpa_icons/<id>.dds`<br>`150×150` 未压缩 BGRA32，带 mip，完整 mip 链 | 无自带圆框，24px 可辨认，材料本色 |
| **C+ 事件场景图** | `2560×1440` 不透明 RGB | `gfx/event_pictures/ffpa/<id>_{event,wide}.dds`<br>`1700×1200` / `1920×756` DXT5，带 mip | 主体放 `x 230–1700`（避让宽屏右侧文字栏） |
| **D 超事件里程碑大图** | `2560×1600` 不透明 RGB | `gfx/event_pictures/ffpa/ffpa_milestone_<id>.dds`<br>`1280×800` DXT5，带 mip | 右侧约 43% 被文字栏遮盖，**主体放 `x 0–1460`** |
| **E1 公司徽章图标** | `512×512` 透明 RGBA | `gfx/interface/icons/company_icons/ffpa_company_<id>.dds`<br>**`256×256` 未压缩 BGRA32，完整 mip** | 做旧铸造金属/珐琅铭牌，极短准确铸字逐字母核对，深浅底均清晰 |
| **E2 名贵商品图标** | `512×512` 透明 RGBA | `gfx/interface/icons/goods_icons/prestige_goods/ffpa_<id>_prestige.dds`<br>**`256×256` 未压缩 BGRA32，带完整 mip 链**（对齐原版 `krupp_guns_prestige.dds`） | 单一基础商品实物居中，不自画桂冠框，64px 原版 frame 合成与 32/24px 核验 |

> **施工解耦红线**：在新增 `.dds` 交付并放进仓库之前，脚本不得直接引用尚未存在的自定义路径（避免触发 `tests/check_event_picture_sizes.py` 失败）；施工 Agent 须先使用既有已验证资源临时占位并标记 `# TODO(art): <asset_id>`，新图落位后统一替换并跑通校验。

### 2.2 新增资产定稿清单（按优先级）

**2026-12-10 首批交付记录**共 18 件 PNG、22 份 DDS（P0 六件、P1 四件、P2 八件）。当时只做了静态校验。

**当前交付**保留 14 份 DDS。P0 四枚自制名贵商品图标及其母图已停用，P2 四张场景只交付 11 个事件实际使用的普通窗版。下表保留原始编号与设计记录。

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
| `ffpa_milestone_tur_porte_sovereign` | `ffpa_tur_flavor.139`《两海与两陆之主》 | 庆典后的接待廊，礼宾人员向行省代表交付一册装订的《高门宪章》。侧看交接，双方的脸、手与册子均在左侧 57% 内。以门廊纵深和远处的海峡承接正文，不使用可读文字。 |

#### P2：新增日志图标与关键场景图（8 件，已定稿）

- **日志图标（B+，4 件）**：
  - `ffpa_icon_anatolian_precursor`（破碎高原前身：石拱桥连接起伏高原剪影；`je_ffpa_pre_anatolian_unification_v2`）
  - `ffpa_icon_six_arrows_reform`（共和国六矢纲领：六支汇聚向上的红色金属箭矢；`je_ffpa_tur_republic_modernization_v2`）
  - `ffpa_icon_ankara_pact`（两海安全协约：盾面海峡双岸刻纹与橄榄枝；`je_ffpa_tur_republic_regional_pact_v2`）
  - `ffpa_icon_eurasian_bridge`（欧亚大陆陆桥：钢桁架大桥与输油管道；`je_ffpa_tur_directorate_landbridge_v2`）
- **事件场景图（C+，4 件）**：
  - `ffpa_scene_ankara_summit`（安卡拉多边峰会：外交圆桌与高窗透光；`ffpa_tur_flavor.115/.117/.118`）
  - `ffpa_scene_caucasus_pipeline`（高加索能源走廊：雪峰峡谷、油气管道与铁路；`ffpa_tur_flavor.161/.178`）
  - `ffpa_scene_red_sea_port`（汉志与红海港埠：赭红海岸、敞开的港口入口与连续深水航道，船体、码头和堤头按同一尺度绘制；`ffpa_tur_flavor.162/.179`）
  - `ffpa_scene_center_provinces_hall`（中枢与行省议事。从楼梯平台俯看省政厅。沿对角线布置受理柜台与档案柜，地方代表等候核验卷宗，队列与靠窗长凳之间留出通道。用于 `ffpa_tur_flavor.140–143` 与 `ffpa_tur_flavor.186`，行政大典 .145 保留档案专图）

---

## 3. 外部音乐接入计划：全仓超事件触发曲（TUR 4 首 + BYZ 2 首）

### 3.1 引擎接入边界（无需 FMOD Studio）

本轮仅制作全仓现有六场超事件的触发曲，每场独立一首，**不制作日常情绪曲，不注册音乐播放器分类**。依据本地 Victoria 3 `1.15` 的 `game/music/music.md` 与 Morgenröte 的原生音乐文件先例，采用纯文本与 Ogg 音频文件，不需要 FMOD `.bank` 编译。

- `music/ffpa_superevent_cues.txt`：六条已启用的 `mood = no` 曲目，文件路径为 `file:/music/<cue_id>.ogg`；对应超事件的 `immediate` 中启用 `play_music_cue = <cue_id>` 挂点。
- `localization/{english,simp_chinese}/ffpa_superevent_cues_l_*.yml`：仅登记六首触发曲的中英文显示名。
- **本地交付状态（2026-12-10）**：六首 Ogg 已落盘，曲目定义与事件挂点成对启用，不改变事件原有触发条件、窗口、奖励或短音效。未来缺失音源的定义及对应挂点须一并保持注释；本次仅面向本地使用，公开发布前仍须核验录音授权与完整署名。
- 原版文档说明，`play_music_cue` 仅对当前玩家国家奏效，且受当前曲目能否中断、目标曲目是否禁用及冷却约束；实际播放和衔接仍需游戏内试听确认。

### 3.2 六首超事件选曲建议（作品与备选）

下表是供选音源时试听的具体作品建议，不代表已经找到可随 Mod 再分发的录音。每首尽量选择有明确导入、主体和收束的 30–45 秒乐段；TUR 四首应分别体现建国、共和国、工业建设、高门终局的差异，BYZ 两首分别体现东正教礼仪与地中海秩序的史诗感。

| 触发曲 ID（交付文件名主体） | 超事件 | 首选 | 备选 A | 备选 B |
|---|---|---|---|---|
| `ffpa_tur_cue_formation` | `ffpa_tur_flavor.102`《安纳托利亚的再统一》 | *İzmir Marşı*（伊兹密尔进行曲）大型交响乐团纯器乐版，庄严、明亮的建国号角 | Zeki Üngör *İstiklâl Marşı*（独立进行曲）交响版尾声 | *Çanakkale Türküsü* 或 *Sarı Zeybek* 交响弦乐版 |
| `ffpa_tur_cue_republic_finale` | `ffpa_tur_flavor.119`《安卡拉和平秩序》 | Ulvi Cemal Erkin *Köçekçe* 尾声，或《第一交响曲》第四乐章高潮，现代共和国的明朗仪式感 | Cemal Reşit Rey *Onuncu Yıl Marşı*（十周年进行曲）纯管弦版 | 勃拉姆斯《学院节庆序曲》结尾 |
| `ffpa_tur_cue_directorate_finale` | `ffpa_tur_flavor.129`《欧亚动脉合龙》 | Arthur Honegger *Pacific 231* 后段冲刺高潮，或 Alexander Mosolov *The Iron Foundry*（钢铁铸造厂）高潮齐鸣，表现铁路、工业与建设速度 | 肖斯塔科维奇《节日序曲》结尾铜管齐奏 | Ahmet Adnan Saygun《第一交响曲》宏大乐段 |
| `ffpa_tur_cue_porte_finale` | `ffpa_tur_flavor.139`《两海与两陆之主》 | Callisto Guatelli *Aziziye Marşı* 或 *Mecidiye Marşı* 交响版，庄重的宫廷与帝国色彩 | *Ceddin Deden* 大型交响乐团改编版 | *Plevne Marşı* 庄严慢板交响版，或 Tanburi Cemil Bey *Sultaniyegâh Peşrev* 管弦版 |
| `ffpa_byz_cue_formation` | `formation.3`《重建东罗马》 | Manolis Kalomiris《第一交响曲“勇敢者”》终乐章含 *Ti Ipermaho* 圣咏的高潮段，东罗马重建与礼仪感 | *Soson, Kyrie, ton laon sou* 或 *Ti Ipermaho* 大合唱管弦版 | *Polychronion* 礼仪合唱 |
| `ffpa_byz_cue_renovatio` | `ffpa_flavor.65`《重铸地中海秩序》 | Ottorino Respighi《罗马的松树》第四乐章《亚壁古道的松树》结尾 40–45 秒，层层推进的终局凯旋 | Mikis Theodorakis *Axion Esti* 或 Vangelis *Mythodea* 终章 | 瓦格纳《黎恩济序曲》结尾凯旋号角段 |

可优先在 IMSLP、Musopen、Internet Archive、Wikimedia Commons 或演奏者的授权发布页面寻找候选录音。首选找不到合适授权版本时，从同一行备选中选择；不要仅凭作品年代或民间曲调身份推定录音已经进入公共领域。

### 3.3 音源交接与签收（与母图目录同级）

用户可直接把原始音频放在**仓库同级的 `../ffpa-audio-src/`**，不用先自行剪辑转码，也不要把母源直接塞入 Mod 的 `music/`。从仓库根目录看，建议结构如下（扩展名按实际音源，可为 FLAC / WAV / MP3 / Ogg）：

```text
../ffpa-audio-src/
  ffpa_tur_cue_formation.flac
  ffpa_tur_cue_republic_finale.flac
  ffpa_tur_cue_directorate_finale.flac
  ffpa_tur_cue_porte_finale.flac
  ffpa_byz_cue_formation.flac
  ffpa_byz_cue_renovatio.flac
  sources.md
```

- **交付**：文件主体严格对应上表 cue ID；有多个版本时可附 `_candidate_a`、`_candidate_b` 后缀，并在 `sources.md` 中标明首选。可分批交付，不必等六首齐备。
- **来源清单**：按 cue ID 登记文件名、作品名、作曲者、编曲者（如有）、演奏/录音者、确切来源 URL、许可与许可证明链接；如已有推荐剪辑点，可附原始起止时间（如 `02:10–02:50`）和试听备注。
- **签收**：逐首报告文件已收到/缺失、原始格式和时长、来源和授权是否齐备、拟用乐段与裁切时长；文件不可读则不进入启用流程；来源或许可未确认的本地音源不得随 Mod 公开分发。保留原始文件不覆盖。
- **加工与回执**：确认乐段后转码到 `music/<cue_id>.ogg`，核对编码、采样率、声道、时长、响度和是否削波，并试听淡入淡出；将成品路径、使用的源文件、实际截取时间和启用状态逐首回报；公开发布前补齐授权和署名。

**实际签收（2026-12-10）**：用户交付目录为同级 `../ffpa-art-src/12-10-audio/`，六个 MP3 文件均与 cue ID 一一对应（44.1 kHz、立体声）；下表根据文件内录音标签登记，来源 URL 与授权证明未随文件提供。母源未覆盖或修改。

所有成品位于 `music/<cue_id>.ogg`；统一 0.4 秒淡入，表中响度、真峰值为编码后 EBU R128 回读值。

| cue ID（源文件同名 .mp3） | 实际作品 / 录音标签 | 源时长 | 截取区间 | 成品 / 字节 | LUFS / dBTP | 淡出 |
|---|---|---:|---|---:|---:|---:|
| `ffpa_tur_cue_formation` | İstiklal Marşı；Zeki Üngör; Tekfen Filarmoni Orkestrası / TRT İstanbul Gençlik Korusu / Saim Akçıl；Özgürlük Notaları - Milli Marşın Öyküsü (Sony Music, 2021) | 1:16.20 | 00:25.0–01:06.5 | 41.5s / 678,270 | -16.0 / -4.0 | 2.0s |
| `ffpa_tur_cue_republic_finale` | Köçekçe；Ulvi Cemal Erkin; Bilkent Senfoni Orkestrası；Galatasaraylı Besteciler (MUZIKOTEK, 1997) | 9:20.80 | 08:36.0–09:18.0 | 42.0s / 804,025 | -15.6 / -1.2 | 1.5s |
| `ffpa_tur_cue_directorate_finale` | Festive Overture, Op. 96；Dmitri Shostakovich; Royal Philharmonic Orchestra / Grzegorz Nowak；Shostakovich: Symphony No. 5 - Festive Overture (Royal Philharmonic Orchestra, 2012) | 6:10.13 | 05:17.5–06:02.5 | 45.0s / 813,908 | -16.0 / -2.7 | 2.0s |
| `ffpa_tur_cue_porte_finale` | Ceddin Deden；Anonymous (source tag); Mansur Yeşildağ；Mehteran, Vol. 3 (Live Concert of the Mehteran Band / Ottoman Military Music) (Naz Müzik Yapım, 2011) | 2:10.30 | 00:00.0–00:42.0 | 42.0s / 688,292 | -16.0 / -6.7 | 2.5s |
| `ffpa_byz_cue_formation` | Russian Easter Festival Overture, Op. 36；Nikolai Rimsky-Korsakov; Gothenburg Symphony Orchestra / Neeme Järvi；Tchaikovsky: Overture "1812"; Marche Slave / Borodin: in The Steppes; Polovtsian Dances / Rimsky-Korsakov: Russian Easter; Capriccio (Deutsche Grammophon (DG), 1990) | 15:04.86 | 14:18.0–15:02.5 | 44.5s / 809,002 | -16.8 / -1.9 | 2.0s |
| `ffpa_byz_cue_renovatio` | I pini della Via Appia；Ottorino Respighi; Eugene Ormandy；Respighi: Pines Of Rome (Sony Music, 1994) | 4:46.75 | 04:04.0–04:46.7 | 42.7s / 796,274 | -16.0 / -4.5 | 2.0s |

选段说明：能量曲线显示共和国早段 00:52–01:32 的前约八秒较弱，终段 08:36–09:18 则有由弱至强的终章推进及自然终止，采用后者。重建总署避开曲尾长静音；高门采用开篇并将原曲 +1.7 dBTP 的过高峰值降至合规格范围（不能证明母源既有失真已修复）。BYZ 建国曲更新为里姆斯基-科萨科夫《俄罗斯复活节序曲》，采用末段高潮与自然收束的 44.5 秒；双遍 loudnorm 后额外降低 0.7 dB 以预留 Vorbis 编码峰值余量，编码后实测 -16.83 LUFS / -1.91 dBTP；地中海终局保留末尾凯旋段及余音。乐句边界依据能量曲线判断，尚未进行人工或游戏内试听。

### 3.4 统一截取及转码命令参考（签收后执行）

成品规格：**30–45 秒，Ogg Vorbis，44.1 kHz，立体声，`-q:a 5`；双遍 EBU R128 归一化，目标响度 -16 LUFS，真峰值目标 -1.5 dBTP，LRA 11；0.4 秒淡入、1.5–3 秒淡出**。以下为 40 秒示例（淡出起点为截取时长减去淡出时长），实际六首选段见上一节。从仓库根目录执行：

```bash
cue=ffpa_tur_cue_formation
# 示例起点 00:02:10，不是实际交付录音的剪辑点。
filter="atrim=duration=40,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.4,afade=t=out:st=37:d=3"
# 第一遍：采集同一截取段（含淡入淡出）的 JSON 测量值。
ffmpeg -ss 00:02:10 -i "../ffpa-audio-src/${cue}.flac" -map 0:a:0 -vn \
  -af "${filter},loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json" -f null -
# 第二遍：将报告中的 input_i/input_tp/input_lra/input_thresh/target_offset 填入变量。
ffmpeg -n -ss 00:02:10 -i "../ffpa-audio-src/${cue}.flac" -map 0:a:0 -vn -map_metadata -1 \
  -af "${filter},loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=${input_i}:measured_TP=${input_tp}:measured_LRA=${input_lra}:measured_thresh=${input_thresh}:offset=${target_offset}:linear=true" \
  -ar 44100 -ac 2 -c:a libvorbis -q:a 5 "music/${cue}.ogg"

ffprobe -v error -show_format -show_streams "music/${cue}.ogg"
ffmpeg -i "music/${cue}.ogg" -af "ebur128=peak=true" -f null -
```

`-n` 防止覆盖已有成品。根据第二次检测报告核对实际输入响度和真峰值，必要时重新调整归一化或剪辑，不能只凭转码成功判定响度合格。

### 3.5 版权与归属登记边界

先核实**作品、改编和所用录音**各自的权利状态。只有公版、CC0、允许本次衍生和再分发的 CC-BY 或具有明确相应授权的录音才可随 Mod 公开分发；不得将仅能在线收听、下载或供私人使用视为 Mod 再分发授权。本次实际交付由用户提供，六个录音版本与剪辑信息已在 3.3 及 `music/ffpa_superevent_cues.txt` 顶部登记，README 链接至此；当前已本地启用，但不声明任何录音的授权已核实。公开发布前必须核验并补全作品、改编、录音、来源 URL、许可证及许可证明和完整署名，不能将本地接入视为再分发许可。
