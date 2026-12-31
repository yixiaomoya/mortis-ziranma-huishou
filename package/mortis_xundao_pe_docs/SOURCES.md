# 循道码｜来源和许可

## 本版内置自然码辅助码

冻结表新增 28407 行 `!A 字 码`，仅转换 CyIME `cyime_aux_zrm.dict.yaml` 格式，来源 [HowcanoeWang/rime-lua-aux-code](https://github.com/HowcanoeWang/rime-lua-aux-code/tree/f9780033396f8998697c2a004d40bd543c46308b) 的 `aux_code/ZRM_Aux-code_4.3.txt`（copperay/ZRM_Aux-code，沿用 CyIME 排除损坏行的版本）。以下历史索引说明不包含本次新增数据。

```
MIT License

Copyright (c) 2023 浩瀚猫

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

基于逸筱墨的墨然码 PE 0.1.3 本地版（主项目 [墨然回首](https://github.com/yixiaomoya/mortis-ziranma-huishou)），保留原项目及数据许可。首道键位依据[官网](https://shoudaoshuangpin.github.io/)和[作者提交的方案表](https://github.com/boomker/fcitx5-android/blob/main/samples/user-config/shuangpin/shoudao.ini)，未打包其程序、辅助码、词库或图像。

原 PE 冻结表 SHA-256：`1390879d7ecafd231ec417d9a63b0fa2b67812add829ebba5789751737399fce`。一次性执行 `python convert.py <原PE冻结表路径>`：取 R 行逐音节转码，分离 ia/ua 和 üe/ue，重建回首及逐字索引，保留调值、权重、相邻字统计和动词标记，手工补入首道、首道双拼、循道码，以及鞥（ēng）、扽（dèn）。常规构建只读本项目 package。不能直接迁移原方案个人文件。

以下是原 PE 快照和桌面数据的历史记录，不是循道码的现行键位或构建依赖。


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

**本项目中的实现位置**：`build.py` 以普通双拼码 `d` 生成 `d[::2] + d[1::2]`。例如 `jisrji`（计算机）变成 `jsjiri`。[Lua 模块](lua/mortis_ziranma_huishou.lua) 负责补韵补调、锁字、分段选词与造词、顶屏、调频、上下文重排和模式切换。所查文件未标出其他外部代码摘录；这里记录可验证的实现位置，不据此主张这些输入思路均为首创。

## 2. 直接使用及加工后分发的数据

生成物：[mortis_ziranma_huishou.lex](mortis_ziranma_huishou.lex)。随包分发的是转换结果，不是原始 Python 包。运行时不调用 Python。

| 构建输入 | 具体用途 | 署名与许可 |
|---|---|---|
| [jieba 0.42.1](https://pypi.org/project/jieba/0.42.1/) · [项目](https://github.com/fxsjy/jieba) | 直接读取 `jieba/dict.txt` 的词、频次、词性，筛选 1–10 个 U+4E00–U+9FFF 范围内的汉字。未调用分词器，未打包其 HMM 或其他模型。 | © 2013 Sun Junyi（fxsjy）· [MIT](LICENSE-jieba.txt) |
| [pypinyin 0.55.0](https://github.com/mozillazg/python-pinyin/tree/v0.55.0) | `pinyin()` 使用 `Style.TONE3`，轻声标 5，单字保留多音，结合本地校正生成双拼码和调值。 | © 2016 mozillazg、闲耘 · [MIT](LICENSE-pypinyin.txt) |
| GB 2312 字符集 · [Python 标准编码](https://docs.python.org/3/library/codecs.html#standard-encodings) | 用 `gb2312` 解码 `B0–F7` × `A1–FE` 范围的有效汉字，已有词频不覆盖，缺字补权重 1。 | 字符覆盖依据；不分发标准正文或 Python 编解码器。 |
| `build.py` 内的补充词、`spoken`、`phrases`、`overrides` | 增补常用词、口语表达，调整部分频次、多音及轻声，例如「好了」。 | 直接来源为脚本内显式列举的条目，未见其他外部词表记录。 |

词表各类记录的来源：

- `R` 为按声母、韵母分组的回首编码，`D` 为与之不同时额外写入的逐字双拼码。两者共享读音、声调和词频依据。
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
| [Rime / librime](https://github.com/rime/librime) · RIME Developers（[BSD-3-Clause](https://github.com/rime/librime/blob/master/LICENSE)） | [方案配置](mortis_ziranma_huishou.schema.yaml) 使用标准处理器、分段器、候选菜单、标点等；`test.py` 通过 `ctypes` 对接 [C API](https://github.com/rime/librime/blob/master/src/rime_api.h)。 | 不含引擎或头文件 |
| [librime-lua](https://github.com/hchunhui/librime-lua) · librime-lua Developers（[BSD-3-Clause](https://github.com/hchunhui/librime-lua/blob/master/LICENSE)）及 [Lua](https://www.lua.org/license.html) | 通过 `lua_processor` 与 `lua_translator` 加载本项目的 `P` 和 `T`，调用 Rime 的会话和候选接口。 | 仅附本方案 Lua 脚本，不含插件和解释器 |
| [rime-prelude](https://github.com/rime/rime-prelude) · [默认配置作者 Gong Chen](https://github.com/rime/rime-prelude/blob/master/AUTHORS)（[LGPL v3](LICENSE-LGPL-3.0.txt) · [GPL v3](LICENSE-GPL-3.0.txt)） | `punctuator/import_preset: default` 引用前端的 [default.yaml](https://github.com/rime/rime-prelude/blob/master/default.yaml)，实际内容以用户环境为准。`key_binder/bindings` 中 `minus`、`equal` 两条翻页规则与 [paging_with_minus_equal](https://github.com/rime/rime-prelude/blob/master/key_bindings.yaml) 相同。 | 两条绑定写在本方案内，未附预设文件；相同内容未必意味着直接复制 |
| [小狼毫 / Weasel](https://github.com/rime/weasel)（[GPL v3](https://github.com/rime/weasel/blob/master/LICENSE.txt)） | Windows 安装、部署与试打使用的前端，不是唯一可用前端。 | 否 |
| [Python](https://www.python.org/psf/license/) 及标准库、[Lupa 2.6](https://pypi.org/project/lupa/2.6/) | Python 用于构建和测试；`audit.py` 用 `lupa.lua54` 加载脚本检查排序。 | 否 |

本地独立测试库的版本记录为 librime 1.19.0，含 [librime-lua @ e4f42df](https://github.com/hchunhui/librime-lua/commit/e4f42df)、[librime-octagram @ 57d18b9](https://github.com/lotem/librime-octagram/commit/57d18b9)、[librime-predict @ 920bd41](https://github.com/rime/librime-predict/commit/920bd41)。后两者只是测试环境自带，未在方案中启用，不是本方案的模型来源。`deps/`、`runtime/`、`archive_lib/` 中的本机依赖与解压工具均不随源码包或安装包分发。

## 5. 许可边界与发布检查

**项目作者：逸筱墨**（QQ：2968562011）。Copyright © 2026 逸筱墨。项目自有代码和文档采用 [MIT 许可证](LICENSE)。分发副本或实质性部分时，须保留版权声明和许可声明。

上述 MIT 授权不替代第三方许可。另附的七份第三方许可原文分别对应上文列出的内容。再分发配置片段、词典及衍生数据时，请核对相应条款，并保留本清单、版权声明与适用许可。

本清单依据现有源码、版本包说明及上游资料整理。若另有未写入项目的参考文章、代码片段、手工词表或交流授权，请补记作者、原链接、版本、使用位置、修改内容和许可依据。更新数据版本时请同步更新校验值及随包许可。
