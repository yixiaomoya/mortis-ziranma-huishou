# 墨然回首 · 墨然码

**墨然码 QQ 群：`1017940721`**

## 下载与安装

**先打声母，再按字补韵。** 自然码输入 `jsj`，没看到「计算机」就继续打 `iri`。四套手机双拼现已支持超过 16 字的整句候选，修复长句末位大写漏键，并改进上下文排序。

| 平台与键位 | 下载 | 试打「计算机」 / 改键码 | 说明 |
|---|---|---|---|
| Windows · 自然码 | [墨然码 PC 0.1.27](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/v0.1.27/mortis-ziranma-huishou-0.1.27.zip) | `jsjiri` | [使用说明](package/README.md) |
| CyIME · 自然码 | [墨然码 PE 0.1.15](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.15/mortis-ziranma-huishou-PE-0.1.15.zip) | `jsjiri` | [使用说明](PE/README.md) |
| CyIME · 小鹤双拼 | [归鹤码 PE 0.1.13](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/flypy-pe-v0.1.13/mortis-flypy-PE-0.1.13.zip) | `jsjiri` | [使用说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/flypy-pe) |
| CyIME · 拼音加加 | [回音码 PE 0.1.8](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pyjj-pe-v0.1.8/mortis-pyjj-PE-0.1.8.zip) | `jsjici` | [使用说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/pyjj-pe) |
| CyIME · 首道双拼 | [循道码 PE 0.1.9](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/xundao-pe-v0.1.9/mortis-xundao-PE-0.1.9.zip) | `jsjiti` | [使用说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/xundao-pe) |
| Windows · 全拼 | [全复码 PC 0.1.4](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/quanfu-pc-v0.1.4/mortis-quanfu-PC-0.1.4.zip) | `jsj ⇥ i ⇥ uan ⇥ i` | [使用说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pc) |
| CJIME V2.8 · 全拼 | [全复码 PE 0.1.3](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/quanfu-pe-v0.1.3/mortis-quanfu-PE-0.1.3.zip) | `jsjLiLuanLi` | [使用说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/tree/quanfu-pe) |
| CyIME · 四套双拼共用 | [通用改键 0.1.16](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.15/mortis-pe-config-0.1.16.xipk) | `mpeadou` | [使用说明](PE/通用改键/README.md) |

**安卓双拼升级**：先备份个人设置、改键、造词和学习记录。使用原版 [CyIME 1.16.14](https://github.com/Cyletix/CyIME) 的默认中文 26 键，确认内置雾凇可用，导入完整 ZIP 并等待部署。覆盖同版本后请保存正在编辑的内容，重启 CyIME 并核对当前方案，不要清除数据。墨然选「墨然码 PE 0.1.15 正式版」，其余三套选对应「标准26键」。墨然启用独立的 gen2 入口和 `mortis_ziranma_pe_gen2` 前缀，不自动继承 0.1.13 的按键或数字补调状态。旧入口可保留供回退，请勿覆盖旧数据。

**数字键与上一版不同**：默认 `1–5` 选号，`b!u/` 找「补」。要继续用数字补调，在中文空码逐键打 `mpetone`，显示「启用」后按 `y`，退格退出，再试 `bu3`。若提示「恢复原键位」，按 `n` 即可保持数字补调。若只见普通中文候选，先核对入口和部署，不要盲按 `y`。

**插件可选**：四套双拼只安装一次通用改键，原 ID 更新。支持墨然 gen2 和旧标准版，按需手动登记按键；设置页生成七字母码后仍需在目标方案确认。全复码不使用此插件。

**电脑**：[小狼毫安装步骤](#windows-安装)。全复码示例中 ⇥ 代表 Tab。下载 [Releases](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases) 附件而非 Source code，用同页 `SHA256SUMS.txt` 核对。

## 跟打手册（按编写版本保留）

| 设备 | 在线阅读 | 互动跟打 | 下载手册 |
|---|---|---|---|
| 安卓手机 · CyIME · 数字补调练习 · 0.1.12 | [PE端使用手册](docs/PE端使用手册.md) | [手机教程](https://yixiaomoya.github.io/mortis-ziranma-huishou/PE端使用手册.html) · [通用改键](docs/PE端使用手册.md#p13) | [手机 PDF · 13 页](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/main/docs/PE端使用手册.pdf) |
| Windows 电脑 · 小狼毫 · 0.1.26 | [PC端使用手册](docs/PC端使用手册.md) | [电脑教程](https://yixiaomoya.github.io/mortis-ziranma-huishou/PC端使用手册.html) · [按键速查](docs/PC端使用手册.md#p12) | [电脑 PDF · 12 页](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/main/docs/PC端使用手册.pdf) |

[教学首页](https://yixiaomoya.github.io/mortis-ziranma-huishou/) · [分课目录](docs/README.md) · [手机和电脑合订 PDF](docs/手机和电脑·墨然码合订手册.pdf) · [下载离线教程包](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/main/docs/墨然码·双端跟打手册.zip)

第一次用？切到中文「回首模式」，打 `nh`，看到「你好」高亮就按空格。手册从这个词开始，带你练习补韵、补调、局部改错和分段选词。网页版可以逐步演示，PDF 适合离线阅读和打印。

[安装与检查](docs/README.md#p2) · [连续输入](docs/README.md#p6) · [自然码键位图](docs/README.md#p10) · [按键速查](docs/README.md#p12)

**先打整词声母，候选不够准再回到首字补韵。** 以「计算机」为例，自然码逐字打是 `ji sr ji`。墨然码先输入 `jsj`，看到目标就选；没看到就接着打 `iri`，得到 `jsjiri`。两步之间不用按空格。

墨然码是基于 Rime 的自然码双拼方案，全称「墨提斯·自然码·回首」（Mortis·自然码·回首）。名字取「蓦然回首」的谐音。想按字打时，可在同一方案切到普通双拼。

## 先试三种打法

以下是自然码示例。手机和电脑默认均用标点补调；手机切换到数字补调后，用 `1 2 3 4 5` 替代五个调键。

| 目标 | 只打声母 | 回首补全 | 普通自然码 |
|---|---|---|---|
| 还行 | `hx` | `hxly` | `hlxy` |
| 补上 | `bu` | `buuh` | `buuh` |
| 中国 | `vg` | `vgso` | `vsgo` |
| 计算机 | `jsj` | `jsjiri` | `jisrji` |
| 人工智能 | `rgvn` | `rgvnfsig` | `rfgsving` |

自然码的 `v`、`i`、`u` 分别代表 zh、ch、sh。默认使用回首；中文状态下用 `Ctrl+\` 在回首和普通自然码间切换。具体候选位置会受词库、学习和模型影响。

### 锁定、定位与补码

- **明确词长**：`jsj!` 或 `jsj` 后按 `Tab`，把已有三个字母都视为声母；普通双拼模式也能这么做。单字默认试 `b!u/`，手机数字补调模式试 `b!u3` → 补。
- **大写定位**：手机在补韵前用首个大写结束声母，例如 `jsJiri`。首键大写会锁定单字。要明确词长再补辅助码，请先按 `!`。电脑端规则见[使用说明](package/README.md)。
- **按位置补码**：编码栏的 `〔〕` 指向当前音节。小写补韵，大写补个人辅助码。韵母、声调各一个；重复输入同类时顺延到下一可用位置，焦点随之移动。逐字补「计算机」的韵母和 4、4、1 声，手机数字补调时用 `jsj!i4r4i1`，默认用 `jsj!i.r.i'`。
- **改中间一个字**：`jsj!iri[` 选中第二位，退格后显示 `ji 〔s〕 ji 锁3字`。再打 `r` 回填第二位，无需重打首尾。

**默认退格只看当前声母，后补的先删。** 移位不算输入，辅助码一次删一个字母。若为「算」配置了 `sz`，输入 `jsj!]SZ.r` 先删 `r`，输入 `jsj!]r.SZ` 先删 `Z`。当前位置没有补码时向前找有内容的位置。想连移位、分段等操作也依次撤销，在配置页开启「退格撤销上一步」（`backspace_undo 1`，默认关闭）。

### 何时会自动上屏？

**未锁定不顶屏。** 回首模式长声母串没有整词时可选「前段」，只提交选中的前缀，其余声母保留。电脑端显式锁定和分段每次最多 16 个音节；手机新版可锁定更长的串，分段默认窗口为 16 个音节。

**已锁定、选中末位、末位已有韵母、存在有效高亮候选**时，下一枚小写字母才提交高亮候选，并作为下一词的首键。`jsJiri` 暂不提交，接着打 `n` 才顶屏；`jsj!]]in` 前两位缺韵也可以顶屏。`jsj!iri]` 已回到首位，继续输入不会顶屏。分段中、手动确认、无有效候选或开启「第二韵母改补辅助码」时不顶屏。

### 分段选词与追加声母

输入 `rgvn!@7fs`，选择「人工」；再输入 `.ig`（手机数字补调时用 `4ig`），选择「智能」。第一段暂存，最后一段确认后才整词上屏。如果开始只打了 `rgv`，用 `rgv!@7fs` 选「人工」后再打 `+n+`，就能给余下的 `v n` 继续补码。学习开启时，可记录已确认的组合。

## 默认按键

**方向键修复**：未组码时，四个方向键及其 Shift、Ctrl、Alt 组合交还应用。组码时默认由 Rime 处理候选和光标导航。左右键不再误输 `q`、`s` 或触发顶功。声母定位仍用 `()` 或 `[]`。

| 操作 | 按键 |
|---|---|
| 确认中文 / 选当前页候选 | 空格或点词 / 默认 `1–5`，手机数字补调时用 `Ctrl+1–5` |
| 只提交编码，不提交显示提示 | `Enter` 或半角 `~`；手机软回车被接管时用 `~` |
| 锁定声母 / 分段 | `!` 或 `Tab` / `@` 或 `Shift+Tab` |
| 上、下一个声母 | `(`、`)` 或 `[`、`]` |
| 取高亮词首字、尾字 | `{`、`}` |
| 一声、二声、三声、四声、轻声 | 默认：`'`、`;`、`/`、`.`、`,`；手机数字补调：`1`、`2`、`3`、`4`、`5` |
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

用浏览器打开 ZIP 中的 `墨然配置.html`（[PC 源码](package/墨然配置.html) · [PE 源码](PE/package/mortis_ziranma_pe_gen2_docs/墨然配置.html)）。每个功能可用空格分隔多个快捷键。导出的 `mortis_ziranma_huishou.settings.txt` 或 `mortis_ziranma_pe_gen2.settings.txt` 与对应方案文件同级，重新部署后切回方案。

- **辅助码**：墨然内置自然码辅助表。`b!u/YB` 给同一个字补韵、三声和形码，查「补」。可用 `:` 引导小写形码，个人码按字覆盖内置码。
- **模糊音**：锁字和分段也能用，近音轻微降权参与混排。打开 z/zh 后试 `zg!so` 找「中国」。手机跟随时请在 CyIME 勾选「模糊音也用于双拼」，部署后切回。手动配置的组别优先。
- **PC 词库**默认用本地词表。要接入万象、雾凇或其他兼容译器，先安装相应词典、依赖及可选模型，再用配置页生成对应布局的补丁。已有同名补丁请合并，不要覆盖。支持宿主可用的拼音词典和语法模型，不直接读取任意模型格式。

## 个人数据

学习次数、固定项、自造词分别保存在方案前缀下的 `.count-字母.txt`、`.pins.txt`、`.words.txt`，另请备份 `.options.txt`、`.settings.txt` 及手机 `.pe-bindings.txt`、`.digit-mode.txt`。配置和个人辅助码也可能包含私人内容。**都是明文，请勿上传。** 迁移、重置或回退前请退出前端并备份。暂停学习不会抹掉既有记录，也不代替宿主隐私开关。详见[个性化和数据](package/README.md#个性化和数据)。

## 其他方案与旧版

全复码按全拼规则独立维护，电脑用 Tab 分韵，手机用 L 分韵、F 分段。见[下载与安装](#下载与安装)。

**历史资料（非当前安装包）**

[旧版图文手册 PDF](docs/墨然回首·使用手册.pdf) · [CJIME 时代的 PE 0.1.2](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/pe-v0.1.2) · [PC 0.1.20](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/v0.1.20) · [全部发布记录](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases)。旧手册保留作历史资料，当前按键请以本版为准。

## 构建与验证

在干净副本中使用 Python 3.10+。PC 构建会重写词表、生成竖排方案并覆盖本地同名 ZIP。测试使用与 Python 架构匹配、含 Lua 的 Windows `rime.dll`，可通过 `RIME_DLL` 指定。手机独立构建见 [PE 文档](PE/README.md#本地构建)。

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

[完整致谢与许可边界](CREDITS.md) · [桌面词表溯源](package/SOURCES.md) · [手机词表溯源](PE/package/mortis_ziranma_pe_gen2_docs/SOURCES.md)

Copyright © 2026 逸筱墨 · QQ：2968562011。项目自有代码和文档采用 [MIT 许可证](LICENSE)。第三方作品保留各自权利与许可。
