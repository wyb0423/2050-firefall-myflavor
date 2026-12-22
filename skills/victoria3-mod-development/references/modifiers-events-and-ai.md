# 事件、日志条目、修正与 AI

下表的脚本目录位于原版 `game/common/` 下。

| 问题 | 查哪里，留意什么 |
| --- | --- |
| 事件没触发或重复触发 | 从 `game/events/` 中的事件 ID 反查调用方。周期入口见 `on_actions/_on_actions.md` 和 `on_actions/00_code_on_actions.txt`。`on_monthly_pulse` 没有根作用域，`on_monthly_pulse_country` 的根是国家。延迟事件还要看触发时的条件和防重标记。 |
| 日志条目（JE）不显示或不结束 | 查 `journal_entries/journal_entries.md`。自动激活与 `add_journal_entry` 的条件不同。1.15 的结局按 `outcome` 分别定义，可对照 `journal_entries/00_reunify_china.txt`。 |
| 进度数值正确，界面却少了一项 | 查 `scripted_progress_bars/scripted_progress_bars.md` 的 `progress_condition` 和 `desc`，再看 `game/gui/journal_entry.gui`。普通 `if` 里的计算不会自动列成条件。 |
| 修正加给了谁、为何数值偏大 | 从 `static_modifiers/` 的具体组合查到 `modifier_type_definitions/modifier_types.md` 的传递范围。百分比显示和计算方式分开看。周期刷新还要查是否读回自身加成或重复续期。 |
| AI 为什么选择这个地区 | 对照 `ai_strategic_region_stance_types/` 的地区立场和 `ai_regional_objectives/ai_regional_objectives.md` 的目标。分清候选资格、相对权重和实际选中的国家或州。 |
