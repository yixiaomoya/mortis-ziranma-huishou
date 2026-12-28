# 墨然回首 · Rime 输入方案

**作者：逸筱墨** · QQ：2968562011 · [MIT License](LICENSE)

**墨提斯·自然码·回首**（Mortis·自然码·回首）用自然码双拼键位，先打全词声母，再按原字序补韵、补调。例如「计算机」打 `jsj`，还没找到时补成 `jsjiri`，需要时再补 `441` 对应的调键。按反引号可切换到普通双拼 `jisrji`。

[安装、按键与升级说明](package/README.md) · [方案出处、词库来源与第三方许可](package/SOURCES.md)

## 安装

使用支持 `librime-lua` 和 `@*` 的 Rime 前端，例如 Windows 小狼毫。先备份用户目录，将 [package](package/) 下的三个运行文件按原相对路径复制过去：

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
