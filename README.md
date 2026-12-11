# 万族之灾

在酒馆的状态栏打开「设置」，「热更新」位于主题上方。「检查更新」会显示可用版本，「更新」会下载并校验发布文件，然后合并到当前角色卡和绑定的世界书。进度到 100% 后刷新酒馆，即可继续原聊天。

首次使用可以直接导入[角色卡 PNG](install/万族之灾.png)。已经在玩旧卡的玩家可以在酒馆助手的「角色脚本」中导入[旧卡热更新接入](install/旧卡热更新接入.json)，启用并刷新后，在原卡设置中更新一次。

此版本移除了配置小助手。更新会保留聊天、楼层变量、头像、个人添加的脚本与正则，以及世界书里的私人条目和启停设置。作者和玩家同时改过同一个世界书字段时，保留玩家的修改。

## 发布下一版

1. 在新版角色卡中同步修改 `data.character_version`、`data.extensions.gaowu_release.version` 和状态栏脚本里的 `WZ_RELEASE_VERSION`。两个受管理 ID 数组对应本次发布的角色脚本与正则。将新版 PNG 放入 `install/万族之灾.png`。
2. 从同一份卡生成更新文件，例如 `python tools/build_release.py 新版卡.json 1.0.1 --note "写本次更新内容"`。`baselines/legacy.json` 保存首次接入用的原卡基线，后续版本沿用。
3. 提交变更后执行 `git tag gaowu-v1.0.1` 和 `git push --atomic origin main refs/tags/gaowu-v1.0.1`。每版使用新标签。`main/channels.json` 指向发布清单，客户端按标签读取清单、脚本、正则、开场资料和世界书分片，并逐项核对 SHA-256。
