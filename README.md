# 墨鹤回首 · PE 0.1.0

墨提斯·小鹤双拼·回首，面向 Android CJ 输入法中文 26 键。从墨然回首 PE 0.1.1 分出，使用独立仓库、版本号、词表、方案标识和学习记录。只采用小鹤双拼键位，不含小鹤音形的形码。

确认 CJIME 的雾凇拼音可用，在 **设置 → 扩展 → 方案 → 导入** 中选择[墨鹤码-PE-0.1.0.zip](./墨鹤码-PE-0.1.0.zip)，无需解压。部署后选「墨鹤回首·PE」。使用键盘数字行选词、补调时选同包的「墨鹤回首·PE·数字行」。两入口共用小鹤版学习数据，不要用自然码版的记录覆盖它们。

| 词 | 回首：先声母，后韵母 | 普通小鹤：逐字双拼 |
|---|---|---|
| 还行 | `hx` → `hxdk` | `hdxk` |
| 双拼 | `up` → `uplb` | `ulpb` |
| 小鹤双拼 | `xhup` → `xhupnelb` | `xnheulpb` |

默认回首模式可随时点选候选。遇到歧义，可在声母后按大写 `L` 锁字数。更多操作见[手机使用说明](package/mortis_flypy_pe_docs/手机使用说明.md)。

## 维护与验证

- 独立分支 `flypy-pe`，版本从 `0.1.0` 开始。更新时同步主方案、Lua、使用说明和本页版本，保留旧包。主标识 `mortis_flypy_huishou_pe`，数字行入口追加 `_digits`。
- 在此目录执行 `python build.py`，仅需 Python 标准库和自身 `package/`，按主方案版本生成导入包。数字行入口由脚本生成。
- Windows 下安装 PyYAML 后运行 `python test.py <CJIME的APK路径>`。可通过 `RIME_DLL` 指定带 Lua 的 Rime 引擎。测试在临时目录部署生成的 ZIP，不修改本机输入法。数字分发按 CJIME V2.8 模拟，未做 Android 真机验证。
- [数据来源及许可](package/mortis_flypy_pe_docs/SOURCES.md)。运行时复用宿主雾凇和自定义短语，不附带宿主模型或 APK。
