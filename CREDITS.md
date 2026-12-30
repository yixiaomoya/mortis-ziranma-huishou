# 墨然回首 · 来源与致谢

适用于墨然码 **PC 0.1.26、PE 0.1.10** 及历史发布的「墨然码 · 按键与配置」插件 **0.1.9**。这里区分本项目实现、随包数据、设计参考与宿主资源。分支中的其他输入方案请以各自的来源清单为准。

## 项目与回首输入

**项目作者及自有代码、文档版权署名：逸筱墨。** 主仓库 [yixiaomoya/mortis-ziranma-huishou](https://github.com/yixiaomoya/mortis-ziranma-huishou) 的[早期公开版本](https://github.com/yixiaomoya/mortis-ziranma-huishou/commit/ab002262f243308a9468b6993b9f720104bc0ee2)、[PC 0.1.20](https://github.com/yixiaomoya/mortis-ziranma-huishou/commit/df96740ed01bf58b2ebe6d75b48ade04a26b4d77)、[PE 独立拆分](https://github.com/yixiaomoya/mortis-ziranma-huishou/commit/b6521cb0373ecccd4c025e7704727353f5461f86)和[历史首页](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/2f5f5fdf2dc6486a4546a61ddfee20cc7e8d00ac/README.md)记录了实现、发布及文档整理，提交署名包括逸筱墨和 yixiaomoya。感谢提供试打、宿主兼容资料、顶功边界、乱序补码、定位退格和原码上屏和方向键占用反馈的使用者。

「墨提斯·自然码·回首」的**回首**指先输整词声母，再回到首字补韵。把逐字双拼 `ji sr ji` 拆成 `jsj` 与 `iri`，见 [PC 生成脚本](build.py) 中的 `d[::2] + d[1::2]`。当前 [PC Lua](package/lua/mortis_ziranma_huishou.lua) 与 [PE Lua](PE/package/lua/mortis_ziranma_huishou_pe.lua) 负责定位、补码、分段、学习、顶功与退格。这里说明的是本项目的实现和演变，不据此主张「先声后韵」、顶功或其他通用输入方法的首创权。

- **自然码双拼 · 周志农**：[自然码资料](https://github.com/docrealm/docs-ziranma)。采用声韵键位和零声母规则，不含自然码软件、原词库或原形码表。用户辅助码表初始为空。
- **Rime 自然碼雙拼 · 佛振（Gong Chen）**：[方案原文](https://github.com/rime/rime-double-pinyin/blob/master/double_pinyin.schema.yaml) · [作者](https://github.com/rime/rime-double-pinyin/blob/master/AUTHORS) · [GPL v3](package/LICENSE-GPL-3.0.txt)。生成脚本与宿主拼写规则参照其映射；两端方案亦包含对应的拼写代数规则，使用本方案自己的入口和查询流程。未附上游完整方案或朙月拼音词库。第三方配置的许可不能以本项目 MIT 代替。
- **冰雪拼音系列 · 谭淞宸**：[冰雪四拼](https://input.tansongchen.com/snow4/basic)的词库设计、顶功和首选后置，以及[冰雪三拼](https://input.tansongchen.com/snow3/basic)的编码思路是早期参考。历史版本试验过首选后置，现版不主动后置。回首默认从首字依次补韵，也可定位补码；不使用冰雪码表、词库、模型或运行时。

## 安装包里有哪些数据？

[PC 数据来源](package/SOURCES.md)记录了构建输入、条目筛选、发音与统计方法；[PE 数据来源](PE/package/mortis_pe_docs/SOURCES.md)保留了从 PC 0.1.20 拆分时的筛选记录及原桌面溯源。历史文档中的版本、CJ 入口、翻页绑定及当时测试环境只描述对应旧版，当前使用方法见[主页](README.md)和[手机页](PE/README.md)。

| 分发文件 | 数据边界 |
|---|---|
| [PC 核心词表](package/mortis_ziranma_huishou.lex) | 按回首记录的文字去重：11,729 个单字、337,292 个多字词。含按字双拼码、回首码、调值、权重、相邻字统计与单字动词标记。 |
| [PE 核心词表](PE/package/mortis_ziranma_huishou_pe.txt) | 同口径 11,729 个单字、14,473 个多字词。为独立构建的冻结快照，不是从用户词库或手机模型导出。 |

以上只计随包数据，不包括动态组合、辅助码、宿主扩词和学习记录。

| 来源 | 本项目中的用途与声明 |
|---|---|
| [jieba 0.42.1](https://pypi.org/project/jieba/0.42.1/) · [fxsjy](https://github.com/fxsjy/jieba) | 直接用 `dict.txt` 的词条、词频和词性，生成编码与统计；不是分发分词器或 HMM。© 2013 Sun Junyi · [MIT](package/LICENSE-jieba.txt)。 |
| [pypinyin 0.55.0](https://github.com/mozillazg/python-pinyin/tree/v0.55.0) | 汉字与词组标音，结合项目补充词与多音字、轻声校正。© 2016 mozillazg、闲耘 · [MIT](package/LICENSE-pypinyin.txt)。 |
| [pinyin-data](https://github.com/mozillazg/pinyin-data/tree/fa9761fff402f8560196b1ba085c437c52b56d7c) 与 [phrase-pinyin-data](https://github.com/mozillazg/phrase-pinyin-data/tree/cee0ed6e6e4898580cafd2bd5e3723e20b214aa0) | pypinyin 默认数据的上游，感谢 mozillazg、闲耘及贡献者。见[单字 MIT](package/LICENSE-pinyin-data.txt)、[词组 MIT](package/LICENSE-phrase-pinyin-data.txt)、[hotoo/pinyin](https://github.com/hotoo/pinyin) 与[历史 python-pinyin](https://github.com/mozillazg/python-pinyin/blob/366de0363ff1fb9a718ce668448bea59de09a4bf/pypinyin/phrases_dict.py)。 |
| [Unicode Unihan](https://www.unicode.org/reports/tr38/) 与 GB 2312 | 前者是单字读音数据的间接来源，见 [Unicode 许可](package/LICENSE-Unicode.txt)。后者通过 [Python 编解码器](https://docs.python.org/3/library/codecs.html#standard-encodings)补充汉字覆盖，不分发标准原文。 |

[jieba 作者对语料的历史说明](https://github.com/fxsjy/jieba/issues/2)提到《人民日报》、MSR 语料、小说及 ICTCLAS 等背景，不能据此确定现有词典每个条目的具体出处或推定原始语料另行授权。本项目没有另行合并这些原始语料。

## 引擎、前端与兼容工作

- 感谢 **RIME Developers** 的 [librime](https://github.com/rime/librime) 与 C API、[librime-lua 开发者](https://github.com/hchunhui/librime-lua)及 [Lua](https://www.lua.org/license.html)。项目通过处理器与翻译器接口运行，不附引擎和 Lua 解释器。[rime-prelude](https://github.com/rime/rime-prelude) 提供默认标点等公共配置，感谢 Gong Chen 及贡献者；见 [LGPL v3](package/LICENSE-LGPL-3.0.txt) 与 [GPL v3](package/LICENSE-GPL-3.0.txt)。
- Windows 使用 [小狼毫 Weasel](https://github.com/rime/weasel)。横排与竖排共享词表和脚本，竖排由 [build_layout.py](build_layout.py) 生成；[图标构建脚本](tools/make_icon.py)保留在仓库中。开发和校验另使用 Python、PyYAML 与历史排序审计工具 [Lupa](https://pypi.org/project/lupa/2.6/)，不要求终端用户安装。

### Android 输入法作者

墨然码、归鹤码、回音码和循道码的 PE 方案 ZIP 均可直接导入 [CyIME 官方版](https://github.com/Cyletix/CyIME)。无需安装插件，也不需要改版或分支版 CyIME。

- 感谢 [onlyjco（CJIME）](https://github.com/onlyjco/CJIME) 为早期 PE 方案提供 Android 输入环境，让我们得以验证数字选词和键盘布局。参见 [CJIME V2.8](https://github.com/onlyjco/CJIME/tree/V2.8) 和 [早期 PE 版本](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/pe-v0.1.2/PE)。
- 感谢 [Cyletix（CyIME 主项目）](https://github.com/Cyletix/CyIME) 对外部输入方案的支持，让用户可以直接导入 PE 方案包。
- 感谢 [iyekusaLumin（CyIME 共存增强分支）](https://github.com/iyekusaLumin/CyIME) 在按键转发和方案配置管理方面的适配工作。该分支的 `host.rime` 接口、独立签名与数据目录见[分支说明](https://github.com/iyekusaLumin/CyIME/blob/34a368216b716f66475ba5443a897c1024fa8479/README.md)。官方版和共存版各自发行，本项目不重新打包。

### 兼容工作与历史插件

- 感谢 **newmo4** 提供墨然回首 PE 系列方案包，见[共存分支的归属说明](https://github.com/iyekusaLumin/CyIME/blob/34a368216b716f66475ba5443a897c1024fa8479/README.md#L39-L45)。该处描述的是方案包提供关系。旧「通用输入增强」「冰雪四拼支持」「墨然回首支持」0.2.8 作为插件接口与按键共存参考。感谢提供这些兼容材料和《让墨然码听懂你的双拼键位》输入映射建议的朋友。建议文档不是本版随包程序，旧 XIPK 也未改名重发。
- [本项目曾发布的插件](PE/cyime/) `io.mortis.ziranma.cykeys` 是针对墨然码单一入口的按键与配置工具，非上述三个插件的升级替代包，未附其他方案的 Lua 功能。它不是 PE 方案的依赖。

## 可选词库和模型

感谢 **iDvel 及贡献者**的[雾凇拼音](https://github.com/iDvel/rime-ice)、**amzxyz 及贡献者**的[万象拼音](https://github.com/amzxyz/rime_wanxiang)与[万象词库及语言模型](https://github.com/amzxyz/rime-wanxiang-data/releases/tag/LTS)，以及 [librime-octagram](https://github.com/lotem/librime-octagram) 的语法模型支持。PE 复用宿主的雾凇与自定义短语，并引用 CyIME 的 `t9`、`cylm` 参数。候选词组与整句重排文件由 [CyIME 模型发布页](https://github.com/Cyletix/CyIME/releases/tag/models)或宿主管理。模型开关与本地词表统计重排是两条不同路径。

兼容测试用到了 CyIME APK 资源、万象基础词典和简体 `.gram`、CyIME 词组与重排资源。PC 集成过程中曾对照万象语法模型开关；PE 的资源和参数检查不代表 Android 端推理效果。**本版不分发宿主、加载器、APK、第三方 XIPK、额外词典、下载模型或私人数据。** 如另行取得、打包或发布这些材料，请分别查阅原项目许可和对应文件条款。

另感谢 [CyIME 拼写规则的维护者](https://github.com/iyekusaLumin/CyIME/blob/34a368216b716f66475ba5443a897c1024fa8479/app/src/main/java/com/kingzcheung/xime/settings/SpellingPatches.kt)及对照测试中提供宿主设置、双拼按键映射和兼容插件样例的贡献者。当前方案只读取可识别的拼写设置，不将外部模型或宿主代码作为本项目原创内容。

## 许可与补充

Copyright © 2026 逸筱墨。自有代码与文档采用 [MIT](LICENSE)，复制或再分发实质性部分时须保留版权与许可声明。第三方数据及配置按各自条款使用。请保留 [PC 来源与许可](package/SOURCES.md)、[PE 来源与许可](PE/package/mortis_pe_docs/SOURCES.md) 及对应原文，不能用单一许可证概括整套上游资源。若发现遗漏，请通过 [Issues](https://github.com/yixiaomoya/mortis-ziranma-huishou/issues) 提供作者、作品原链接、修订和对应使用位置，便于核对补充。
