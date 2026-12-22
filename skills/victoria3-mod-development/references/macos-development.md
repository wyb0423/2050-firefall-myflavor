# macOS 路径

| 要找的内容 | 默认位置 |
| --- | --- |
| Steam 库 | `~/Library/Application Support/Steam`，其他库见其下的 `steamapps/libraryfolders.vdf` |
| 游戏安装目录 | `<库>/steamapps/common/Victoria 3/`，原版数据在 `game/` |
| 创意工坊 | `<库>/steamapps/workshop/content/529340/<物品 ID>/`，可能与游戏分属不同库 |
| 用户数据 | `~/Documents/Paradox Interactive/Victoria 3/`，可在启动器配置的 `gameDataPath` 核实 |

用户数据下，`mod/` 放本地 Mod，`content_load.json` 记录加载配置，`logs/` 存运行日志。如有导出的脚本文档，查 `docs/`。

移植 Windows 生成器时留意路径大小写、排序、编码和生成 ID。可复用脚本从参数接收路径。
