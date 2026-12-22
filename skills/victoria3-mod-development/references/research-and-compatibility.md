# 版本与兼容性

## 升级后查哪里

[Modding Digests](https://github.com/Victoria-3-Modding-Co-op/Modding-Digests) 按版本收录脚本文档和改动。跨版本时查中间版本的变化，再对照目标版本原版文件，尤其是 Mod 整段复制的定义和测试里写死的旧值。

- [迁入 1.15](https://github.com/Victoria-3-Modding-Co-op/Modding-Digests/blob/main/1.15.0/changes_breaking.md) 时，日志条目改用 `outcome`。相关界面查分组的 `illustration` 和进度条样式。地图改动查 `game/map_data/state_regions/` 的州键和省份归属。
- [1.15.3](https://github.com/Victoria-3-Modding-Co-op/Modding-Digests/blob/main/1.15.3/discord.md) 的国家组建规则见 `game/common/country_formation/country_formation.md`。州特质受科技影响的写法可搜 `state_trait_scottish_highlands` 的 `technology_modifier`。

## 到底加载了什么

以目标播放集为准。用户数据下的 `content_load.json` 可查 `enabledMods` 顺序。复盘旧存档或报错时，核对当次配置和 `logs/system.log` 中的版本。Mod 的 `supported_game_version` 只声明兼容范围。

先查相对路径相同的文件，以及 `.metadata/metadata.json` 中的 `game_custom_data.replace_paths`。确定哪些文件仍会加载，再按加载顺序追踪目标键。普通同名定义、`INJECT:`、`REPLACE:` 的处理取决于该类数据的规则。尽量保留上游的其他改动。

## 旧档是否受影响

区分新开局初始化、读档后会再执行的逻辑和存档中已有的状态。若改动持久变量、日志条目或生成 ID 的含义，按项目支持的存档范围决定是否迁移。
