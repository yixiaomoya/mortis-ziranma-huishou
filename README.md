# 全复码 · PE 0.1.2

[下载 CJIME 导入包](./全复码-PE-0.1.2.zip?raw=true) · [手机使用说明](./package/mortis_quanfu_pe_docs/手机使用说明.md) · [词表与许可](./package/mortis_quanfu_pe_docs/SOURCES.md) · [Windows 版](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pc) · [主项目](https://github.com/yixiaomoya/mortis-ziranma-huishou)

基于全复码 PC 0.1.1 的变长全拼回首，沿用墨然码 PE 0.1.3 的 Android 26 键布局、数字路由和打包方式。面向 CJIME V2.8。四个入口均为 `external`，主入口 `mortis_quanfu_pe`，另有 `_plain`、`_digits`、`_digits_plain`。只有主入口和 `_digits` 使用包内提示。个人记录独立于 PC 和其他 PE；宿主扩词依赖 CJIME 雾凇拼音，不另附词库或模型。

确认雾凇拼音可用，在 CJIME 设置 → 扩展 → 方案 → 导入中选择原包，部署后启用「全复码·PE」。试打 `qfm` 或 `qfmLuanLuLa`。组码中大写 `L` 锁字及分韵，`F` 分段，`1–5` 选号，`67890` 或 `QWERT` 补调。切换到「全复码·PE·无注释」恢复宿主键盘。

## 0.1.2：回首与普通全拼分开

默认回首模式每字只取一个首字母。`ma` 是两个字，单字 ma 打 `mLa`。即使未命中也不会把简拼切成普通全拼。只有主动切换「普通全拼」后才可直接打 `quanfuma`，并使用宿主全拼自定义短语。

## 0.1.1：分段后继续补韵

未收录的整词可以继续逐字补韵，不再因只剩前段候选而误显示「分段 1/4」。例：「安德里安」打 `adlaLanLeLiLan` 或 `adlaLnLeLiLn`，再按需补 `6786`（1231 调）。也可打 `adlaLanLeLiF`，点选「安德里」，输入 `an` 或 `Ln`，按 `6` 后点「安」。已选部分会保留，退格可逐步撤销补调、字母、分韵和选择。词频可能影响排序，请按文字选词。

## 独立构建与验证

分支 `quanfu-pe`。在本目录使用 Python 3.10+ 执行 `python build.py`，只打包 `package/` 中的白名单文件。版本以主方案为准，与 PC 独立。更新时同步 Lua 和手机说明首行并保留历史包。

Windows 隔离测试需 PyYAML、实际 CJIME APK 和带 librime-lua 的 `rime.dll`，可设置 `RIME_DLL`。执行 `python test.py "实际的CJIME安装包路径"`，在临时目录编译成品、模拟数字路由和测试四入口，包括点选分段、隐私模式和词频共享。不读取个人 Rime 目录。

发布前仍需 Android 实测：全新导入与覆盖、开关注释、数字行、Shift、大写长按、滑动符号恢复、候选触摸、重启后词频保持及宿主模型表现。未包含 APK 或个人记录。
