# 墨然回首

墨然回首是一组基于 Rime 的双拼和全拼输入方案：**先打整词的声母或首字母，再按字序补韵，看到目标词就选。**

**试打「计算机」**（自然码键位）：先打 `jsj`，没看到就接着打 `iri`，得到 `jsjiri`。仍有重码时，电脑或手机「数字行」入口可按 `9` 给「计」补四声。

**[图文教程：墨然回首使用手册（PDF）](docs/墨然回首·使用手册.pdf)**

## 下载与安装

**Android** 用 [CJ 输入法](https://github.com/onlyjco/CJIME)（CJIME V2.8，中文 26 键），**Windows** 用小狼毫。两端都可以选双拼或全拼回首，各方案独立计版。

| 平台与键位 | 下载 ZIP | 安装与使用 |
|---|---|---|
| Android · 自然码 | [墨然码 PE 0.1.2](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.2/mortis-ziranma-huishou-PE-0.1.2.zip) | [手机说明](PE/package/mortis_pe_docs/手机使用说明.md) |
| Android · 小鹤双拼 | [归鹤码 PE 0.1.3](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/flypy-pe/归鹤码-PE-0.1.3.zip) | [手机说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/flypy-pe/package/mortis_flypy_pe_docs/手机使用说明.md) |
| Android · 拼音加加 | [回音码 PE 0.1.0](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/pyjj-pe/回音码-PE-0.1.0.zip) | [手机说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pyjj-pe/package/mortis_pyjj_pe_docs/手机使用说明.md) |
| Android · 全拼回首 | [全复码 PE 0.1.2](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/quanfu-pe/全复码-PE-0.1.2.zip) | [分支主页](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pe) · [手机说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/quanfu-pe/package/mortis_quanfu_pe_docs/手机使用说明.md) |
| Windows · 自然码 | [墨然码 PC 0.1.20](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/v0.1.20/mortis-ziranma-huishou-0.1.20.zip) | [安装](#windows-安装) · [升级](package/README.md#安装或从旧版升级) |
| Windows · 全拼回首 | [全复码 PC 0.1.3](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/quanfu-pc/全复码-PC-0.1.3.zip) | [分支主页](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pc) · [安装与按键](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/quanfu-pc/package/mortis_quanfu_docs/README.md) |

- **手机不用解压。** 先确认 CJ 的雾凇拼音可用，在 **设置 → 扩展 → 方案 → 导入** 选择上表的 ZIP，部署后启用对应方案。不要下载 GitHub 的源码压缩包。
- **电脑先备份，再解压。** 按所选方案的安装说明复制五个文件、补齐方案列表，重新部署后按 `F4` 选择横排或竖排。
- **习惯全拼？** [全复码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pc)电脑端用 `Tab` 分韵，手机端用大写 `L` 分韵、`F` 分段；两端都保持独立版本和个人数据。回首模式先打首字母，直接全拼须主动切换普通全拼。

[手机入口怎么选](#手机入口怎么选) · [Windows 安装](#windows-安装) · [电脑常用键](#电脑常用键) · [选词与造词](#选词与造词) · [个人数据](#个人数据) · [构建与版本记录](#构建与版本记录)

## 手机入口怎么选

| 方案主页 | 日常输入 | 用主键盘数字行选号、补调 |
|---|---|---|
| [墨然码](PE/README.md) | 墨然回首·PE | 切到「墨然回首·PE·数字行」 |
| [归鹤码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/flypy-pe) | 归鹤码·PE | 默认入口即可，旧数字行入口仍保留 |
| [回音码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/pyjj-pe) | 回音码·PE | 默认入口即可 |
| [全复码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pe) | 全复码·PE | 默认入口即可，旧数字行入口仍保留 |

组码时用主键盘数字行的 `1`～`5` 选当前页候选，`6 7 8 9 0` 依次补一、二、三、四、轻声。**不要切到独立数字面板。** 也可点选候选，或单点 `Shift` 后松开，再点 `Q W E R T` 中的一个补调。双拼方案用 `L` 锁字或分段；全复码用 `L` 锁字和分韵、`F` 分段。

<details>
<summary>想看韵母提示、恢复滑动符号，或升级旧包？</summary>

- 有注释的入口用随包键盘显示韵母，占用的滑动位不再输入原符号。要用 CJ 原键盘，在方案切换器里选对应的「无注释」入口。切换前先完成当前输入。
- 同一方案的入口共用学习记录，不同方案之间不共用。升级前备份个人数据，整包替换，重新部署后切出再切回，不要单独导入键盘文件。
- 键帽显示、滑动和大写送键可能受皮肤或自定义绑定影响。Rime 隔离测试和按键分发模拟不能代替 Android 真机验证，触屏效果待真机确认。

</details>

<a name="安装"></a>

## Windows 安装

以下步骤和键位以 **Windows 小狼毫 · 墨然码 PC 0.1.20** 为准。小狼毫需支持 `librime-lua` 和 `@*` 模块加载；不需要 Python，也不用另装自然码或冰雪拼音。

1. 打开小狼毫的用户文件夹，**先备份原配置和个人数据**。从旧标识升级时，先看[迁移步骤](package/README.md#安装或从旧版升级)。
2. 解压 PC 安装包，按原目录结构复制两个方案、词表、Lua 程序和图标（展开下方清单查看路径）。缺少子目录时新建，不要覆盖整个文件夹。
3. 在 `default.custom.yaml` 的 `schema_list` 中补齐 `mortis_ziranma_huishou` 和 `mortis_ziranma_huishou_vertical`，保留已有方案。[查看配置示例](package/README.md#安装或从旧版升级)
4. 重新部署，按 `F4` 选横排或竖排；找不到另一项就按 `PageDown`。以后[切换布局](package/layouts/README.md)不必再部署，两种布局共用个人数据。

<details>
<summary>五个文件分别放在哪里？</summary>

下列链接指向仓库的 [package 目录](package/)，安装时使用下载包中的文件即可。

- 用户文件夹根目录：
  - [mortis_ziranma_huishou.schema.yaml](package/mortis_ziranma_huishou.schema.yaml)
  - [mortis_ziranma_huishou_vertical.schema.yaml](package/mortis_ziranma_huishou_vertical.schema.yaml)
  - [mortis_ziranma_huishou.lex](package/mortis_ziranma_huishou.lex)
- `lua/` 子目录：[mortis_ziranma_huishou.lua](package/lua/mortis_ziranma_huishou.lua)
- `icons/` 子目录：[mortis_mo.ico](package/icons/mortis_mo.ico)

</details>

## 电脑常用键

先试 `hx` → `hxly`（还行）、`bu` → `buuh`（补上）。箭头前后是同一次输入的不同阶段，**只需追加字母，不要打空格**。目标词不一定排第一。

| 想做什么 | 按键 |
|---|---|
| 确认高亮项 / 选当前页第几项 | 空格 / `1`～`5` |
| 移动高亮 / 上一页、下一页 | 方向键 / `-`、`=` 或 `PageUp`、`PageDown` |
| 只取高亮词的首字、尾字 | `[`、`]`（如「计算机」取「计」或「机」） |
| 锁定字数、进入或退出分段 | `Tab` 或大写 `L`；未锁字的回首全码用 `Shift + Tab` 分段 |
| 撤销上一步 / 取消整次输入 | `Backspace` / `Esc` |
| 切换回首与普通自然码双拼 | 中文状态按 `Ctrl + \`（反斜杠） |
| 固定或取消固定当前编码的首选 | 回首模式下，移到目标候选，上屏前按 `Ctrl + ;` |
| 合并刚确认的两个片段造词 | 空码时立即按 `Ctrl + J` |
| 换布局、改为手动确认、暂停学习 | `F4` |

**补调按原字序，每次一个字，可混用三套键。** 例如「计算机」的调值是 441，实际按 `jsjiri996`、`jsjiriRRQ` 或 `jsjiri..'`，不是打 `441`。

| 按键 | 一声 | 二声 | 三声 | 四声 | 轻声 |
|---|---|---|---|---|---|
| 数字 | `6` | `7` | `8` | `9` | `0` |
| 大写 | `Q` | `W` | `E` | `R` | `T` |
| 标点 | `'` | `;` | `/` | `.` | `,` |

## 选词与造词

**重码多，先补韵。** 回首模式默认开启，先打全词声母，再从第一个字依次补韵。比如「计算机」的逐字自然码是 `ji sr ji`，回首输入依次为 `jsj` → `jsji` → `jsjir` → `jsjiri`。想按字打就切到普通双拼，输入 `jisrji`，也可省去末字韵母打 `jisrj`。

**怕中途上屏，先锁字。** 打「人工智能」时，输入 `rgvn`，按 `L` 锁四字，再补 `fsig`。若要分开选，再按 `L` 跳过整词，选「人工」，按 `.` 给「智」补四声，再选「智能」。选完最后一段就上屏，不用再按空格。

**词库里没有，分段造词。** 看到标「组」的临时组合可以直接选。没有合适的组合，试打 `mrmLojaL`，翻页依次选「墨」「然」「码」。开启学习后，下次打 `mrm` 就能查找「墨然码」。也可在同一输入框连续确认两段，再用 `Ctrl + J` 合并，最长 16 字，不重复上屏。

<details>
<summary>两种模式怎么选？自然码键位与更多例词</summary>

自然码用 `v`、`i`、`u` 对应 zh、ch、sh；`k`、`r`、`s`、`g` 对应 ao、uan、ong、eng。零声母如 `ai`、`an`、`ou`、`er` 原位输入。

| 目标 | 回首简拼 | 回首全码 | 普通双拼 |
|---|---|---|---|
| 好了 | `hl` | `hlke` | `hkle` |
| 中国 | `vg` | `vgso` | `vsgo` |
| 中国人 | `vgr` | `vgrsof` | `vsgorf` |
| 你好吗 | `nhm` | `nhmika` | `nihkma` |
| 自然码 | `zrm` | `zrmija` | `zirjma` |
| 输入法 | `urf` | `urfuua` | `uurufa` |
| 人工智能 | `rgvn` | `rgvnfsig` | `rfgsving` |

普通双拼逐字输入，前面的字要打全，只有末字可省韵，不自动顶屏。两种模式都能补调、分段、调频和造词，共用个人词频与自造词。只有回首模式能固定候选，固定项显示 `★`。

在同一个小狼毫服务里，`Ctrl + \` 或 `F4` 切换模式会同步到所有使用墨然回首的窗口。已输入的编码保留，候选重新计算。重启服务或重新部署后默认回到回首模式。

</details>

<details>
<summary>什么时候会自动上屏？怎样输入长词、补调和撤销分段？</summary>

- **连续输入**：第三个小写字母不会提前提交前两键。多字词补齐韵母后，继续输入通常会提交前词并留下新声母，如 `hlked` 上屏「好了」并留下 `d`。如果能继续拼成长词，可能延迟提交，如 `adio` 再打 `ie` 得到「奥迪车」。未锁字且自动顶屏时，补调后再打小写字母会提交当前候选。
- **手动分词**：有歧义时按空格确认，或按 `Shift` 加下一声母强制顶屏（保留键 `Q W E R T L` 除外）。不想自动提交，可用 `F4` 选「手动确认」。
- **长词**：回首模式默认不预选五、六字词。打完声母后用 `Tab` 或 `L` 锁定 2～16 字，锁定后不自动顶屏，只剩声母时按退格解锁。也可以切到普通双拼。
- **补调**：未锁字、未分段的回首输入一旦补调，字数按字母数除以二向上取整。`jsjir` 可直接补 `996` 限定三字；只打 `jsj` 就补调会限定两字。锁字后可先补调再补韵，如 `rgvnLWQRWfsig`。
- **分段**：普通双拼或已锁字的回首按 `Tab` 或 `L` 跳过整词，再按一次退出。分段支持 2～16 个有单字候选的音节，优先列出较长的开头词，再列单字。选完一段后余码自动重组，补调从尚未选定、尚未补调的位置开始。退格按操作顺序撤销一个调或一整段，取消未完成的输入不会学习。

</details>

<details>
<summary>同一串编码为什么有不同的首选？</summary>

- 回首模式下，个人固定项最优先，其次优先匹配回首词，普通自然码只作备选。比如 `hlke` 优先出「好了」而不是「海客」，要打「海客」用 `hkle`。输入 1～6 个字母且未锁字、未补调时，依次优先显示 1、2、3、2、3、3 字候选。
- 同类候选会参考基础词频和个人使用次数。造过「墨然码」，再打 `mrhuojvb` 按 `Shift + Tab` 分段，可先选「墨然」，再选「回首」。这项拆词记忆不会把词头另存为独立词，暂停学习时不提供提示。
- 上下文重排只参考刚确认的一个两字或三字词。例如确认「人工」后再打 `vnig`，「智能」可能排到「只能」前。只调整前五项中符合条件的候选，不改变固定项；超过 15 秒失效。可用 `F4` 切到「原始排序」。

</details>

## 个人数据

墨然码 PC 的匹配、排序和学习都在本机完成，不读取应用正文，不自动同步。`F4` 选择「暂停学习」会保留旧记录，不再新增使用次数、固定项或自造词。

**个人数据是明文，分享配置前请移除。** 迁移或重置时先退出前端并备份，不支持多进程同时写入或断电保护。见[文件名及操作步骤](package/README.md#个性化和数据)。

## 构建与版本记录

[桌面使用手册与历版变化](package/README.md) · [手机独立构建](PE/README.md#独立构建) · [发布记录](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases)

<details>
<summary>桌面词库、理论码长与适用范围</summary>

PC 0.1.20 词表按文字去重后有 11,729 个单字、337,292 个多字词。词条以 jieba 0.42.1 为基础，补充 GB 2312 汉字、常用词和口语词，用 pypinyin 0.55.0 标音并做部分校正。多音字、轻声、专名和低频词仍可能标错。

按 n 字词计算，回首简拼需 `n` 键，普通双拼末字省韵需 `2n−1` 键，完整双拼需 `2n` 键，完整带调需 `3n` 键。这只统计编码，不含选词、翻页、锁字和分段。简拼命中时字母键数减半，不代表实际打字速度翻倍。

方案以词和分段输入为主，不做整句预测。同音同调仍需选词，自动组合可能找不到生词，自动顶屏也可能误判边界。桌面主要验证环境是 Windows x64，不代表所有 Rime 前端均已验证。

</details>

<details>
<summary>从源码生成桌面词表与安装包</summary>

使用 Python 3.10 或更高版本，在干净的项目副本根目录执行：

```sh
python -m pip install --target deps jieba==0.42.1 pypinyin==0.55.0
python build.py
```

[build.py](build.py) 直接读取 `deps/jieba/dict.txt`，重写 `package/` 中的词表，并按桌面方案版本在根目录生成 `墨然码-PC-x.y.z.zip`。同名压缩包会被覆盖，请先留存历史包。竖排入口由横排主方案自动生成；仅更新布局可运行 `python build_layout.py`，无需重建词库。

[audit.py](audit.py) 需要 `lupa==2.6`（Lua 5.4）；[test.py](test.py) 需要匹配 Python 架构且带 Lua 插件的 librime，可通过 `RIME_DLL` 指定库路径。请在无个人数据的副本中运行，不要提交个人词频、固定项、自造词、测试目录或本机运行库。

</details>

## 方案与数据致谢

墨然码全称「墨提斯·自然码·回首」（Mortis·自然码·回首），也称「墨然回首」，借「蓦然回首」的谐音点出回到首字补韵的输入顺序。

- **自然码键位**：采用周志农的自然码双拼布局，键位规则参照佛振（Gong Chen）的 [Rime 自然碼雙拼](https://github.com/rime/rime-double-pinyin/blob/master/double_pinyin.schema.yaml)。
- **设计参考**：谭淞宸的[冰雪四拼](https://input.tansongchen.com/snow4/basic)与[冰雪三拼](https://input.tansongchen.com/snow3/basic)。早期试验过首选后置，现版不再主动后置；没有打包冰雪词库。
- **词表与标音**：[jieba](https://github.com/fxsjy/jieba) 提供词条、频次与词性；[pypinyin](https://github.com/mozillazg/python-pinyin) 提供读音。补充 GB 2312 汉字、常用词与读音校正后生成词表和统计数据。
- **运行环境**：[librime](https://github.com/rime/librime)、[librime-lua](https://github.com/hchunhui/librime-lua) 和 Rime [默认配置](https://github.com/rime/rime-prelude)。

## 许可证

Copyright © 2026 逸筱墨 · QQ：2968562011。自有代码和文档采用 [MIT 许可证](LICENSE)。分发副本或实质性部分时，请保留版权声明和许可声明。第三方代码、配置和数据仍适用各自的许可，见[来源说明及第三方许可](package/SOURCES.md)。

[返回下载与安装](#下载与安装)
