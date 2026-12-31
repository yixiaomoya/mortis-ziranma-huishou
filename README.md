# 墨然回首 · 墨然码

**墨然码 QQ 群：`1017940721`**

## 先选设备，再跟打

| 设备 | 在线阅读 | 互动跟打 | 下载手册 |
|---|---|---|---|
| 安卓手机 · CyIME · 0.1.12 | [PE端使用手册](docs/PE端使用手册.md) | [手机教程](https://yixiaomoya.github.io/mortis-ziranma-huishou/PE端使用手册.html) · [通用改键](docs/PE端使用手册.md#p13) | [手机 PDF · 13 页](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/main/docs/PE端使用手册.pdf) |
| Windows 电脑 · 小狼毫 · 0.1.26 | [PC端使用手册](docs/PC端使用手册.md) | [电脑教程](https://yixiaomoya.github.io/mortis-ziranma-huishou/PC端使用手册.html) · [按键速查](docs/PC端使用手册.md#p12) | [电脑 PDF · 12 页](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/main/docs/PC端使用手册.pdf) |

[教学首页](https://yixiaomoya.github.io/mortis-ziranma-huishou/) · [分课目录](docs/README.md) · [手机和电脑合订 PDF](docs/手机和电脑·墨然码合订手册.pdf) · [下载离线教程包](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/main/docs/墨然码·双端跟打手册.zip)

第一次用？切到中文「回首模式」，打 `nh`，看到「你好」高亮就按空格。手册从这个词开始，带你练习补韵、补调、局部改错和分段选词。网页版可以逐步演示，PDF 适合离线阅读和打印。

[安装与检查](docs/README.md#p2) · [连续输入](docs/README.md#p6) · [自然码键位图](docs/README.md#p10) · [按键速查](docs/README.md#p12)

**先打整词声母，候选不够准再回到首字补韵。** 以「计算机」为例，自然码逐字打是 `ji sr ji`。墨然码先输入 `jsj`，看到目标就选；没看到就接着打 `iri`，得到 `jsjiri`。两步之间不用按空格。

墨然码是基于 Rime 的自然码双拼方案，全称「墨提斯·自然码·回首」（Mortis·自然码·回首）。名字取「蓦然回首」的谐音。想按字打时，可在同一方案切到普通双拼。

## 下载与安装

**手机新版：数字 1–5 依次补一、二、三、四、轻声，点词或空格确认。** PC 仍用标点补调、数字选词。

**手机双拼：墨然码、归鹤码、回音码、循道码** 的 PE 方案包均可直接导入 [CyIME 主项目（官方版）](https://github.com/Cyletix/CyIME)。**不需要安装插件，也不需要改版或分支版 CyIME。** 请按下表选择键位，下载对应的 ZIP。

| 平台 | 安装包 | 使用说明 |
|---|---|---|
| Windows · 小狼毫 | [墨然码 PC 0.1.26 · ZIP](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/v0.1.26/mortis-ziranma-huishou-0.1.26.zip) | [安装步骤](#windows-安装) · [完整说明](package/README.md) · [版本记录与校验](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/v0.1.26) |
| Android · CyIME 中文 26 键 | [墨然码 PE 0.1.12 · ZIP](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.12/mortis-ziranma-huishou-PE-0.1.12.zip) | [手机安装与配置](PE/README.md) · [完整说明](PE/package/mortis_pe_docs/手机使用说明.md) · [版本记录与校验](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/pe-v0.1.12) |

**电脑解压复制，手机直接导入 ZIP。** 不要把 GitHub 自动生成的 Source code 当安装包。两端独立计版。下载后可用相应 Release 的 `SHA256SUMS.txt` 校验。

### Android · 按双拼键位选择

四套双拼均使用数字补调，使用 **CyIME 中文 26 键**。先选自己习惯的键位，再试打「计算机」：声母都是 `jsj`，「算」的韵母按所选键位补 `r`、`c` 或 `t`。

| 双拼键位 · 方案说明 | 直接导入 ZIP | 计算机 | 更新与校验 |
|---|---|---|---|
| 自然码 · [墨然码](PE/README.md) | [PE 0.1.12](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.12/mortis-ziranma-huishou-PE-0.1.12.zip) | `jsjiri` | [发布页](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/pe-v0.1.12) |
| 小鹤双拼 · [归鹤码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/flypy-pe) | [PE 0.1.8](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/flypy-pe-v0.1.8/mortis-flypy-PE-0.1.8.zip) | `jsjiri` | [发布页](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/flypy-pe-v0.1.8) |
| 拼音加加 · [回音码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/pyjj-pe) | [PE 0.1.5](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pyjj-pe-v0.1.5/mortis-pyjj-PE-0.1.5.zip) | `jsjici` | [发布页](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/pyjj-pe-v0.1.5) |
| 首道双拼 · [循道码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/xundao-pe) | [PE 0.1.6](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/xundao-pe-v0.1.6/mortis-xundao-PE-0.1.6.zip) | `jsjiti` | [发布页](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/xundao-pe-v0.1.6) |

**[墨然回首 · 通用改键 0.1.13（可选）](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.12/mortis-pe-config-0.1.13.xipk)**　四套 PE 共用，安装一次即可。插件设置中选择功能和新键，生成七位改键码，在目标方案逐键输入并核对，按 `y` 应用或 `n` 取消。只改当前方案。

**安装步骤：** 确认 CyIME 自带的雾凇拼音能输入中文，直接导入所选的完整 ZIP，重新部署并切到对应方案，再用表中的编码试打「计算机」。各包自带离线配置页和手机说明，个人配置、学习、固定和自造词按方案分开。

四套方案均支持雾凇扩词、自定义短语、辅助码、模糊音、纠错与隐身模式，继承宿主 T9、CyLM 配置，支持可选万象语法模型。模型不随包分发，实际重排取决于宿主。方向键默认只做原生导航，不参与编码。

> **从旧版升级：** 先备份个人数据，主键盘输入 `bu3` 试「补」，不用独立数字面板。`!` 锁字、`@` 分段、`+` 追加声母，`L` 不再锁字，`QWERT` 和 `67890` 不再补调。`[]` 移动声母，`{}` 取首尾字。早期「回首码」的数据不会自动迁入循道码。全拼用户请看[全复码下载](#其他方案与旧版)。

## 先试三种打法

以下以自然码为例。标点补调示例按 **PC** 编写，PE 依次用 `1 2 3 4 5` 替代五个调键。

| 目标 | 只打声母 | 回首补全 | 普通自然码 |
|---|---|---|---|
| 还行 | `hx` | `hxly` | `hlxy` |
| 补上 | `bu` | `buuh` | `buuh` |
| 中国 | `vg` | `vgso` | `vsgo` |
| 计算机 | `jsj` | `jsjiri` | `jisrji` |
| 人工智能 | `rgvn` | `rgvnfsig` | `rfgsving` |

自然码的 `v`、`i`、`u` 分别代表 zh、ch、sh。默认使用回首；中文状态下用 `Ctrl+\` 在回首和普通自然码间切换。具体候选位置会受词库、学习和模型影响。

### 锁定、定位与补码

- **明确词长**：`jsj!` 或 `jsj` 后按 `Tab`，把已有三个字母都视为声母；普通双拼模式也能这么做。单字 PC 试 `b!u/`，PE 试 `b!u3` → 补。
- **用大写划分声韵**：`jsJiri`、`JSJiri`、`JsJiri` 都能定位到三个声母。未明确锁定时，后一个大写可重划边界。已有韵母且大写能匹配该位用户辅助码前缀时，优先补辅助码。先按 `!` 可以消除歧义。
- **按位置补码**：编码栏的 `〔〕` 指向当前音节。小写补韵，大写补个人辅助码。韵母、声调各一个；重复输入同类时顺延到下一可用位置，焦点随之移动。逐字补「计算机」的韵母和 4、4、1 声，手机用 `jsj!i4r4i1`，电脑用 `jsj!i.r.i'`。
- **改中间一个字**：`jsj!iri[` 选中第二位，退格后显示 `ji 〔s〕 ji 锁3字`。再打 `r` 回填第二位，无需重打首尾。

**默认退格只看当前声母，后补的先删。** 移位不算输入，辅助码一次删一个字母。若为「算」配置了 `sz`，输入 `jsj!]SZ.r` 先删 `r`，输入 `jsj!]r.SZ` 先删 `Z`。当前位置没有补码时向前找有内容的位置。想连移位、分段等操作也依次撤销，在配置页开启「退格撤销上一步」（`backspace_undo 1`，默认关闭）。

### 何时会自动上屏？

**未锁定不顶屏。** `jsjirin` 保持整串，可退格或按原码提交。取消了未锁定输入的 32 字母截断；超过检索范围或补调后继续输入字母时保留原码。查词、锁定与分段仍最多 16 个音节。

**已锁定、选中末位、末位已有韵母、存在有效高亮候选**时，下一枚小写字母才提交高亮候选，并作为下一词的首键。`jsJiri` 暂不提交，接着打 `n` 才顶屏；`jsj!]]in` 前两位缺韵也可以顶屏。`jsj!iri]` 已回到首位，继续输入不会顶屏。分段中、手动确认、无有效候选或开启「第二韵母改补辅助码」时不顶屏。

### 分段选词与追加声母

输入 `rgvn!@7fs`，选择「人工」；再输入 `.ig`（PE 用 `4ig`），选择「智能」。第一段暂存，最后一段确认后才整词上屏。如果开始只打了 `rgv`，用 `rgv!@7fs` 选「人工」后再打 `+n+`，就能给余下的 `v n` 继续补码。学习开启时，可记录已确认的组合。

## 默认按键

**方向键修复**：未组码时，四个方向键及其 Shift、Ctrl、Alt 组合交还应用。组码时默认由 Rime 处理候选和光标导航。左右键不再误输 `q`、`s` 或触发顶功。声母定位仍用 `()` 或 `[]`。

| 操作 | 按键 |
|---|---|
| 确认中文 / 选当前页候选 | 空格 / PC 用 `1` 至 `5`，PE 直接点词 |
| 只提交编码，不提交显示提示 | `Enter` 或半角 `~`；手机软回车被接管时用 `~` |
| 锁定声母 / 分段 | `!` 或 `Tab` / `@` 或 `Shift+Tab` |
| 上、下一个声母 | `(`、`)` 或 `[`、`]` |
| 取高亮词首字、尾字 | `{`、`}` |
| 一声、二声、三声、四声、轻声 | PC：`'`、`;`、`/`、`.`、`,`；PE：`1`、`2`、`3`、`4`、`5` |
| 分段范围 1、2、3 字 / 缩小、扩大 | `6`、`7`、`8` / `9`、`0` |
| 分段追加声母 / 结束追加 | `+` / 再按 `+` 或锁定键 |
| 移动高亮 / 翻页 | `↑`、`↓` / `-`、`=` 或 `PageUp`、`PageDown` |
| 删除 / 取消整串 | `Backspace` / `Esc` |
| 固定或取消固定回首候选 / 合并刚确认的两词 | `Ctrl+;` / 空码 `Ctrl+j` |

例如 `jsJiri` 按原码键得到 `jsJiri`，不会带「声母」「双拼」等提示。锁定、移位和分段命令不作为正文。全部快捷键以宿主实际送给引擎的键为准。

<a name="安装"></a>
## Windows 安装

1. 使用带 [librime-lua](https://github.com/hchunhui/librime-lua)、支持 `@*` 模块加载的[小狼毫](https://github.com/rime/weasel)。从菜单打开用户文件夹，先备份个人数据和配置。安装不需要 Python。
2. 从 ZIP 按相对路径复制五项：根目录两个 `.schema.yaml` 和一个 `.lex`，以及 `lua/mortis_ziranma_huishou.lua`、`icons/mortis_mo.ico`。不要覆盖整个目录。
3. 在 `default.custom.yaml` 的 `patch` 下把以下两项加入已有方案列表。已有对应入口就不必再加；没有自定义列表时可用以下示例：

```yaml
patch:
  "schema_list/+":
    - schema: mortis_ziranma_huishou
    - schema: mortis_ziranma_huishou_vertical
```

4. 重新部署，按 `F4` 选择「墨然回首·横排」或「墨然回首·竖排」，必要时翻页。两入口共用个人数据。参阅[旧标识迁移](package/README.md#旧标识迁移与目录示例)及[横竖排切换](package/layouts/README.md)。

## 配置与词库

用浏览器打开 ZIP 中的 `墨然配置.html`（[PC 源码](package/墨然配置.html) · [PE 源码](PE/package/mortis_pe_docs/墨然配置.html)）。每个功能可用空格分隔多个快捷键。导出的 `mortis_ziranma_huishou.settings.txt` 或 `mortis_ziranma_huishou_pe.settings.txt` 与对应方案文件同级，重新部署后切回方案。

- **辅助码**默认空白。每行一个字和字母串，如 `计 yj`，可以一字多码、按前缀筛选。开启「第二韵母改补辅助码」后，`jsj!iyj` 将 `yj` 补给「计」，用 `]` 再移到「算」。默认关闭。
- **模糊音与纠错**有 11 组近音和邻键、换位、漏键、多键四类。未锁定的短串可追加带标记的候选；锁定和分段坚持精确约束。手动项默认关闭，手机端还可[跟随可识别的 CyIME 设置](PE/README.md)。
- **PC 词库**默认用本地词表。要接入万象、雾凇或其他兼容译器，先安装相应词典、依赖及可选模型，再用配置页生成对应布局的补丁。已有同名补丁请合并，不要覆盖。支持宿主可用的拼音词典和语法模型，不直接读取任意模型格式。

## 个人数据

学习次数、固定项、自造词分别保存在方案前缀下的 `.count-字母.txt`、`.pins.txt`、`.words.txt`，配置和个人辅助码也可能包含私人内容。**都是明文，请勿上传。** 迁移、重置或回退前请退出前端并备份。暂停学习不会抹掉既有记录，也不代替宿主隐私开关。详见[个性化和数据](package/README.md#个性化和数据)。

## 其他方案与旧版

归鹤码、回音码、循道码与墨然码 PE 0.1.12 使用同一套操作规则。点击版本号直接下载方案 ZIP，键位表和升级步骤见各自的手机说明。全复码仍按原分支规则使用。[返回下载区](#下载与安装)

| 平台 | 分支 | 下载 | 使用说明 |
|---|---|---|---|
| Android · 小鹤双拼 | [归鹤码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/flypy-pe) | [PE 0.1.8](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/flypy-pe-v0.1.8/mortis-flypy-PE-0.1.8.zip) | [手机说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/flypy-pe/package/mortis_flypy_pe_docs/手机使用说明.md) · [发布与校验](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/flypy-pe-v0.1.8) |
| Android · 拼音加加 | [回音码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/pyjj-pe) | [PE 0.1.5](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pyjj-pe-v0.1.5/mortis-pyjj-PE-0.1.5.zip) | [手机说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pyjj-pe/package/mortis_pyjj_pe_docs/手机使用说明.md) · [发布与校验](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/pyjj-pe-v0.1.5) |
| Android · 首道双拼 | [循道码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/xundao-pe) | [PE 0.1.6](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/xundao-pe-v0.1.6/mortis-xundao-PE-0.1.6.zip) | [手机说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/xundao-pe/package/mortis_xundao_pe_docs/手机使用说明.md) · [发布与校验](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/xundao-pe-v0.1.6) |
| Android · 全拼回首 | [全复码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pe) | [PE 0.1.2](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/quanfu-pe/全复码-PE-0.1.2.zip) | [手机说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/quanfu-pe/package/mortis_quanfu_pe_docs/手机使用说明.md) |
| Windows · 全拼回首 | [全复码](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pc) | [PC 0.1.3](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/quanfu-pc/全复码-PC-0.1.3.zip) | [安装与按键](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/quanfu-pc/package/mortis_quanfu_docs/README.md) |

**历史资料（非当前安装包）**

[旧版图文手册 PDF](docs/墨然回首·使用手册.pdf) · [CJIME 时代的 PE 0.1.2](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/pe-v0.1.2) · [PC 0.1.20](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/v0.1.20) · [全部发布记录](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases)。旧手册保留作历史资料，当前按键请以本版为准。

## 构建与验证

在干净副本中使用 Python 3.10+。PC 构建会重写词表、生成竖排方案并覆盖本地同名 ZIP。测试使用与 Python 架构匹配、含 Lua 的 Windows `rime.dll`，可通过 `RIME_DLL` 指定。手机独立构建见 [PE 文档](PE/README.md#独立构建)。

```sh
python -m pip install --target deps jieba==0.42.1 pypinyin==0.55.0
python -m pip install PyYAML
python build.py
python test.py
```

Windows 横竖排已做部署和实装副本回归。PE 使用 CyIME 安装包的词典资源在隔离 Rime 环境中验证；这不等于 Android 触屏、手势或专属模型实际重排验证。反馈请附宿主版本、方案版本、输入模式、按键顺序和实际结果，隐去个人内容。

## 方案与数据致谢

作者：**逸筱墨**。感谢周志农的自然码双拼、佛振（Gong Chen）的 Rime 自然碼雙拼、谭淞宸的冰雪四拼与冰雪三拼；感谢 jieba、pypinyin 及读音数据上游，Rime、librime-lua、小狼毫、雾凇与万象项目，以及提供兼容材料和试打反馈的朋友。

- 感谢 [onlyjco（CJIME）](https://github.com/onlyjco/CJIME) 为早期 PE 方案提供 Android 输入环境，让我们得以验证数字选词和键盘布局。
- 感谢 [Cyletix（CyIME 主项目）](https://github.com/Cyletix/CyIME) 对外部输入方案的支持，让用户可以直接导入 PE 方案包。
- 感谢 [iyekusaLumin（CyIME 共存增强分支）](https://github.com/iyekusaLumin/CyIME) 在按键转发和方案配置管理方面的适配工作。

[完整致谢与许可边界](CREDITS.md) · [桌面词表溯源](package/SOURCES.md) · [手机词表溯源](PE/package/mortis_pe_docs/SOURCES.md)

Copyright © 2026 逸筱墨 · QQ：2968562011。项目自有代码和文档采用 [MIT 许可证](LICENSE)。第三方作品保留各自权利与许可。
