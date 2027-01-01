# 墨然回首 · 通用改键 0.1.15

[下载通用插件](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.14/mortis-pe-config-0.1.15.xipk) · [校验文件](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.14/SHA256SUMS.txt)

通用改键 0.1.15 支持墨然新旧两代、归鹤、回音和循道，沿用 `io.mortis.ziranma.peconfig`。插件可选，基本输入和 `mpetone` 均由方案自身处理。 已安装旧版时先备份设置，再选择更新。手动登记只处理明确启用的受支持入口，不改键盘布局；状态不明或冲突时跳过。

1. 先导入需要的标准方案 ZIP 并部署，重启输入法后选择「墨然码 PE 0.1.14 正式版」或其他方案的「标准26键」入口。支持墨然、归鹤、回音、循道四套 CyIME 双拼。全复码的 CJIME 入口不在此插件范围内。
2. 原操作不变：选功能、新键、生成改键码，在空白便签中文空码逐键输入，看到确认再按 y，n 取消，退格退出。mpeadou 将锁定改为 %，mpeaaal 清除当前方案的改键。各方案记录独立。
3. 数字补调：逐键打 mpetone；若显示启用，按 y 再退格，试 bu3。若显示恢复，已在数字补调模式，按 n 即可。普通中文候选时不要盲按 y。检查是否选中标准入口、是否仍是旧版同名包、是否已重新部署。
4. 「检查四套双拼入口（含墨然两代）」只反映登记和启用状态，不是当前方案或引擎版本检测；不能查询时手动核对。「登记已启用双拼入口的按键」仅用于大写或标点未送达，不改变小写命令识别。安装不自动改键或写个人目录。

## 本地构建

执行 `python -B build.py`。将三个双拼分支分别放到主仓库同级的 `PE-小鹤双拼`、`PE-拼音加加`、`PE-首道双拼` 目录，先构建四套方案，再执行 `python -B verify_all.py "CyIME APK 路径"`。
