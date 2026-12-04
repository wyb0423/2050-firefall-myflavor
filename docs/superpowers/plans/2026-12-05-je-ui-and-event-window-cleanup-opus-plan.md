# FFPA 全仓日志文案、按钮瘦身与事件深色富文本精修计划（Opus 样式与文本篇）

> **日期**：2026-12-05  
> **执行分工**：本计划专供 **Opus** 在 `codex-executor` 完成 [2026-12-05-je-ui-and-event-window-cleanup-codex-plan.md](2026-12-05-je-ui-and-event-window-cleanup-codex-plan.md) 的逻辑、GUI 与窗口收口后执行。  
> **核心目标**：依托 Opus 的审美与文字掌控力，全面对标 **Victoria 3 原版 DLC** 与 **Victorian Century** 的清晰视觉重点标识风格，完成全仓双语（英文 + 简中）本地化精修与样式统一，**零脚本逻辑侵入**。  
> **参考底座**：通读 [docs/agent-style-guide.md](../../agent-style-guide.md) 与 [gui/ffpa_textformatting.gui](../../../gui/ffpa_textformatting.gui)（注意：由于信纸/电报窗已全面撤回原版深色窗，全仓事件正文全面回归深色底板色板）。

---

## 1. 全仓 `#ffpa_ink_*` 回收与深色视觉重点标识统一

### 背景与目标
此前为了适配浅色底板的 `com_event_window_letter_paper` 与 `com_event_window_telegram`，大量事件正文使用了深色墨水标签（`#ffpa_ink_header`、`#ffpa_ink_bold`、`#ffpa_ink_navy`、`#ffpa_ink_bronze`、`#ffpa_ink_crimson`、`#ffpa_ink_cite`）。随着全部信纸与电报窗撤回为 **V3 原版深色默认窗**，这些墨水标签在深灰底板上会变得发暗难以辨认。

### Opus 施工任务
1. **全仓扫描并回收 `#ffpa_ink_*`**：
   - 将所有已切回原版深色事件窗的文本（涵盖东地中海、TUR、BYZ、常驻治理、北美/USA 全部事件）中的 `#ffpa_ink_*` 替换为**深色底板高光体系**：
     - `#ffpa_ink_header` → `#ffpa_section_header` 或 `#ffpa_gold_header`
     - `#ffpa_ink_bold` / `#ffpa_ink_navy` → `#V`（核心制度/机关/地标）
     - `#ffpa_ink_bronze` → `#O` 或 `#yellow`（历史纲领/专名/关键名号）
     - `#ffpa_ink_crimson` → `#N` 或 `#O`（危机警示/政治焦点）
     - `#ffpa_ink_cite` → `#ffpa_sub_note` 或 `#lore`（档案/电讯落款尾注）
2. **对标原版 DLC & Victorian Century 视觉重点精修**：
   - 保持每 100–140 字 `2–4` 处高光锚点，让玩家扫读即抓出**权力主体、核心法案/机构、历史赌注**；
   - 对被降级为原版默认窗或少量保留宽屏窗的关键事件，顺手打磨开篇题记、引语分段与落款层次，使之在原版事件窗的宽窄比例下阅读舒适、不显拥挤。

---

## 2. 按钮 `_desc` 全仓瘦身与去冗余

### 现存问题
此前大量日志按钮的 `_desc` 既写了风味，又把下方原生 `效果：` 已经自动展示的 buff 名称、数值百分比、持续月数和条件分支复述了一遍，导致鼠标悬浮框冗长繁杂。

### Opus 施工任务
- 逐一精修全仓所有日志按钮（BYZ 公共体 3 按钮、BYZ 权门控制与三阶段改革 6 按钮、BYZ 7 战区撤回按钮、TUR 簿册/粮仓 6 按钮、北美/USA 全部按钮）：
  - **砍掉所有与下方 `效果：` 重复的 buff 明细、持续时长与冗余分支说明书**；
  - 只保留 **1–2 句凝练有力、带历史现场感的 `#lore` 风味说明**；
  - 仅在原生效果区无法自动体现且对玩家决策至关重要的极少数信息处（例如简洁的冷却时长或特殊前置），附一句极短的高亮尾注，绝不写成说明书。

---

## 3. 进度条悬浮明细、危机条、阶段指引与 `custom_tooltip` 质感润色

按 Codex 交接清单 `tests/ui_cleanup_v3_localization_keys.md` 逐项打磨全部新增/重写的界面短文本：

1. **进度条悬浮与逐行因子文案**：
   - 确保每条进度条的顶部摘要极简克制（去掉此前堆砌的长段规则说明）；
   - 每个影响因素的标签简洁直白、对齐一致，红/绿数值标识醒目易扫读（未生效行清晰柔和，生效行红/绿对比鲜明）。
2. **原生 `outcome`（完成/失败结果）悬浮与顶部效果图标提示**：
   - 精修从正文迁回原生 `outcome` 的事件结果摘要（`event_outcome_desc`），让玩家鼠标移到完成/失败事件上时，能一眼看懂核心奖惩与政治分支，文字干净利落。
3. **阶段格指引 & 封装后的 `custom_tooltip` 条件文本**：
   - 润色 Codex 新增的各类 `custom_tooltip`（替代裸 `has_variable` / `var:` 的全部条件行），使之读起来像原生 V3 的自然中文/英文（如“至少完成 #V 1场#! 复归战役”“已确立 #O 军区与统帅#! 国本”“当前处于非冷却期”），风格统一、无机械翻译腔。
   - 核对《军役户与权门》与北美等阶段格指引，确保方向描述准确、措辞简明。

---

## 4. 同步更新项目风格说明文档

- 同步修订 [docs/agent-style-guide.md](../../agent-style-guide.md) 第 3 节（CMF 表现层与事件窗口映射），记录最新确立的仓库规范：
  - 日志当前效果走原版/紧凑图标悬浮，完成/失败结果走原生 `outcome` 悬浮，不再把效果表与失败全文塞进日志正文；
  - 禁用裸 `has_variable` / `var:` 向玩家展示；
  - 全面回归 V3 原版默认事件窗（严控超事件与宽屏数量，不再使用信纸/电报弹窗）。

---

## 5. Opus 交付前必跑校验

1. 全仓检查不再存在误用于深色窗口的 `#ffpa_ink_*`（或全部清零）；
2. 黑名单扫描确认零新增 `大火`、`烈火`、`天火`、`书记员翻开账簿`、`登记为已完成`；
3. 运行 `python3 tests/validate_localization.py`（UTF-8 BOM、双语键 100% 一致、所有富文本标签闭合、概念与动态 token 无错误）；
4. 运行 Codex 更新后的全套展示与裸变量回归测试 + `git diff --check`。
