# 回首码

[下载回首码 PE 0.1.0](./回首码-PE-0.1.0.zip?raw=true) · [手机说明与键位表](./package/mortis_shoudao_pe_docs/手机使用说明.md) · [来源和许可](./package/mortis_shoudao_pe_docs/SOURCES.md)

墨然回首的独立分支 `shoudao-pe`，独立从 0.1.0 计版。基于墨然码 PE 0.1.3，按首道双拼键位先声后韵。「回首码」逐字 `hv es ma`，先敲 `hem`，再补 `vsa`。CJIME Android V2.8 整包导入，启用「回首码」或「回首码·无注释」，两入口均支持主数字行，均与原分支隔离。

## 构建与验证

Python 3.10+ 运行 `python build.py`，仅依赖本分支 package 和标准库。Windows 安装 PyYAML 后运行 `python test.py <CJIME的APK路径>`；可用 RIME_DLL 指定带 Lua 的引擎。测试解压成品到临时目录，不部署到本机。配置及引擎验证不代表 Android 真机效果。
