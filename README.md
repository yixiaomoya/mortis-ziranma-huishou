# 全复码 · PC 0.1.1

全复码是[墨然回首](https://github.com/yixiaomoya/mortis-ziranma-huishou)的 Windows 小狼毫全拼分支，独立计版，不需要学习双拼键位或另装词库。按 `F4` 选择「全复码·横排」或「全复码·竖排」。

**[下载全复码 PC 0.1.1](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/quanfu-pc/全复码-PC-0.1.1.zip) · [安装、按键与例词](./package/mortis_quanfu_docs/README.md) · [数据来源](./package/mortis_quanfu_docs/SOURCES.md)**

试打「计算机」：先输入 `jsj`，需要缩小范围时按 `Tab` 回到首字，依次补 `i`、`uan`、`i`，韵母之间也按 `Tab`。看到目标就选，也可以直接打 `jisuanji`。

## 构建与测试

在本目录用 Python 3.10+ 运行 `python build.py`，只打包已冻结的资源。`python test.py` 以临时目录测试 ZIP；用 `python test.py D:\Rime` 可复测已安装的五个文件副本。设置 `RIME_DLL` 指向带 librime-lua 的小狼毫引擎。不要在个人用户目录直接运行测试引擎。

版本独立递增，保留既有包。0.1.1 对照墨然码 PC 0.1.20 增加自动顶屏、普通全拼模式、分段选词、生词组合、固定、合并、拆词记忆和上下文重排。保留所有字数的简拼，不套用双拼码长表。Tab 只负责锁定首字母并分韵；Shift+Tab 单独控制分段。按词输入，不是整句预测引擎。
