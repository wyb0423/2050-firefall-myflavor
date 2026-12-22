# 作用域与本地化

**原生命令能用在哪里？** 查目标版本导出的脚本文档。以 1.15.3 的 [触发器](https://github.com/Victoria-3-Modding-Co-op/Modding-Digests/blob/main/1.15.3/docs/triggers.log) 和 [效果](https://github.com/Victoria-3-Modding-Co-op/Modding-Digests/blob/main/1.15.3/docs/effects.log) 为例，`Supported Scopes` 说明从哪里调用，迭代器的 `Supported Targets` 说明进入块后操作谁。再找相同入口和参数形式的原版用法。

**脚本里的名字从哪来？** 查原版和相关 Mod 的 `common/scripted_triggers/`、`common/scripted_effects/`。沿调用方追到入口，确认 `root`、`prev` 和 `scope:名称` 分别指向谁。界面取值还要查 `gui/` 中的实际绑定。

**本地化报错？** 对照 `game/localization/` 的语言头、UTF-8 BOM 和同类键。1.15 起，函数的字符串参数内嵌另一条本地化时，留意 `[Concept('concept_province','$concept_provinces|q$')]` 中的 `|q`。普通键引用无需统一改写。

**批量解析有遗漏？** 检查带连字符的 ID、操作前缀、注释、引号和嵌套块。重复键可能有意义，例如同一日志条目的多个 `outcome`。
