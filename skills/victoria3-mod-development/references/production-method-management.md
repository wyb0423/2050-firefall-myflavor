# 建筑与生产方式

从实际生效的建筑查起。对照原版 `game/common/` 和相关 Mod 的 `common/`。原版各目录有同名 `.md` 说明字段。

| 要确认的事 | 查找位置 |
| --- | --- |
| 建筑挂了哪些生产方式组（PMG） | `buildings/` 的 `production_method_groups` |
| 组内有哪些互斥的生产方式（PM） | `production_method_groups/` 的 `production_methods` |
| 能否切换、投入产出如何改变 | `production_methods/` 的解锁条件和各类修正 |

例子可看三个目录的 `01_industry.txt`。食品厂的 `pmg_canning` 中，`pm_cannery` 和 `pm_cannery_fish` 分别用肉和鱼。列表靠后不代表更先进。

比较切换前后的净变化时，分清 `workforce_scaled`（按用工量）、`level_scaled`（按等级）和 `unscaled`（固定值）。负投入可能抵消其他生产方式的消耗。若有多个自动管理 Mod，查它们是否在反复切换同一建筑的同一组。
