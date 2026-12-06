# FFPA 术语重铸、冷却文案对齐与文档同步 — Gemini 文本执行计划

日期：2026-12-06  
执行者：Gemini（双语文本润色、全仓「复归」术语替换、冷却时长文案对齐、新增提示润色与项目文档同步）  
前置条件：Codex（逻辑计划）与 Opus（样式计划）均已完工并通过回归校验  
文风标准：[docs/agent-style-guide.md](../../agent-style-guide.md) 与 [skills/victoria3-victorian-century-flavor/SKILL.md](../../../skills/victoria3-victorian-century-flavor/SKILL.md)

---

## 1. 任务一：全仓清除「复归」（99 处中文 + 英中核对）

### 盘点范围（已核实）
- `localization/simp_chinese/ffpa_l_simp_chinese.yml`：73 处
- `localization/simp_chinese/ffpa_journal_ui_l_simp_chinese.yml`：18 处
- `localization/simp_chinese/ffpa_eastern_mediterranean_cmf_l_simp_chinese.yml`：5 处
- `localization/simp_chinese/ffpa_permanent_governance_l_simp_chinese.yml`：3 处
- 同步全仓 grep 排查其余 `.yml`（含 Codex/Opus 新建键）确保最终 `复归` 计数归零。

### 语境化替换标准（已获用户拍板）

| 原措辞 / 语境 | 标准替换 | 说明 |
|---|---|---|
| 日志分组名：`帝国复归` | **`帝国光复`** | 对应英文 `Imperial Restoration`，庄重有史感 |
| 战区日志名：`复归多瑙河与巴尔干`、`复归罗马阿非利加` | **`收复多瑙河与巴尔干`**、**`收复罗马阿非利加`** | 与其余战区（收复安纳托利亚、收复意大利、重建东方大区、重返埃及行省、远征西班尼亚）自然统一 |
| 会议与决策：`御前复归会议`、`复归战略会议`、`召集帝国复归御前会议` | **`御前收复会议`** / **`帝国光复御前会议`** | 视句式长短择优，不生硬堆砌 |
| 军事行动：`复归战争`、`复归战役`、`复归远征`、`复归战役动员`、`复归议程` | **`收复战役`** / **`光复之战`** / **`收复远征`** / **`战区动员`** / **`收复议程`** | 避免机械重复同一词，保持行文流畅 |
| 战后选项：`复归和议` | **`休兵和议`** 或 **`战后和议`** | 准确表达战后降恶名、休养生息的政治含义 |
| 思潮/定语：`罗马复归主义`、`新复归西方名城`、`七区复归后`、`复归大业` | **`罗马光复主义`** / **`新收复的西方名城`** / **`七大战区全部收复后`** / **`光复大业`** | — |
| 零星非战区语境（如“复归旧制/复归正统/复归平稳”） | **`回归`** / **`恢复`** | 用常用自然现代汉语 |

### 顺带语病/生硬词巡检
- 在修改上述 4 份文件时，顺手检查东地中海与常驻治理文案中是否存在其他同类“中二/伪古风/不知所云”的生造词，按 `docs/agent-style-guide.md` 改为冷峻克制的政史汉语；
- 核对对应英文键（`ffpa_l_english.yml` 等），保留历史地道的 *Restoration / Reclamation / Reconquest / Truce Settlement*，确保中英事实、主体、褒贬 100% 一致。

---

## 2. 任务二：常驻治理冷却时长与机制文案全量对齐

依据 Codex 实装的新冷却期，逐条核查中英 6 份相关本地化文件（`ffpa_permanent_governance_l_*.yml`、`ffpa_eastern_mediterranean_cmf_l_*.yml`、`ffpa_north_american_governance_l_*.yml`、`ffpa_journal_ui_l_*.yml`、`ffpa_l_*.yml`、`ffpa_turkish_flavor_l_*.yml`）：
- **BYZ《罗马人的公共体》**：三钮冷却尾注由 `12 个月 / 12 months` 对齐为 **`24 个月 / 24 months`**（注明主动施政维持 12 个月，空窗期 12 个月，危急态仍可破冷却应急一次）；
- **TUR《帝国簿册与行省中介》**：查账/行省清册 **`24 个月`**、双账折中 **`36 个月`**；
- **TUR《面包与首都》**：紧急采买/开仓平粜 **`18 个月`**、紧急配给 **`24 个月`**；
- **BYZ《军役户与权门》**：查账/赎地 **`24 个月`**、连坐税 **`36 个月`**；
- **USA《联邦的承诺》**：协商 **`30 个月`**（地方组织代表路线 **`24 个月`**）、资格审查/救济/信贷 **`30 个月`**、紧急授权/采购审查 **`48 个月`**；
- 核查按钮 `_desc` 均符合“1–2 句 `#lore` 政治意图 + 必要短尾注”，不复述原生 `效果：` 已展示的修正数值。

---

## 3. 任务三：新增 UI 文本与精简后日志文案润色

- **BYZ 7 条战区警告进度条**、**5 条常驻日志「危机计时」独立分区标题与悬浮说明**、**BYZ 公共体三支柱四态标签与悬浮说明**：统一按 VC 风格与 `docs/agent-style-guide.md` 润色中英双语，确保措辞凝练、历史质感一致、无孤儿 `status` 键残留。
- 核查删去多余 `status_desc` 的 4 类日志（BYZ 战区、TUR/BYZ 共同体、TUR 边疆前线、GRE 命运）的 `*_reason` 首段衔接是否自然，不因删除旧提示框而出现指代悬空（例如正文中是否还有“见上方状态框”之类的旧指代）。

---

## 4. 任务四：同步项目规范与玩家文档

在 Codex + Opus + Gemini 全部运行文件定稿后，同步更新：
1. [docs/superpowers/specs/2026-12-05-je-ui-and-event-window-standard-design.md](../specs/2026-12-05-je-ui-and-event-window-standard-design.md)：记录横幅右上角原生/动态 Buff 位（`modifiers_while_active` + `custom_widget_container_je_icon`）、VC 风格进度条（零下划线 + 百分比/整数去 `.00`）、危机计时 `custom_widget_container_4` 常态隐藏独立分区、BYZ 三支柱稳固度条、BYZ 7 战区警告条及多余 `status_desc` 清理；
2. [docs/superpowers/specs/2026-12-05-byz-overhaul-design.md](../specs/2026-12-05-byz-overhaul-design.md) & [docs/agent-style-guide.md](../../agent-style-guide.md) & [AGENTS.md](../../../AGENTS.md)：同步常驻冷却新平衡、「光复/收复」术语与最新 UI 约束；
3. [README.md](../../../README.md) 及 [docs/风味路线/BYZ-东罗马.markdown](../../%E9%A3%8E%E5%91%B3%E8%B7%AF%E7%BA%BF/BYZ-%E4%B8%9C%E7%BD%97%E9%A9%AC.markdown) / [TUR-土耳其.markdown](../../%E9%A3%8E%E5%91%B3%E8%B7%AF%E7%BA%BF/TUR-%E5%9C%9F%E8%80%B3%E5%85%B6.markdown) / [USA-美国.markdown](../../%E9%A3%8E%E5%91%B3%E8%B7%AF%E7%BA%BF/USA-%E7%BE%8E%E5%9B%BD.markdown)：同步玩家可见术语、进度条与冷却时长。

---

## 5. 最终验收检查
- 全仓简中本地化 `grep` 核验 `复归` = **0 处**；
- `python3 tests/validate_localization.py` PASS（英中键集合 100% 对齐、BOM、转义、格式标签闭合、`#ffpa_ink_` = 0）；
- `python3 tests/check_visible_variable_conditions.py`、`python3 tests/check_byz_overhaul_v2.py`、`python3 tests/check_cmf_project_views.py`、`git diff --check` 全部 PASS；
- 全仓 Markdown 相对路径链接 0 断链。
