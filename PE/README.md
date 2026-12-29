# 墨然回首 · PE

**[下载 CJIME 导入包 · PE 0.1.0](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.0/mortis-ziranma-huishou-PE-0.1.0.zip)**　·　[仓库内备用下载](./墨然码-PE-0.1.0.zip?raw=true)　·　[手机使用说明](./package/mortis_pe_docs/手机使用说明.md)

墨然码的 Android 中文 26 键版。先打整词声母，再按字序补韵母和声调。例如 `jsj` → `jsjiri` → `jsjiri996`，逐步缩小「计算机」的候选范围。看到目标就可以选，不必打完。

## 导入 CJ 输入法

在 [CJIME](https://github.com/onlyjco/CJIME) 中确认雾凇拼音可用。下载上面的 ZIP 原包，不要解压或下载整个仓库。进入 **设置 → 扩展 → 方案 → 导入**，选择 ZIP，部署后启用「墨然回首·PE」。更新早期试用包请先备份个人数据，替换同名方案后切出再切回。PE 独立编号，从 0.1.0 起，不按 PC 版本号判断新旧。

## 用数字行试打

- **`1–5` 选当前页候选**。先打 `bu`，再点主键盘数字行的 `2`，应上屏第二候选（初始排序为「补上」）。不使用独立数字面板。
- **`6 7 8 9 0` 补一、二、三、四、轻声**，也可用 `Q W E R T` 或 `' ; / . ,`。CJIME V2.8 请单点 Shift 后松开再点字母。
- **`L` 锁字或分段**。打 `rgvnLfsigL`，点「人工」，再点「智能」。最后一段才上屏，退格可以撤回。

## 词库与兼容性

PE 保留回首顶屏、普通自然码、分段造词和本地调频。精简词表随包提供，更多候选来自宿主雾凇词典和自定义短语。方案引用宿主造句与模型配置，不另打包模型。已用提供的 APK 词库做 Rime 隔离测试，并模拟 V2.8 数字分发；Android 真机和专用模型重排仍需实际验证。

## 独立构建

在本目录执行 `python build.py`，仅使用本目录下的 `package/`，不需要 PC 工程。测试可在装有兼容 Rime 的 Windows 环境运行 `python test.py <CJIME的APK路径>`，可用环境变量 `RIME_DLL` 指定引擎。词表来源及许可见[来源说明](./package/mortis_pe_docs/SOURCES.md)。
