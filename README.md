# 墨然回首 · 先打声母，回头补韵

**作者：逸筱墨** · QQ：2968562011 · [MIT License](LICENSE)

**墨然码**（全称「墨提斯·自然码·回首」，Rime 选单名「墨然回首」）是一套按词输入的自然码双拼方案。先打一个词的全部声母，看到目标就选。重码多时，不用删掉简拼重打，回到第一个字，按原字序补韵母，还能再补声调。

**[下载 v0.1.15 试用版](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/v0.1.15/mortis-ziranma-huishou-0.1.15.zip)** · [安装、按键与升级](package/README.md) · [历次发布](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases) · [来源与许可](package/SOURCES.md)

## 用「计算机」试一次

普通自然码逐字打 `ji sr ji`。回首模式仍用这六个键，但先打 `j s j`，再补 `i r i`。**简拼就是全码的开头**，不用提前决定这个词要打几键。

| 想输入 | 先打声母 | 还没找到，就从左到右补韵 | 普通自然码 |
|---|---|---|---|
| 好了 | `hl` | `hlk` → `hlke` | `hkle` |
| 中国 | `vg` | `vgs` → `vgso` | `vsgo` |
| 计算机 | `jsj` | `jsji` → `jsjir` → `jsjiri` | `jisrji` |
| 人工智能 | `rgvn` | `rgvnf` → `rgvnfs` → `rgvnfsi` → `rgvnfsig` | `rfgsving` |

以本版内置词表为例，只看不重复的三字词，`jsj` 匹配 15 个，`jsji` 剩 3 个，`jsjir` 剩 2 个。打全 `jsjiri` 仍有「计算机」和「己酸基」，这时按一次 `.`，用「计」的四声就能区分。实际候选还可能包含其他字数的词、临时组合和自造词。

声调不是必打项，也不用背字根。沿用自然码的 `v / i / u` 对应 `zh / ch / sh`。有候选时，空格选首项，`1`～`5` 选本页候选，`-` / `=` 翻页，`[` / `]` 只取高亮词的首字或尾字。

## 0.1.15：可以整词选，也可以分段选

以「人工智能」为例。回首模式打 `rgvn` → `Tab` 锁四字 → `fsig`，普通双拼打 `rfgsving`。看到整词就能直接选。想试试新版的分段选词，可以接着这样操作：

1. 按 `Tab` 跳过整词，选「人工」。剩下的 `vi ng` 会重新组词，候选里有「智能」「只能」「职能」。
2. 按一次 `.`，给「智」补四声。「只能」「职能」就被排除了，前面选好的「人工」保持不变。
3. 选「智能」，整词「人工智能」立即上屏，**不用再按空格**。

输入人名、术语或词库里没有的新词时，可以先选能匹配的长词，只把剩余部分拆成短词或单字。中途按退格可撤销一次补调或一整段选择，按 `Esc` 取消整次输入。

## 日常怎么用

| 场景 | 做法 |
|---|---|
| 平时习惯逐字双拼 | 按反引号 `` ` `` 切换模式，保留正在输入的编码。普通双拼末字可以只打声母，如 `jisrj` 可选「计算机」。同一小狼毫服务下使用本方案的窗口会同步切换。 |
| 想少按空格 | 回首模式下，多字词韵母补齐后，继续打下一词通常会自动提交前词，并留下新声母。若能续成长词则可能继续组词。可在 `F4` 改为手动确认。 |
| 担心提前上屏或词长判断不对 | 声母打完按 `Tab` 或大写 `L` 锁定字数。未锁定的回首预选不显示五、六字词；输入这两类词时请锁定或切到普通双拼。 |
| 词库里没有这个说法 | 先试整串输入，如 `dbiauu`（打不出）。标「组」的是临时组合。找不到就分段选，也可连续确认两个片段后立即按 `Ctrl+J` 合成自造词。 |
| 常用词总要翻页 | 两种模式共享个人词频和自造词。回首模式还可高亮目标后按 `Ctrl+;`，将它固定在当前编码首位，再按取消。 |
| 同音词难选 | 默认参考刚确认的一个两字或三字词，在首屏内调整排序。例如先选「人工」，再打 `vnig`，「智能」就可能排到「只能」前面。可在 `F4` 关闭。 |

## 词表、隐私和适用范围

- 本版按文字去重后收录 **11,729 个单字和 337,292 个多字词**，不把多音、兼容拼法和两种模式的索引重复计数。多音字、轻声、专名和低频词的标音仍可能有误。
- 生词组合利用内置词频、相邻字统计和个人使用记录。上下文重排只参考 15 秒内的前词，不读取应用正文。方案离线运行，适合按词输入，不做整句预测，也不保证简拼或生词总在首位。
- 个人词频、固定项和自造词以明文保存在本机，不自动同步。可在 `F4` 暂停学习；分享配置前请移除个人数据。

## 安装

使用支持 `librime-lua` 和 `@*` 的 Rime 前端，例如 Windows 小狼毫。先备份用户目录，解压安装包，将下面三个文件按原相对路径复制过去（源码中位于 [package](package/)）：

- [mortis_ziranma_huishou.schema.yaml](package/mortis_ziranma_huishou.schema.yaml)
- [mortis_ziranma_huishou.lex](package/mortis_ziranma_huishou.lex)
- [lua/mortis_ziranma_huishou.lua](package/lua/mortis_ziranma_huishou.lua)

在已有方案列表中加入 `mortis_ziranma_huishou`，重新部署并从选单选择「墨然回首」。不需要 Python，也不需要另装自然码或冰雪拼音。

## 方案与数据致谢

- **键位**：采用周志农的自然码双拼布局，键位规则参照佛振（Gong Chen）的 [Rime 自然碼雙拼](https://github.com/rime/rime-double-pinyin/blob/master/double_pinyin.schema.yaml)。
- **设计参考**：谭淞宸的[冰雪四拼](https://input.tansongchen.com/snow4/basic)与[冰雪三拼](https://input.tansongchen.com/snow3/basic)。早期试验过首选后置，现版不再主动后置；没有打包冰雪词库。
- **词表与标音**：[jieba](https://github.com/fxsjy/jieba) 提供词条、频次与词性；[pypinyin](https://github.com/mozillazg/python-pinyin) 提供读音。补充 GB 2312 汉字、常用词与读音校正后生成词表和统计数据。
- **运行环境**：[librime](https://github.com/rime/librime)、[librime-lua](https://github.com/hchunhui/librime-lua) 和 Rime [默认配置](https://github.com/rime/rime-prelude)。

## 许可证

Copyright © 2026 逸筱墨。本项目自有代码和文档采用 [MIT 许可证](LICENSE)。分发副本或实质性部分时，请保留版权声明和许可声明。第三方代码、配置和数据仍适用各自的许可，详见[来源说明及第三方许可](package/SOURCES.md)。

## 从源码生成词表与安装包

使用 Python 3.10 或更高版本，在干净的项目副本根目录执行：

```sh
python -m pip install --target deps jieba==0.42.1 pypinyin==0.55.0
python build.py
```

[构建脚本](build.py) 直接读取 `deps/jieba/dict.txt`，重写 `package/` 中的词表，并按方案版本在根目录生成 `墨然码-x.y.z.zip`。同名压缩包会被覆盖，请先留存历史包。安装包包含使用说明、来源清单、许可原文和三个运行文件。

可选检查：[audit.py](audit.py) 需要 `lupa==2.6`（Lua 5.4）；[test.py](test.py) 需要匹配 Python 架构且带 Lua 插件的 librime，可通过环境变量 `RIME_DLL` 指定库路径。请在无个人数据的副本中运行。不要提交用户词频、固定项、自造词、测试目录或本机运行库。
