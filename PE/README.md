# 墨然回首·PE 0.1.12｜CyIME 1.16.14

**[下载 墨然码 PE 0.1.12 · 自然码](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.12/mortis-ziranma-huishou-PE-0.1.12.zip)**　｜　[版本与校验](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/pe-v0.1.12)　｜　[墨然回首 · 通用改键 0.1.13（可选）](https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.12/mortis-pe-config-0.1.13.xipk)

备份个人设置和学习记录，确认内置雾凇可用。方案管理中导入「墨然码-PE-0.1.12.zip」，部署并选择中文 26 键「墨然回首·PE」。不更换键盘和皮肤，不需要安装其他方案。

- 还行 `hxly`，计算机 `jsjiri`，普通双拼 `jisrji`。回首先打整词声母，再依次补韵。声母末位大写可定位。锁定 !，移位 [ ]，分段 @，追加 +。退格删当前位最近补入的一键。
- 主键盘数字 1–5 依次补一、二、三、四、轻声。试 `bu3`（补）、`hxly22`（还行）、`jsjiri441`（计算机）。空码数字照常。点词或空格确认，外接键盘可用 Ctrl+1 至 Ctrl+5 选号。独立数字面板可能直接上屏，不用于组码。
- `rgvn!@7fs` → 点「人工」 → `4ig` → 点「智能」。分段中 6、7、8 限一、二、三字，9、0 缩小、扩大范围。保持原有编辑栏标记。半角 ~ 提交实际原码，软回车由宿主处理。
- 批量设置可打开同目录「墨然配置.html」导出 `mortis_ziranma_huishou_pe.settings.txt`，放入 Rime 用户目录并部署。原有整套出厂声调和选号按新规则迁移；个性化绑定有冲突时可能保留旧规则。改键优先保存在 `mortis_ziranma_huishou_pe.pe-bindings.txt`，不要拿其他方案的数据覆盖。切换方案后再按需应用。

# 墨然回首 · 通用改键 0.1.13

原版 CyIME 1.16.14。方案 ZIP 只导入自己要用的；插件管理中安装一次「墨然回首-通用改键-0.1.13.xipk」。它沿用墨然改键插件 ID，已有旧版时选择更新，不并装。普通输入无需插件。默认中文键盘不变。

| 方案 | 最低配套版本 | 还行 | 计算机 | 人工智能 |
|---|---|---|---|---|
| 墨然码 | 0.1.12 | `hxly` | `jsjiri` | `rgvnfsig` |
| 归鹤码 | 0.1.8 | `hxdk` | `jsjiri` | `rgvnfsig` |
| 回音码 | 0.1.5 | `hxsq` | `jsjici` | `rgvnryit` |
| 循道码 | 0.1.6 | `hxlg` | `jsjiti` | `rgvnkhif` |

## 改键

1. 进入「墨然回首 · 通用改键」设置，选功能和按键，点「生成本次改键码」。这里显示的是草稿，不读取当前方案绑定。修改选择后重新生成。
2. 在空白便签切到要改的 PE 方案，中文空码逐键输入七个小写字母，不粘贴。核对候选区的方案名、功能和新键，按 y 应用或 n 取消，再退格退出。冲突时不写入。请勿在聊天或密码框中操作。
3. 例如把锁定改为 %：输入 `mpeadou`，确认后试 `b%u3`。请选择主键盘能送进引擎的按键。一次替换该功能全部旧键。同一个码可以在其他方案分别输入，改键不会自动同步。
4. 还原一项：选功能和「恢复此项」再生成。全部还原：在目标方案输入 `mpeaaal` 并确认。仅移除当前方案的改键，不删除导入设置、词频和造词。

插件不改键盘、不联网、不请求剪贴板。按钮下显示结果不代表已应用，以目标方案提示为准。Android 真机待验证。

## 独立构建

在本方案目录运行 `python -B build.py`。隔离验收使用 `python -B test.py "CyIME.apk"`，需 Python 3.10+、PyYAML 和带 Lua 的 Rime。
