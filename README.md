# 回音码·PE 0.1.0

**[下载回音码·PE 0.1.0 导入包](./回音码-PE-0.1.0.zip?raw=true)** · [返回墨然码主页](https://github.com/yixiaomoya/mortis-ziranma-huishou)

回音码是基于墨然码 PE 0.1.3 的独立拼音加加双拼方案，适用 CJIME Android V2.8 中文 26 键。确认雾凇拼音可用，在 **设置 → 扩展 → 方案 → 导入** 中选择上面的 ZIP，不要解压或使用 GitHub 的源码压缩包。部署后启用「回音码·PE」，试打 `jsjici` → 计算机、`biug` → 补上、`hxsq` → 还行。普通模式按字打 `jiscji`。两入口均支持数字行，差别只在键位提示。

[手机使用说明与键表](./package/mortis_pyjj_pe_docs/手机使用说明.md) · [来源与许可](./package/mortis_pyjj_pe_docs/SOURCES.md)

## 构建与验证

在本目录执行 `python build.py`（Python 3.10+，标准库），只读取本项目 package 白名单；分支内保留已验证的版本 ZIP。只查 ZIP 可用 PyYAML 运行 `python audit.py`。完整测试请在 Windows 安装 PyYAML，设置 RIME_DLL 指向兼容 librime-lua 的 rime.dll，再执行 `python test.py "CJIME安装包路径.apk"`。在临时目录部署成品，不能代替 Android 真机验证。

初次迁移已完成，构建无需重跑。复核时运行 `python convert.py "原PE冻结表路径" "新输出路径"`，与 package 内同名核心表逐字节比较；不接受用户词库。源码、数据和版本独立，不修改原 PE/PC，独立分支为 `pyjj-pe`。Android 触屏、键帽显示、滑动手势和重启后的数据保持待真机确认。
