# 全复码 · PC 0.1.4

[下载 全复码-PC 0.1.4](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/quanfu-pc-v0.1.4/mortis-quanfu-PC-0.1.4.zip) · [发布记录与校验](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/quanfu-pc-v0.1.4)

## 0.1.4 · 选项记忆、模糊音和辅助码

在 F4 菜单切换「精确音 / 模糊音」「连续补韵 / 韵满转辅」。本端各入口共用 `mortis_quanfu.options.txt`，仅保存本方案开关，不记录输入内容。升级前一并备份。中文/西文和宿主隐身仍归宿主管理。

- **连续首字母**：回首每字一键，首字母为 `abcdefghjklmnopqrstwxyz`（i、u、v 不作首字母）。没有整词或超过 16 字时，按长到短列出能匹配的前段。可一直追加、逐键退格，不按长度上屏，不改猜全拼。例：`qfmjsj` 若无整词，点「全复码」、按对应数字或在它高亮时按空格，只上屏「全复码」，留下 `jsj` 继续选「计算机」或追加。已用 `⇥` 锁字或 `Shift+Tab` 分段则按原规则保留前段，最后一起上屏。16 字仅限单条词表记录、整词拼接及造词，不限制首字母串长度。
- **同一字混补**：锁字和分段都能先补韵、先补调或先补辅助码。例如 `jsj⇥iYUR` 与 `jsj⇥YURi` 都给「计」补 i、四声和 YU。声调仍从第一未选且未补调的位置依次补，韵母与形码跟随当前补韵位；退格按实际顺序撤销。
- 模糊音默认关。开启后，默认支持 z/zh、c/ch、s/sh、n/l；全拼按音节匹配，回首不改首字母数，分段不改已选文字。试 `lh⇥i:re:⇥ao` 找「你好」；同档同学习次数时，模糊候选按词频的 95% 参与排序，等权精确优先，高频近音不再排在全部精确词之后。⇥ 表示 Tab。
- 锁字或分段后，按半角 `:` 进入或退出当前位辅助码，例 `jsj⇥i:yu:⇥uan:vc:⇥i:mj:` 找「计算机」。也可直接用未保留的大写字母，如 `jsj⇥YU`。QWERT 仍补调，遇到保留键用冒号和小写。退格逐键撤销。分段试 `rgzl` → Shift+Tab → `en:pd:⇥ong:hh:` 选「人工」→ `i:ov:⇥eng:sb:` 选「智能」（需 n/l）。
- 「韵满转辅」保留可继续输入的韵母；已构成音节且下一键不能延长韵母时，转为辅助码而非顶屏。分韵或选段后重新定位。不确定时用冒号。普通全拼分段后默认筛未选首字。
- 用随包的「全复码配置.html」选择目标并下载设置，或手写配置。将 `mortis_quanfu.settings.txt` 放在方案旁，UTF-8 每行如 `aux 计 yj`，同字可多行，按前缀匹配，个人码按字覆盖内置自然码表。`second_aux 1` 设转辅默认值。`fuzzy z_zh c_ch s_sh n_l f_h r_l an_ang en_eng in_ing ian_iang uan_uang` 可只列所需组别，有配置时首次默认开启；已记忆开关优先。重新部署后生效。

全复码是[墨然回首](https://github.com/yixiaomoya/mortis-ziranma-huishou)的 Windows 小狼毫全拼分支，独立计版，不需要学习双拼键位或另装词库。按 `F4` 选择「全复码·横排」或「全复码·竖排」。

**[全复码 PC 0.1.4 安装包](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/quanfu-pc-v0.1.4/mortis-quanfu-PC-0.1.4.zip) · [安装、按键与例词](./package/mortis_quanfu_docs/README.md) · [数据来源](./package/mortis_quanfu_docs/SOURCES.md) · [Android 版](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pe)**

0.1.3：回首模式只按整词首字母查词，不会把 `ma` 当单字拼音，也不会在无候选时自动拆成全拼音节。要直接输入拼音，请按 `Ctrl+\` 切到普通全拼，再按一次切回。

0.1.2：生词逐字补韵时持续显示进度。回首分段后仍可用小写字母和 Tab 补未选字的韵母，例如「安德里安」可打 `adla⇥an⇥e⇥i⇥an`（⇥ 表示 Tab）。

试打「计算机」：先输入 `jsj`，需要缩小范围时按 `Tab` 回到首字，依次补 `i`、`uan`、`i`，韵母之间也按 `Tab`。看到目标就选。仅在普通全拼模式下直接打 `jisuanji`。

## 构建与测试

在本目录用 Python 3.10+ 运行 `python build.py`，只打包已冻结的资源。`python test.py` 以临时目录测试 ZIP；用 `python test.py D:\Rime` 可复测已安装的五个文件副本。设置 `RIME_DLL` 指向带 librime-lua 的小狼毫引擎。不要在个人用户目录直接运行测试引擎。

版本独立递增，保留既有包。0.1.1 对照墨然码 PC 0.1.20 增加自动顶屏、普通全拼模式、分段选词、生词组合、固定、合并、拆词记忆和上下文重排。保留所有字数的简拼，不套用双拼码长表。Tab 只负责锁定首字母并分韵；Shift+Tab 单独控制分段。按词输入，不是整句预测引擎。
