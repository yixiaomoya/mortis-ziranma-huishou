# 墨然回首 · 来源与致谢

适用于墨然码 **PC 0.1.26、PE 0.1.10** 及可选的「墨然码 · 按键与配置」插件 **0.1.9**。这里区分本项目实现、随包数据、设计参考与宿主资源。分支中的其他输入方案请以各自的来源清单为准。

## 项目与回首输入

**项目作者及自有代码、文档版权署名：逸筱墨。** 主仓库 [yixiaomoya/mortis-ziranma-huishou](https://github.com/yixiaomoya/mortis-ziranma-huishou) 的[早期公开版本](https://github.com/yixiaomoya/mortis-ziranma-huishou/commit/ab002262f243308a9468b6993b9f720104bc0ee2)、[PC 0.1.20](https://github.com/yixiaomoya/mortis-ziranma-huishou/commit/df96740ed01bf58b2ebe6d75b48ade04a26b4d77)、[PE 独立拆分](https://github.com/yixiaomoya/mortis-ziranma-huishou/commit/b6521cb0373ecccd4c025e7704727353f5461f86)和[历史首页](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/2f5f5fdf2dc6486a4546a61ddfee20cc7e8d00ac/README.md)记录了实现、发布及文档整理，提交署名包括逸筱墨和 yixiaomoya。感谢提供试打、宿主兼容资料、顶功边界、乱序补码、定位退格和原码上屏和方向键占用反馈的使用者。

「墨提斯·自然码·回首」的**回首**指先输整词声母，再回到首字补韵。把逐字双拼 `ji sr ji` 拆成 `jsj` 与 `iri`，见 [PC 生成脚本](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/build.py) 中的 `d[::2] + d[1::2]`。当前 [PC Lua](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/lua/mortis_ziranma_huishou.lua) 与 [PE Lua](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/PE/package/lua/mortis_ziranma_huishou_pe.lua) 负责定位、补码、分段、学习、顶功与退格。这里说明的是本项目的实现和演变，不据此主张「先声后韵」、顶功或其他通用输入方法的首创权。

- **自然码双拼 · 周志农**：[自然码资料](https://github.com/docrealm/docs-ziranma)。采用声韵键位和零声母规则，不含自然码软件、原词库或原形码表。用户辅助码表初始为空。
- **Rime 自然碼雙拼 · 佛振（Gong Chen）**：[方案原文](https://github.com/rime/rime-double-pinyin/blob/master/double_pinyin.schema.yaml) · [作者](https://github.com/rime/rime-double-pinyin/blob/master/AUTHORS) · [GPL v3](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/LICENSE-GPL-3.0.txt)。生成脚本与宿主拼写规则参照其映射；两端方案亦包含对应的拼写代数规则，使用本方案自己的入口和查询流程。未附上游完整方案或朙月拼音词库。第三方配置的许可不能以本项目 MIT 代替。
- **冰雪拼音系列 · 谭淞宸**：[冰雪四拼](https://input.tansongchen.com/snow4/basic)的词库设计、顶功和首选后置，以及[冰雪三拼](https://input.tansongchen.com/snow3/basic)的编码思路是早期参考。历史版本试验过首选后置，现版不主动后置。回首默认从首字依次补韵，也可定位补码；不使用冰雪码表、词库、模型或运行时。

## 安装包里有哪些数据？

[PC 数据来源](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/SOURCES.md)记录了构建输入、条目筛选、发音与统计方法；[PE 数据来源](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/PE/package/mortis_pe_docs/SOURCES.md)保留了从 PC 0.1.20 拆分时的筛选记录及原桌面溯源。历史文档中的版本、CJ 入口、翻页绑定及当时测试环境只描述对应旧版，当前使用方法见[主页](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/README.md)和[手机页](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/PE/README.md)。

| 分发文件 | 数据边界 |
|---|---|
| [PC 核心词表](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/mortis_ziranma_huishou.lex) | 按回首记录的文字去重：11,729 个单字、337,292 个多字词。含按字双拼码、回首码、调值、权重、相邻字统计与单字动词标记。 |
| [PE 核心词表](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/PE/package/mortis_ziranma_huishou_pe.txt) | 同口径 11,729 个单字、14,473 个多字词。为独立构建的冻结快照，不是从用户词库或手机模型导出。 |

以上只计随包数据，不包括动态组合、辅助码、宿主扩词和学习记录。

| 来源 | 本项目中的用途与声明 |
|---|---|
| [jieba 0.42.1](https://pypi.org/project/jieba/0.42.1/) · [fxsjy](https://github.com/fxsjy/jieba) | 直接用 `dict.txt` 的词条、词频和词性，生成编码与统计；不是分发分词器或 HMM。© 2013 Sun Junyi · [MIT](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/LICENSE-jieba.txt)。 |
| [pypinyin 0.55.0](https://github.com/mozillazg/python-pinyin/tree/v0.55.0) | 汉字与词组标音，结合项目补充词与多音字、轻声校正。© 2016 mozillazg、闲耘 · [MIT](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/LICENSE-pypinyin.txt)。 |
| [pinyin-data](https://github.com/mozillazg/pinyin-data/tree/fa9761fff402f8560196b1ba085c437c52b56d7c) 与 [phrase-pinyin-data](https://github.com/mozillazg/phrase-pinyin-data/tree/cee0ed6e6e4898580cafd2bd5e3723e20b214aa0) | pypinyin 默认数据的上游，感谢 mozillazg、闲耘及贡献者。见[单字 MIT](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/LICENSE-pinyin-data.txt)、[词组 MIT](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/LICENSE-phrase-pinyin-data.txt)、[hotoo/pinyin](https://github.com/hotoo/pinyin) 与[历史 python-pinyin](https://github.com/mozillazg/python-pinyin/blob/366de0363ff1fb9a718ce668448bea59de09a4bf/pypinyin/phrases_dict.py)。 |
| [Unicode Unihan](https://www.unicode.org/reports/tr38/) 与 GB 2312 | 前者是单字读音数据的间接来源，见 [Unicode 许可](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/LICENSE-Unicode.txt)。后者通过 [Python 编解码器](https://docs.python.org/3/library/codecs.html#standard-encodings)补充汉字覆盖，不分发标准原文。 |

[jieba 作者对语料的历史说明](https://github.com/fxsjy/jieba/issues/2)提到《人民日报》、MSR 语料、小说及 ICTCLAS 等背景，不能据此确定现有词典每个条目的具体出处或推定原始语料另行授权。本项目没有另行合并这些原始语料。

## 引擎、前端与兼容工作

- 感谢 **RIME Developers** 的 [librime](https://github.com/rime/librime) 与 C API、[librime-lua 开发者](https://github.com/hchunhui/librime-lua)及 [Lua](https://www.lua.org/license.html)。项目通过处理器与翻译器接口运行，不附引擎和 Lua 解释器。[rime-prelude](https://github.com/rime/rime-prelude) 提供默认标点等公共配置，感谢 Gong Chen 及贡献者；见 [LGPL v3](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/LICENSE-LGPL-3.0.txt) 与 [GPL v3](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/LICENSE-GPL-3.0.txt)。
- Windows 使用 [小狼毫 Weasel](https://github.com/rime/weasel)。横排与竖排共享词表和脚本，竖排由 [build_layout.py](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/build_layout.py) 生成；[图标构建脚本](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/tools/make_icon.py)保留在仓库中。开发和校验另使用 Python、PyYAML 与历史排序审计工具 [Lupa](https://pypi.org/project/lupa/2.6/)，不要求终端用户安装。
- 感谢 [onlyjco/CJIME](https://github.com/onlyjco/CJIME/tree/V2.8)。早期 PE 的数字分发、键盘布局和注释入口以该宿主验证，[历史版本](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/pe-v0.1.2/PE)可查。当前 PE 已改为 CyIME 单入口；没有把旧键盘补丁装进新版。
- **[Cyletix/CyIME](https://github.com/Cyletix/CyIME)** 是上游 Android 项目。**[iyekusaLumin/CyIME](https://github.com/iyekusaLumin/CyIME)** 是独立维护的非官方共存增强分支；感谢其 `host.rime` 接口、按方案送键和设置管理工作。分支[说明](https://github.com/iyekusaLumin/CyIME/blob/34a368216b716f66475ba5443a897c1024fa8479/README.md)列明了官方基线 1.16.14、共存增强版 1.16.14.1、独立签名和数据目录；二者不能互相替代。上游与共存分支各自负责其发行和许可，不由墨然码重新打包。
- 感谢 **newmo4** 提供墨然回首 PE 系列方案包，见[共存分支的归属说明](https://github.com/iyekusaLumin/CyIME/blob/34a368216b716f66475ba5443a897c1024fa8479/README.md#L39-L45)。该处描述的是方案包提供关系。旧「通用输入增强」「冰雪四拼支持」「墨然回首支持」0.2.8 作为插件接口与按键共存参考。感谢提供这些兼容材料和《让墨然码听懂你的双拼键位》输入映射建议的朋友。建议文档不是本版随包程序，旧 XIPK 也未改名重发。
- [本项目可选插件](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/pe-v0.1.10/PE/cyime/) `io.mortis.ziranma.cykeys` 是针对墨然码单一入口的按键与配置工具，非上述三个插件的升级替代包，未附其他方案的 Lua 功能。请勿同时用多个插件管理同一入口。

## 可选词库和模型

感谢 **iDvel 及贡献者**的[雾凇拼音](https://github.com/iDvel/rime-ice)、**amzxyz 及贡献者**的[万象拼音](https://github.com/amzxyz/rime_wanxiang)与[万象词库及语言模型](https://github.com/amzxyz/rime-wanxiang-data/releases/tag/LTS)，以及 [librime-octagram](https://github.com/lotem/librime-octagram) 的语法模型支持。PE 复用宿主的雾凇与自定义短语，并引用 CyIME 的 `t9`、`cylm` 参数。候选词组与整句重排文件由 [CyIME 模型发布页](https://github.com/Cyletix/CyIME/releases/tag/models)或宿主管理。模型开关与本地词表统计重排是两条不同路径。

兼容测试用到了 CyIME APK 资源、万象基础词典和简体 `.gram`、CyIME 词组与重排资源。PC 集成过程中曾对照万象语法模型开关；PE 的资源和参数检查不代表 Android 端推理效果。**本版不分发宿主、加载器、APK、第三方 XIPK、额外词典、下载模型或私人数据。** 如另行取得、打包或发布这些材料，请分别查阅原项目许可和对应文件条款。

另感谢 [CyIME 拼写规则的维护者](https://github.com/iyekusaLumin/CyIME/blob/34a368216b716f66475ba5443a897c1024fa8479/app/src/main/java/com/kingzcheung/xime/settings/SpellingPatches.kt)及对照测试中提供宿主设置、双拼按键映射和兼容插件样例的贡献者。当前方案只读取可识别的拼写设置，不将外部模型或宿主代码作为本项目原创内容。

## 许可与补充

Copyright © 2026 逸筱墨。自有代码与文档采用 [MIT](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/LICENSE)，复制或再分发实质性部分时须保留版权与许可声明。第三方数据及配置按各自条款使用。请保留 [PC 来源与许可](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/SOURCES.md)、[PE 来源与许可](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/PE/package/mortis_pe_docs/SOURCES.md) 及对应原文，不能用单一许可证概括整套上游资源。若发现遗漏，请通过 [Issues](https://github.com/yixiaomoya/mortis-ziranma-huishou/issues) 提供作者、作品原链接、修订和对应使用位置，便于核对补充。

---

## PE 0.1.10 · 历史数据溯源附录

下文保留早期版本的构建记录。历史宿主、绑定和模型说明不代表当前版本；本版以本页上半部分、随包说明和对应版本源码为准。

# 墨然回首｜方案出处与第三方许可

## PE 0.1.0 的数据来源与独立构建

手机方案 `mortis_ziranma_huishou_pe` 最初从桌面版 0.1.20 分出，现单独计版。随包的 `mortis_ziranma_huishou_pe.txt` 是从当时桌面版词表筛出的冻结快照：保留单字读音、常用词和指定例词、动词标记及分值不低于 280 的相邻字统计。通常二至三字词取权重不低于 350 的项，四字以上取不低于 100 的项。PE 构建只打包自身 `package/` 内的资源和许可，不从 PC 目录读写或更新词表。CJ 输入法在运行时提供的雾凇词典、模型不随此包分发。

## 原桌面版溯源记录

以下保留桌面版随附的来源与许可说明，所列核对版本、文件路径、统计数字和生成脚本均指原桌面方案，不是 PE 包的版本、清单或构建依赖。

核对版本：**0.1.16**（`mortis_ziranma_huishou`）。本清单随源码和安装包一同发布。文中 `build.py`、`test.py`、`audit.py` 位于源码根目录，安装包不包含这些脚本。

**直接采用**的是自然码双拼键位；**历史设计参考**包括冰雪四拼、冰雪三拼；**随包分发的数据**是用 jieba、pypinyin 等生成的词表和统计项。方案不要求安装上述三种输入方案。以下把实际使用的文件、文献参考与外部运行环境分开列出。

## 1. 输入方案与设计参考

| 来源与署名 | 使用范围 | 与上游的区别 |
|---|---|---|
| **自然码双拼** · 周志农（[键位与作者资料](https://github.com/docrealm/docs-ziranma)） | 两种模式都采用自然码的声韵布局，包括 `zh/ch/sh → v/i/u` 和零声母规则。 | 采用双拼键位，不含自然码软件、原词库或形码辅助码表。作者资料是本次核对依据，不是构建输入。 |
| **Rime 自然碼雙拼** · 佛振 / Gong Chen（[方案文件](https://github.com/rime/rime-double-pinyin/blob/master/double_pinyin.schema.yaml) · [作者](https://github.com/rime/rime-double-pinyin/blob/master/AUTHORS) · [GPL v3](LICENSE-GPL-3.0.txt)） | `build.py` 的 `fin`、`zrm()` 参照其声韵映射、零声母和 `ju/qu/xu/yu` 兼容写法。 | 用 Python 生成编码，不加载上游 `double_pinyin` 方案，不附其 YAML、朙月拼音词典或笔画反查。 |
| **冰雪四拼** · 谭淞宸（[顶功编码与词库](https://input.tansongchen.com/snow4/basic)） | 早期说明明确列出词库设计与「首选后置」。可对照简拼优先、追加编码和顶功的做法。 | 四拼先补末音节再补首音节；回首模式从首字向后依次补韵，再按原序补调。现版补韵不再主动后移原首选。 |
| **冰雪三拼** · 谭淞宸（[顶功编码](https://input.tansongchen.com/snow3/basic) · [冰雪拼音系列说明](https://input.tansongchen.com/snow)） | 早期列为参考，可对照简码、补调和选词交互。早期记录未逐项指明具体借鉴功能。 | 不使用其三拼码表或按词长变化的取调顺序。不能仅凭相同快捷键认定复制了上游实现。 |

**历史依据**：更名前的 `Metis·自然码·回首-0.1.zip` 内 `README.md` 同时列出了上述 Rime 和冰雪资料，明确区分了试用版评分、分段造词与冰雪原算法、缓冲模式。旧包仅作溯源，不随本版分发。现有构建路径没有导入冰雪代码、词库或模型。

**本项目中的实现位置**：`build.py` 以普通双拼码 `d` 生成 `d[::2] + d[1::2]`。例如 `jisrji`（计算机）变成 `jsjiri`。[Lua 模块](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/lua/mortis_ziranma_huishou.lua) 负责补韵补调、锁字、分段选词与造词、顶屏、调频、上下文重排和模式切换。所查文件未标出其他外部代码摘录；这里记录可验证的实现位置，不据此主张这些输入思路均为首创。

## 2. 直接使用及加工后分发的数据

生成物：[mortis_ziranma_huishou.lex](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/mortis_ziranma_huishou.lex)。随包分发的是转换结果，不是原始 Python 包。运行时不调用 Python。

| 构建输入 | 具体用途 | 署名与许可 |
|---|---|---|
| [jieba 0.42.1](https://pypi.org/project/jieba/0.42.1/) · [项目](https://github.com/fxsjy/jieba) | 直接读取 `jieba/dict.txt` 的词、频次、词性，筛选 1–10 个 U+4E00–U+9FFF 范围内的汉字。未调用分词器，未打包其 HMM 或其他模型。 | © 2013 Sun Junyi（fxsjy）· [MIT](LICENSE-jieba.txt) |
| [pypinyin 0.55.0](https://github.com/mozillazg/python-pinyin/tree/v0.55.0) | `pinyin()` 使用 `Style.TONE3`，轻声标 5，单字保留多音，结合本地校正生成双拼码和调值。 | © 2016 mozillazg、闲耘 · [MIT](LICENSE-pypinyin.txt) |
| GB 2312 字符集 · [Python 标准编码](https://docs.python.org/3/library/codecs.html#standard-encodings) | 用 `gb2312` 解码 `B0–F7` × `A1–FE` 范围的有效汉字，已有词频不覆盖，缺字补权重 1。 | 字符覆盖依据；不分发标准正文或 Python 编解码器。 |
| `build.py` 内的补充词、`spoken`、`phrases`、`overrides` | 增补常用词、口语表达，调整部分频次、多音及轻声，例如「好了」。 | 直接来源为脚本内显式列举的条目，未见其他外部词表记录。 |

词表各类记录的来源：

- `R` 为按声母、韵母分组的回首码，`D` 为与之不同时额外写入的逐字双拼码。两者共享读音、声调和词频依据。
- `!B` 为上述词表中三字及以上词的相邻字统计，经限频、筛选、平滑后计算；`!V` 为 jieba 中词性以 `v` 开头、频次至少 100 的单字动词标记。
- Lua 的上下文重排从词表中的长词拆出搭配，不含下载的独立语言模型或本机学习记录。

## 3. 词典与读音的间接上游

按 pypinyin 0.55.0 的 [Makefile](https://github.com/mozillazg/python-pinyin/blob/v0.55.0/Makefile) 和该版本固定的两个子模块追溯，均以 `pinyin.txt` 生成默认数据。以下仓库并非本方案另行下载并合并的扩展词库。

- **单字**：[pinyin-data @ fa9761f](https://github.com/mozillazg/pinyin-data/tree/fa9761fff402f8560196b1ba085c437c52b56d7c) → `pinyin_dict.json`。© 2016 mozillazg · [MIT](LICENSE-pinyin-data.txt)。上游合并了 [Unicode Unihan](https://www.unicode.org/reports/tr38/) 的 `kMandarin`、`kTGHZ2013`、`kHanyuPinyin`、`kXHC1983`、`kHanyuPinlu` 等字段及校正数据，详见该修订的说明。附 [Unicode 许可](LICENSE-Unicode.txt)（[原文](https://www.unicode.org/license.txt)）。
- **词组**：[phrase-pinyin-data @ cee0ed6](https://github.com/mozillazg/phrase-pinyin-data/tree/cee0ed6e6e4898580cafd2bd5e3723e20b214aa0) → `phrases_dict.json`。© 2017 mozillazg · [MIT](LICENSE-phrase-pinyin-data.txt)。上游说明初始数据基于闲耘的 [hotoo/pinyin · phrases-dict.js](https://github.com/hotoo/pinyin/blob/05f74496c34ccb32db1a0fd0b358a798a22a51e5/data/phrases-dict.js) 和早期 [python-pinyin · phrases_dict.py](https://github.com/mozillazg/python-pinyin/blob/366de0363ff1fb9a718ce668448bea59de09a4bf/pypinyin/phrases_dict.py)。本构建未另用 `large_pinyin.txt`、汉典扩展表或 CC-CEDICT 扩展表。
- **jieba 语料背景**：[作者在 issue #2 的说明](https://github.com/fxsjy/jieba/issues/2)提及 1998 年《人民日报》、MSR 语料和小说等，以及使用 ICTCLAS 分词统计。该说明是早期历史记录，不能据此确定 0.42.1 每个词的具体出处，也不代表取得了各原始语料的独立授权。

### 构建输入校验（SHA-256）

前三项已分别与 PyPI 的 jieba 0.42.1 源码包和 python-pinyin `v0.55.0` 的 JSON 文件逐字节比对。最后一项是本版生成物。可用 PowerShell 的 `Get-FileHash -Algorithm SHA256` 复核。

| 相对源码根目录的路径 | SHA-256 |
|---|---|
| `deps/jieba/dict.txt` | `7197c3211ddd98962b036cdf40324d1ea2bfaa12bd028e68faa70111a88e12a8` |
| `deps/pypinyin/pinyin_dict.json` | `5f294c01e6c6c0a1c8e329c79335a3f8e0b27d06bf1de7a99244b765892d1e5b` |
| `deps/pypinyin/phrases_dict.json` | `a45ff140a6b631ca9c82127b280a2f414e0aba6bb2824a0e9d1e77fff359c665` |
| `package/mortis_ziranma_huishou.lex` | `af65607cd260c30823b6b73a7dae3d08aa0c43976e772b4346bc77d857e41d8f` |

## 4. 配置引用、运行环境和开发工具

| 组件 | 使用方式 | 是否随安装包分发 |
|---|---|---|
| [Rime / librime](https://github.com/rime/librime) · RIME Developers（[BSD-3-Clause](https://github.com/rime/librime/blob/master/LICENSE)） | [方案配置](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/package/mortis_ziranma_huishou.schema.yaml) 使用标准处理器、分段器、候选菜单、标点等；`test.py` 通过 `ctypes` 对接 [C API](https://github.com/rime/librime/blob/master/src/rime_api.h)。 | 不含引擎或头文件 |
| [librime-lua](https://github.com/hchunhui/librime-lua) · librime-lua Developers（[BSD-3-Clause](https://github.com/hchunhui/librime-lua/blob/master/LICENSE)）及 [Lua](https://www.lua.org/license.html) | 通过 `lua_processor` 与 `lua_translator` 加载本项目的 `P` 和 `T`，调用 Rime 的会话和候选接口。 | 仅附本方案 Lua 脚本，不含插件和解释器 |
| [rime-prelude](https://github.com/rime/rime-prelude) · [默认配置作者 Gong Chen](https://github.com/rime/rime-prelude/blob/master/AUTHORS)（[LGPL v3](LICENSE-LGPL-3.0.txt) · [GPL v3](LICENSE-GPL-3.0.txt)） | `punctuator/import_preset: default` 引用前端的 [default.yaml](https://github.com/rime/rime-prelude/blob/master/default.yaml)，实际内容以用户环境为准。`key_binder/bindings` 中 `minus`、`equal` 两条翻页规则与 [paging_with_minus_equal](https://github.com/rime/rime-prelude/blob/master/key_bindings.yaml) 相同。 | 两条绑定写在本方案内，未附预设文件；相同内容未必意味着直接复制 |
| [小狼毫 / Weasel](https://github.com/rime/weasel)（[GPL v3](https://github.com/rime/weasel/blob/master/LICENSE.txt)） | Windows 安装、部署与试打使用的前端，不是唯一可用前端。 | 否 |
| [Python](https://www.python.org/psf/license/) 及标准库、[Lupa 2.6](https://pypi.org/project/lupa/2.6/) | Python 用于构建和测试；`audit.py` 用 `lupa.lua54` 加载脚本检查排序。 | 否 |

本地独立测试库的版本记录为 librime 1.19.0，含 [librime-lua @ e4f42df](https://github.com/hchunhui/librime-lua/commit/e4f42df)、[librime-octagram @ 57d18b9](https://github.com/lotem/librime-octagram/commit/57d18b9)、[librime-predict @ 920bd41](https://github.com/rime/librime-predict/commit/920bd41)。后两者只是测试环境自带，未在方案中启用，不是本方案的模型来源。`deps/`、`runtime/`、`archive_lib/` 中的本机依赖与解压工具均不随源码包或安装包分发。

## 5. 许可边界与发布检查

**项目作者：逸筱墨**（QQ：2968562011）。Copyright © 2026 逸筱墨。项目自有代码和文档采用 [MIT 许可证](LICENSE)。分发副本或实质性部分时，须保留版权声明和许可声明。

上述 MIT 授权不替代第三方许可。另附的七份第三方许可原文分别对应上文列出的内容。再分发配置片段、词典及衍生数据时，请核对相应条款，并保留本清单、版权声明与适用许可。

本清单依据现有源码、版本包说明及上游资料整理。若另有未写入项目的参考文章、代码片段、手工词表或交流授权，请补记作者、原链接、版本、使用位置、修改内容和许可依据。更新数据版本时请同步更新校验值及随包许可。
