# 墨然码 PE 0.1.10 · CyIME 中文 26 键

**方向键修复**：未组码时，四个方向键及其 Shift、Ctrl、Alt 组合交还应用。组码时默认由 Rime 处理候选和光标导航。左右键不再误输 `q`、`s` 或触发顶功。声母定位仍用 `()` 或 `[]`。

**[下载方案 ZIP](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.10/mortis-ziranma-huishou-PE-0.1.10.zip)** · [版本说明与校验文件](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/pe-v0.1.10) · [手机使用说明](package/mortis_pe_docs/手机使用说明.md) · [双端示例与按键表](../README.md#默认按键)

先输入 `jsj`，看到「计算机」就点选。若还没看到，接着打 `iri`。不需要先装插件，不需要下载另一份模型，也不用切换到旧的数字行方案。

## 先导入一个 ZIP

1. **先备份。** 若装过旧版「墨然回首支持」等增强，请先用原插件恢复其对墨然码的补丁，再停止对本方案的管理，避免两个处理器抢键。不要删除其他方案、整个键盘设置或个人词库。
2. 确认 [CyIME](https://github.com/Cyletix/CyIME) 的雾凇拼音能输入中文。在已安装方案的导入入口选上面的 **PE ZIP 原包**，不要选源码 ZIP、PC 包、插件或解压后的单个文件。
3. 重新部署，切到中文 26 键「墨然回首·PE」。新版只保留 `mortis_ziranma_huishou_pe`，若仍看到旧的无注释、数字行等入口，请切回主入口并取消旧项。实体键盘与软键盘能否触发同一个按键取决于前端。
4. 试打 `jsJiri`、`b!u/`，再用半角 `~` 试原码提交。若输入变成独立标点，先核对是否在组码、键盘是否发送半角按键，以及是否有旧插件或手势直接提交文本。

**从 CJIME 迁移**：主方案 ID 保持不变，但不同 App 的用户目录不共享。先备份以 `mortis_ziranma_huishou_pe` 开头的个人设置、学习、固定和造词文件，退出前端后按需迁移。不要把旧 `xime.custom.yaml`、旧插件补丁或宿主缓存一同搬进来。要继续使用 CJIME，请参阅[旧版说明](https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.2/PE/README.md)。

## 常用场景

| 想做什么 | 试打 |
|---|---|
| 普通双拼中临时回首 | 打 `jsj!`，三个字母都变为声母，再打 `iri`。用 `Ctrl+\` 或方案开关切换输入模式。 |
| 换一个字补韵 | `jsj!iri[` 选第二位；退格只删第二位的 `r`，再按 `r` 回填。`()` 和 `[]` 都能前后移位。 |
| 补声调 | 半角 `' ; / . ,` 依次是一、二、三、四、轻声。`jsj!i.r.i'` 对应「计算机」。`QWERT`、`67890` 不再补调；`L` 不再锁字。 |
| 分两次选「人工智能」 | 打 `rgvn!@7fs` 选「人工」，打 `.ig` 选「智能」。只在最后一段确认后上屏。 |
| 改分段范围 | `6`、`7`、`8` 选 1、2、3 个声母，`9` 缩小、`0` 扩大。分段时仍可补码；`+` 开始追加声母，再按 `+` 或 `!` 返回。 |
| 确认或直接上屏 | 点选或用 `1–5` 选号，空格确认高亮，`{}` 分别取首尾字。`Enter` 或 `~` 提交编码；若软回车被宿主接管，请用半角 `~`。 |

`Tab` 同 `!` 锁定，`Shift+Tab` 同 `@` 分段。末大写字母可标出声母边界，例如 `JsJiri`。显式锁定后大写补辅助码，小写补韵。声明可用的按键不等于每个手机面板都会转发；建议使用主键盘数字行。

**退格**默认按当前声母内的实际输入顺序倒着删，移位不算补码。给「算」设 `sz` 后，`jsj!]SZ.r` 先删韵母 `r`，而 `jsj!]r.SZ` 先删 `Z`。要恢复连移位、分段一起撤销，打开「退格撤销上一步」。

**顶功**只在已锁定、焦点在末位、末位已有韵母并且有可上屏候选时触发。`jsjirin` 未锁，不自动上屏；`jsJirin` 的 `n` 会提交高亮并开始新词，前面缺韵也可以。手动确认、分段、第二韵母改作辅助码时不顶屏。未锁定可以继续输入长串，查词、锁定与分段最多 16 个音节。

## 不装插件怎样配置？

使用浏览器打开 ZIP 内 `mortis_pe_docs/墨然配置.html`（[查看源码](package/mortis_pe_docs/墨然配置.html)），目标选 PE。可以另解压一份取出配置页，安装时仍选完整 ZIP。

- 每项可用空格分隔多个键；不要把同一键分给两个功能。实际生效范围以宿主送键为准。
- 辅助码表初始为空。例如填入 `计 yj`，应用后可打 `jsj!YJ`。一个字可有多行。打开「第二韵母改补辅助码」后，`jsj!iyj` 就把 `yj` 当作第一字辅助码，需要手动移位再补下一个韵。该选项默认关闭。
- 下载 `mortis_ziranma_huishou_pe.settings.txt`，放入 CyIME 的 Rime 用户目录，与方案同级，再部署并切回。若无法直接管理目录，可将设置文件加入一份方案 ZIP 的根目录后重新导入，保留原目录结构。不要分享含私人码表的包。

## 可选插件与宿主版本

[墨然码 · 按键与配置 0.1.10（XIPK）](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.10/mortis-ziranma-huishou-CyIME-0.1.9.xipk) 是单独的工具插件，ID 为 `io.mortis.ziranma.cykeys`。**只在需要时使用。** 先装方案，再从插件管理安装 XIPK。可启用按键路由、粘贴完整配置、交换上一份配置或查看模型文件状态。应用会写入设置、保存上一份并请求部署；配置草稿不会自动生效。备份只针对设置，不是完整的词库备份。

插件声明最低宿主版本 `1.16.14`，还需要 `host.rime` 的读写、部署和按键路由接口。**版本号本身不保证支持。** [iyekusaLumin/CyIME](https://github.com/iyekusaLumin/CyIME) 是基于 [Cyletix 官方项目](https://github.com/Cyletix/CyIME) 的非官方共存增强分支，宿主接口、包名、签名及数据目录见[分支说明](https://github.com/iyekusaLumin/CyIME/blob/34a368216b716f66475ba5443a897c1024fa8479/README.md)。本项目插件不是其旧版「墨然回首支持」，不要让两个插件同时接管墨然码。插件可访问 Rime 用户目录，请只安装可信来源的文件。

## 模糊音、纠错与模型

- 配置页可逐项勾选 11 组模糊音和邻键、换位、漏键、多键纠错。未锁定时，精确候选优先；本地近音扩展最多处理 16 个字母，纠错至少 3 个字母，每次只尝试一处变化。锁定及分段不走这条扩展路径。
- `cy_follow 1` 默认开启。按组优先使用页面明确勾选项，再看可选的 `mortis_ziranma_huishou_pe.host.txt`，最后只读 `double_pinyin_flypy.custom.yaml`、`rime_ice.custom.yaml` 中完整的 `# BEGIN CYIME SPELLING` 至 `# END CYIME SPELLING` 受管段。只能跟随能识别的规则和明确的开关，不读取 Android 私有偏好。想完全手动控制时关闭跟随，重新部署并切回。
- 扩词使用宿主雾凇、用户短语和脚本译器，引用 `t9`、`cylm` 和可选的万象语法参数。模型由宿主下载安装和切换。若想比较效果，切换「仅本地核心」。未安装可选模型仍可查词；文件存在不代表该模型已参与当前候选排序。
- 学习、固定、造词和设置保存在不同的明文文件。请勿公开个人数据。「暂停学习」不替代宿主隐私设置。回退请保留本版备份并换回完整旧包，不要混用新旧 Lua、方案和词表。

## 独立构建

从 `PE/` 运行，构建只需要本目录的冻结词表、源码和许可；不用先构建 PC。测试需要 Python 3.10+、PyYAML、含 Lua 的 Windows Rime（可设置 `RIME_DLL`）及兼容的 CyIME APK。

```sh
python build.py
python test.py "CyIME.apk"
python cyime/build.py
python cyime/test.py
```

PE 无插件方案已用 CyIME 1.16.14 共存版 APK 中的资源做 Windows 隔离引擎测试。插件另做模拟宿主接口测试。均不代替 Android 全新导入、覆盖升级、触屏、软回车及专属模型重排验证。反馈时请附宿主来源与版本、入口、按键、手势和预期结果，不要附私人配置。

[项目与完整致谢](../CREDITS.md) · [手机词表来源与许可](package/mortis_pe_docs/SOURCES.md) · [作者：逸筱墨 · MIT](../LICENSE) · [返回首页](../README.md)
