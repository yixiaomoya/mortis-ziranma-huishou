# 全复码 · PE 0.1.3

[下载 全复码-PE 0.1.3](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/quanfu-pe-v0.1.3/mortis-quanfu-PE-0.1.3.zip) · [发布记录与校验](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/quanfu-pe-v0.1.3)

## 0.1.3 · 选项记忆、模糊音和辅助码

在宿主方案开关切换「精确音 / 模糊音」「连续补韵 / 韵满转辅」。本端各入口共用 `mortis_quanfu_pe.options.txt`，仅保存本方案开关，不记录输入内容。升级前一并备份。中文/西文和宿主隐身仍归宿主管理。

- **连续首字母**：回首每字一键，首字母为 `abcdefghjklmnopqrstwxyz`（i、u、v 不作首字母）。没有整词或超过 16 字时，按长到短列出能匹配的前段。可一直追加、逐键退格，不按长度上屏，不改猜全拼。例：`qfmjsj` 若无整词，点「全复码」、按对应数字或在它高亮时按空格，只上屏「全复码」，留下 `jsj` 继续选「计算机」或追加。已用 `L` 锁字或 `F` 分段则按原规则保留前段，最后一起上屏。16 字仅限单条词表记录、整词拼接及造词，不限制首字母串长度。
- **同一字混补**：锁字和分段都能先补韵、先补调或先补辅助码。例如 `jsjLiYuR` 与 `jsjLYuRi` 都给「计」补 i、四声和 YU。声调仍从第一未选且未补调的位置依次补，韵母与形码跟随当前补韵位；退格按实际顺序撤销。手机可只点一次 Shift 输入形码首字母，后续小写能接成该字形码时继续补形，如 `jsjLiYuRLuanVcRLiMjQ`。遇保留键或有歧义时用 `:yu:` 明确界限。
- 模糊音默认关。开启后，默认支持 z/zh、c/ch、s/sh、n/l；全拼按音节匹配，回首不改首字母数，分段不改已选文字。试 `lhLi:re:Lao` 找「你好」；同档同学习次数时，模糊候选按词频的 95% 参与排序，等权精确优先，高频近音不再排在全部精确词之后。
- 锁字或分段后，按半角 `:` 进入或退出当前位辅助码，例 `jsjLi:yu:Luan:vc:Li:mj:` 找「计算机」。也可直接用未保留的大写字母，如 `jsjLYU`。QWERT 仍补调，L/F 仍分韵、分段，遇到保留键用冒号和小写。退格逐键撤销。分段试 `rgzl` → F → `en:pd:Long:hh:` 选「人工」→ `i:ov:Leng:sb:` 选「智能」（需 n/l）。
- 「韵满转辅」保留可继续输入的韵母；已构成音节且下一键不能延长韵母时，转为辅助码而非顶屏。分韵或选段后重新定位。不确定时用冒号。普通全拼分段后默认筛未选首字。
- 用随包的「全复码配置.html」选择目标并下载设置，或手写配置。将 `mortis_quanfu_pe.settings.txt` 放在方案旁，UTF-8 每行如 `aux 计 yj`，同字可多行，按前缀匹配，个人码按字覆盖内置自然码表。`second_aux 1` 设转辅默认值。`fuzzy z_zh c_ch s_sh n_l f_h r_l an_ang en_eng in_ing ian_iang uan_uang` 可只列所需组别，有配置时首次默认开启；已记忆开关优先。重新部署后生效。

[下载 CJIME 导入包](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/quanfu-pe-v0.1.3/mortis-quanfu-PE-0.1.3.zip) · [手机使用说明](./package/mortis_quanfu_pe_docs/手机使用说明.md) · [词表与许可](./package/mortis_quanfu_pe_docs/SOURCES.md) · [Windows 版](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pc) · [主项目](https://github.com/yixiaomoya/mortis-ziranma-huishou)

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
