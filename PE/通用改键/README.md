# 墨然回首 · 通用改键 0.1.16 正式版

[下载通用插件](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.15/mortis-pe-config-0.1.16.xipk) · [校验文件](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.15/SHA256SUMS.txt)

原版 CyIME 1.16.14。先备份设置，导入并部署对应的正式版方案：归鹤 0.1.13、墨然 gen2 0.1.15、回音 0.1.8、循道 0.1.9。插件 ID `io.mortis.ziranma.peconfig` 不变，已有插件选更新。插件不替换方案。旧墨然入口仍可检查和登记，不代表支持新指令。

中文空码逐键输入 `mpeinfo` 核对实际运行的 Lua 版本，按 `n` 或退格退出。`mpeview` 查看绑定，`mpekalu` 查轻声，`mpekaku` 查四声；`a/d` 换项、`w/s` 选键、`x` 申请解绑，核对后 `y` 确认或 `n` 取消。若出现普通中文候选，勿确认，请核对方案并重新部署、重启 CyIME。`mpepure` 临时切换简拼优先，长期使用请在方案菜单选择。

按钮仅生成代码，设置页显示草稿。选功能和新键，生成后在目标方案中文空码逐键输入，不粘贴；核对提示后按 `y`，退格退出。数字补调用 `mpetone`。普通模式逗号、句号默认属轻声、四声，先解绑再改。恢复此项撤销本项覆盖，全部还原只针对当前方案。检查入口不检测当前版本；仅在大写或符号未送达时手动登记。无需安装单方案增强插件。
