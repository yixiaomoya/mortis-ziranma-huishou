# 墨然码 · 从入门到进阶

**[互动网页版](https://yixiaomoya.github.io/mortis-ziranma-huishou/) ｜ [旧版 PDF](https://github.com/yixiaomoya/mortis-ziranma-huishou/raw/refs/heads/main/docs/moran-guide.pdf) ｜ [返回项目首页](../README.md)**

适用：PC 0.1.26 · PE 0.1.12。以下是可在 GitHub 直接阅读的静态版，互动演示请打开网页版。

[01 第一课 · 你好](#p1) · [02 安装与模式检查](#p2) · [03 回头补韵](#p3) · [04 单字和声调](#p4) · [05 锁定与改错](#p5) · [06 顶屏与原码](#p6) · [07 分段与追加](#p7) · [08 学习、固定与造词](#p8) · [09 辅助码和纠错](#p9) · [10 自然码键位图](#p10) · [11 整句练习与自测](#p11) · [12 按键小抄与排查](#p12)

<a name="p1"></a>

## 01　从「你好」开始

<p><strong>手机用 1–5 补调，点词确认。</strong> 下文标点补调、数字选号均为 PC 示例。<a href="#p2">手机安装与改键</a></p>
<div><div><code>n h</code> → <kbd>空格</kbd> → <b>你好</b></div><br><span>只在「你好」高亮时按空格。两个字母要连着打，中间不按空格。</span></div>
<div><p><b>1．</b>打开记事本或手机便签，切到墨然回首的<strong>中文、回首模式</strong>。还没装？先看 <a href="#p2">第 2 页</a>，装好再回来。</p></div>
<div><div><b>2．</b>依次按 <kbd>n</kbd> <kbd>h</kbd>，分别取「你 nǐ」「好 hǎo」开头的音。先看候选栏：<div><div>〔nh〕 · 声母</div><span><b>1</b> 你好</span>　<span><b>2</b> 南海</span>　<span><b>3</b> 南湖</span>　<span><b>4</b> 女孩</span>　<span><b>5</b> 囊</span>　</div></div></div>
<div><p><b>3．</b>高亮的是「你好」就按空格；电脑可按编号，手机直接点词。看到正文留下「你好」、编码栏清空，就成功了。这叫<strong>上屏</strong>。</p></div>
<div><b>再打一遍，换个目标</b><p>重打 <code>nh</code>，这次找「南海」。上例按 <kbd>2</kbd>，你的屏幕按实际编号。没看到「你好」？从 <code>nh</code> 继续打 <code>ik</code>，再选词。</p></div>
<p>下文以 PC 默认键为例；手机仅用数字 1–5 补调，直接点词。文中候选取自干净环境的试打示例，顺序会随词频和设备变化。箭头表示下一步，〔〕和〈〉是提示，不用敲。每个新练习都从空白编码栏开始。</p>


<a name="p2"></a>

## 02　选一端安装，先不改配置

<p>已经能打出「你好」？直接去<a href="#p3">第 3 页</a>。首次安装或升级前，先备份用户目录。</p>
<h3>电脑　｜　Windows 小狼毫</h3>
<div><p><b>1．</b>使用支持 Lua 的小狼毫。打开 <a href="https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/v0.1.26">PC 0.1.26 发布页 ↗</a>，下载附件 <span>mortis-ziranma-huishou-0.1.26.zip</span>，不要选 Source code。解压后，从小狼毫菜单打开用户文件夹。</p></div>
<div><div><b>2．</b>按下列位置复制五项。已有 lua 和 icons 文件夹时，只合入列出的文件。<pre>用户文件夹/
    mortis_ziranma_huishou.schema.yaml
    mortis_ziranma_huishou_vertical.schema.yaml
    mortis_ziranma_huishou.lex
    lua/mortis_ziranma_huishou.lua
    icons/mortis_mo.ico</pre></div></div>
<div><div><b>3．</b>首次安装，编辑用户文件夹里的 <code>default.custom.yaml</code>。没有自定义列表时可用下例；已有 <code>patch:</code> 不重复写。已有 <code>schema_list</code> 就只向列表补入缺少的两行，保留原方案。<pre>patch:
  "schema_list/+":
    - schema: mortis_ziranma_huishou
    - schema: mortis_ziranma_huishou_vertical</pre></div></div>
<div><p><b>4．</b>在小狼毫菜单选「重新部署」。完成后按 <kbd>F4</kbd>，选择「墨然回首·横排」或「墨然回首·竖排」。两者只是候选排列不同，共用词频和输入模式。</p></div>
<h3>手机　｜　Android · CyIME 官方版</h3>
<div class="panel"><strong>墨然回首 · Android 手机下载</strong><p>原版 CyIME 1.16.14，中文 26 键。按习惯选一个 ZIP 导入并部署，无需更换键盘。</p><table><tr><th>方案 / 键位</th><th>下载</th><th>还行</th><th>计算机</th></tr><tr><td>墨然码 · 自然码</td><td><a href="https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.12/mortis-ziranma-huishou-PE-0.1.12.zip">0.1.12 ZIP</a></td><td><code>hxly</code></td><td><code>jsjiri</code></td></tr><tr><td>归鹤码 · 小鹤双拼</td><td><a href="https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/flypy-pe-v0.1.8/mortis-flypy-PE-0.1.8.zip">0.1.8 ZIP</a></td><td><code>hxdk</code></td><td><code>jsjiri</code></td></tr><tr><td>回音码 · 拼音加加</td><td><a href="https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pyjj-pe-v0.1.5/mortis-pyjj-PE-0.1.5.zip">0.1.5 ZIP</a></td><td><code>hxsq</code></td><td><code>jsjici</code></td></tr><tr><td>循道码 · 首道双拼</td><td><a href="https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/xundao-pe-v0.1.6/mortis-xundao-PE-0.1.6.zip">0.1.6 ZIP</a></td><td><code>hxlg</code></td><td><code>jsjiti</code></td></tr></table><p><a href="https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/download/pe-v0.1.12/mortis-pe-config-0.1.13.xipk">通用改键插件 0.1.13（可选）</a> · 安装一次。选择功能和新键，生成七位码，在目标方案逐键输入，核对名称后按 y 确认、n 取消，各自保存。</p></div>
<p>在 <a href="https://github.com/Cyletix/CyIME">CyIME 主项目（官方版）</a>中确认雾凇拼音可用。用过旧版墨然增强的，先恢复旧插件修改的补丁并停用旧增强。打开 <a href="https://github.com/yixiaomoya/mortis-ziranma-huishou/releases/tag/pe-v0.1.12">PE 0.1.12 发布页 ↗</a>，把 <span>mortis-ziranma-huishou-PE-0.1.12.zip</span> 整包作为方案导入，重新部署，选中文 26 键「墨然回首·PE」。只有这一个入口。</p>
<p>PE 主键盘用 1、2、3、4、5 表示一、二、三、四、轻声，点词或空格确认。试 bu3 找「补」。分段用 6–0，输入人工智能第二段用 4ig（自然码）。</p>
<div><b>装好后检查</b><p>打 <code>jsj</code> 找「计算机」，再补 <code>iri</code>。若当前是「普通自然码双拼」，先取消组码，在方案选项切回「回首模式」，或用 <kbd>Ctrl+\</kbd> 切换。然后回到<a href="#p1">第 1 页</a>。</p></div>

<a name="p3"></a>

## 03　「每天」排在前面，我要「明天」

<p>先打每个字的声母，再按原来的字序补韵母。这个“回头补”的顺序，就是回首。</p>
<div><div>mt　·　先打 míng、tiān 的开头</div><span><b>1</b> 每天</span>　<span><b>2</b> 媒体</span>　<span><b>3</b> 明天</span>　<span><b>4</b> 码头</span>　<span><b>5</b> 煤炭</span>　</div>
<p>能直接选「明天」就选。为了练习，这次先别选。自然码把一个韵母压成一键：<code>ing</code> 用 <kbd>y</kbd>，<code>ian</code> 用 <kbd>m</kbd>。在刚才的 <code>mt</code> 后面连打 <code>ym</code>。</p>
<table><tr><th>按行读，不按列读</th><th>明　míng</th><th>天　tiān</th><th>依次按</th></tr><tr><td>第一遍 · 声母</td><td>m</td><td>t</td><td><code>mt</code></td></tr><tr><td>第二遍 · 韵母</td><td>ing → y</td><td>ian → m</td><td>ym</td></tr></table>
<div><code>mt</code>　<code>ym</code>　<b>→　mtym　→　选「明天」</b>　</div>
<p>打到 <code>mty</code> 可能出现「名特优」。继续补完即可，也可按第 5 页的方法锁定字数。</p>
<h3>把同一个动作扩展到三个字</h3>
<table><tr><th>计算机</th><th>计　jì</th><th>算　suàn</th><th>机　jī</th><th>连起来</th></tr><tr><td>声母</td><td>j</td><td>s</td><td>j</td><td><code>jsj</code></td></tr><tr><td>韵母</td><td>i</td><td>uan → r</td><td>i</td><td>iri</td></tr></table>
<p>打 <code>jsj</code>，看一眼；还想缩小范围就接着打 <code>i</code>、<code>r</code>、<code>i</code>，完整是 <code>jsjiri</code>。不要在声母和韵母之间按空格。</p>
<div><b>已经会普通自然码？</b><p>普通模式是逐字打 <code>ji</code> <code>sr</code> <code>ji</code>，连成 <code>jisrji</code>。回首换的是顺序，不换键位。用 <kbd>Ctrl+\</kbd> 切换，练完切回来。</p></div>
<div><b>试一试　｜　补上</b><p>「补 bǔ」取 b、u；「上 shàng」取 u、h（sh 在 u，ang 在 h）。先打 <code>bu</code>，再补 <code>uh</code>。连起来是 <code>buuh</code>，中间两个 u 都要打。</p></div>

<a name="p4"></a>

## 04　只想打「补」，不要「补上」

<p>先按 <code>b</code>，再按半角 <code>!</code> 告诉输入法：这个词只有一个字。接着补读音。</p>
<table><tr><th>这一步按</th><th>累计输入</th><th>观察候选或编码栏</th></tr><tr><td><kbd>b</kbd>　<kbd>!</kbd></td><td><code>b!</code></td><td>出现「锁1字」，接下来只找一个字。</td></tr><tr><td><kbd>u</kbd></td><td><code>b!u</code></td><td>读 bu 的字，例如「不、部、布、步、补」。</td></tr><tr><td><kbd>/</kbd></td><td><code>b!u/</code></td><td>只看三声 bǔ，例如「补、捕、哺」。选「补」。</td></tr></table>
<p>如果已经看到「补」，不必补调。锁定后也能先补调再补韵，<code>b!/u</code> 和 <code>b!u/</code> 找到的是同一组字。电脑上可用 <kbd>Tab</kbd> 代替 <kbd>!</kbd>。</p>
<h3>电脑用五个标点，手机用 1–5</h3>
<table><tr><th>一声　ā</th><th>二声　á</th><th>三声　ǎ</th><th>四声　à</th><th>轻声　a</th></tr><tr><td>'<br><span>单引号</span></td><td>;<br><span>分号</span></td><td>/<br><span>斜杠</span></td><td>.<br><span>句点</span></td><td>,<br><span>逗号</span></td></tr></table>
<h3>同一串 dzai，试着打出两个词</h3>
<p>「打字」和「大字」的声母都是 <code>dz</code>，韵母都是 <code>ai</code>（这里是 a 和 i 两键）。第一次先打 <code>dzai</code>，不选词，接着用下面一行；第二次从头试另一行。</p>
<div><div><b>打字　dǎ zì</b><p><code>dzai/.</code></p>先用 <strong>/</strong> 筛「打」，再用 <strong>.</strong> 补「字」。</div><div><b>大字　dà zì</b><p><code>dzai..</code></p>两字都是四声，连按两次句点。</div></div>
<p>未锁定时，补完韵母再按字序补调。PC 不按数字；手机试 <code>dzai34</code> 和 <code>dzai44</code>。要打真正的逗号、句号，先把词选进正文，再按标点。</p>
<div><b>换一组自己试</b><p>「还行」和「海星」都打 <code>hxly</code>。接 <code>;;</code> 找 hái xíng；接 <code>/'</code> 找 hǎi xīng。想练轻声，试 <code>hlke/,</code> 找「好了」。</p></div>

<a name="p5"></a>

## 05　中间打错了，只改中间那个字

<p>这次故意把「算」的韵母 r 打成 e。保留两边的「计」「机」，不用整词重打。</p>
<p>在 <code>jsj</code> 后按 <code>!</code> 锁住三个声母。屏幕里的 <strong>〔〕</strong> 表示当前要编辑哪一位。小写补韵，当前位已有韵母时会向后找空位。以下按默认设置演示。</p>
<table><tr><th>接着按</th><th>编码栏示意</th><th>这一步发生了什么</th></tr><tr><td><code>jsj!</code></td><td>〔j〕 s j</td><td>固定为三字，先编辑第一位。</td></tr><tr><td><code>iei</code></td><td>ji se 〔ji〕</td><td>第三位已补好，第二位误写成 se。</td></tr><tr><td><kbd>[</kbd></td><td>ji 〔se〕 ji</td><td>回到第二位。这时不要再按左方向键。</td></tr><tr><td><kbd>退格</kbd></td><td>ji <strong>〔s〕</strong> ji</td><td>只删第二位的 e，两边的 i 都在。</td></tr><tr><td><kbd>r</kbd></td><td>ji 〔sr〕 ji</td><td>补回 uan。看到「计算机」再选词。</td></tr></table>

<div><b>按错了哪一个键，就先找它所在的字。</b><p>默认退格删当前字最后补的一键，移位不算补码。该位没有可删内容时再往前找。还没进入定位时，退格照常删一键。若开启「退格撤销上一步」，移位也会被撤销。</p></div>
<h3>只记得「算」的韵母，也能先补它</h3>
<div><code>jsj!</code>　<code>]r</code>　<b>→　j 〔sr〕 j</b>　</div>
<p><kbd>]</kbd> 下一位，<kbd>[</kbd> 上一位，首尾循环；<kbd>)</kbd> 和 <kbd>(</kbd> 分别等效。打完 <code>jsj!</code> 后，按 <code>]</code> 到第二位，再补 <code>r</code>。这次无需先补第一个 i。</p>
<p>已经打完 <code>jsjiri</code> 才想改？直接按 <kbd>]</kbd>，会保留已有韵母并定位到第二位。<strong>↑ ↓</strong> 用来换候选，<strong>← →</strong> 移动编辑光标，都不是切换补码位置的键。</p>
<div><b>小练习　｜　用词找字</b><p>打 <code>jsjiri</code>，让「计算机」高亮，不按空格。按 <kbd>{</kbd> 只取「计」；重新打一遍，按 <kbd>}</kbd> 只取「机」。方括号移位，花括号取字。</p></div>

<a name="p6"></a>

## 06　少按一次空格，打出「明天见」

<p>先试稳妥的办法：打 <code>mtym</code> 选「明天」，再打 <code>j!m.</code> 选「见」。下面把两步连起来。</p>
<div><div><code>mTym</code> → <code>j</code> → <code>!m.</code></div><br><span>只有 T 大写。用 Shift 打出 T，接着恢复小写。最后选「见」。</span></div>
<table><tr><th>接着按</th><th>正文里</th><th>编码栏里</th></tr><tr><td><code>mTym</code></td><td>还没有字</td><td>my 〔tm〕 锁2字</td></tr><tr><td><code>j</code></td><td><strong>明天</strong>（若它已高亮）</td><td>只剩 j，已经是「见」的开头。</td></tr><tr><td><code>!m.</code></td><td>明天</td><td>锁一字，补 ian、四声，找「见」。</td></tr><tr><td>选「见」</td><td><strong>明天见</strong></td><td>空。中间没有再敲一次 j。</td></tr></table>

<p>大写 <code>T</code> 标出声母的末尾，<code>mT</code> 相当于 <code>mt!</code>。同理，<code>jsJ</code>、<code>JSJ</code> 都指定三字。用不惯大写就用 <code>!</code>，它要放在<strong>声母之后、韵母之前</strong>。</p>
<h3>到底什么时候会“顶屏”？</h3>
<p>在「自动顶屏」下，已经锁定、选中末位、末位已有韵母且有有效候选时，<strong>下一个小写字母</strong>才会把高亮词送入正文，并起下一词。前面的字可以没补齐。</p>
<table><tr><th>先打这串，再按 n</th><th>结果（假设高亮「计算机」）</th></tr><tr><td><code>jsjiri</code></td><td>没锁定，仍是 jsjirin，不上屏。</td></tr><tr><td><code>jsJiri</code> 或 <code>jsj!]]i</code></td><td>已在有韵母的末位，正文得「计算机」，留下 n。</td></tr><tr><td><code>jsj!iri]</code></td><td>已绕回首位，不顶屏。移位、翻页、补调本身也不顶屏。</td></tr></table>
<p>正在分段、开启「手动确认」或「第二韵母改补辅助码」时不顶屏。拿不准高亮词，就先手动选。</p>
<div><b>反过来，我想保留字母</b><p>中文组码中，<code>jsJiri</code> 按回车或半角 <code>~</code> 得到 <code>jsJiri</code>；<code>jsj!iri</code> 则得到 <code>jsjiri</code>。锁定和移位键不写入正文。手机软回车若被接管，用半角 <code>~</code>。</p></div>

<a name="p7"></a>

## 07　把「人工智能」分两段选

<p>日常先试 <code>rgvn</code>，不够就补 <code>fsig</code>。整词已经出现，直接选最省事。下面借这个熟词练习怎样处理整串找不到的词。</p>
<div><b>先认四个音节</b><p>人 rén → rf　　工 gōng → gs　　智 zhì → vi　　能 néng → ng</p><p>声母 r、g、v、n 先走一遍。分段以后，每一段都从自己的第一个字开始补。</p></div>
<table><tr><th>接着按</th><th>编码栏示意（略去焦点）</th><th>看什么</th></tr><tr><td><code>rgvn!</code></td><td>r g v n　锁4字</td><td>四个声母都在。v 代表 zh。</td></tr><tr><td><code>@7</code></td><td>〈r g〉 v n</td><td>@ 进入分段，7 指定先看两字。</td></tr><tr><td><code>fs</code></td><td>〈rf gs〉 v n</td><td>给「人、工」补 en、ong。</td></tr><tr><td>选「人工」</td><td>人工〈v n〉</td><td><strong>正文仍为空</strong>，前段只是暂存。</td></tr><tr><td><code>.ig</code></td><td>人工〈vi4 ng〉</td><td>先给「智」补四声，再补 i、eng。</td></tr><tr><td>选「智能」</td><td>编码栏清空</td><td>整词「人工智能」一起进入正文。</td></tr></table>

<p>如果两次目标都在第 1 项，完整按键是 <code>rgvn!@7fs1.ig1</code>。若不在第 1 项，换成实际编号或点词。<kbd>Shift+Tab</kbd> 也可进入或退出分段。</p>
<h3>范围太长，或刚才选错了？</h3>
<p>分段时 <kbd>6</kbd>、<kbd>7</kbd>、<kbd>8</kbd> 分别看接下来的 1、2、3 字；<kbd>9</kbd> 缩短，<kbd>0</kbd> 扩大，最多到剩余字数。刚选完「人工」还没补下一段时，按退格就能重选前段。<kbd>Esc</kbd> 取消整次组码。</p>
<div><b>挑战　｜　漏打末尾的 n</b><p>故意只打 <code>rgv!@7fs</code>，选「人工」。现在只剩 v。按 <code>+</code> 进入追加，打 <code>n</code>，再按 <code>+</code> 退出。焦点在 n，<strong>先按 [ 回到 v</strong>，再打 <code>.ig</code> 选「智能」。前段不用重选。</p></div>
<p>如果已打全回首码，可用 <code>rgvnfsig@</code>；普通双拼用 <code>rfgsving@</code>。检索、锁定与分段最多 16 个音节。</p>

<a name="p8"></a>

## 08　常用词每次都要翻页，怎么办？

<p>你可以让常用词逐渐往前排，把一个词固定到某个编码的首位，或把两段合成新词。</p>
<h3>只希望越用越顺　｜　正常选词</h3>
<p>打开「调频」，照常选择想要的字词。用得多了，排序可能改变。普通自然码里的选择也能影响回首。不要为了和手册的示例一样而清空自己的词频。</p>
<div><b>试一次上下文搭配</b><p>先打 <code>vnig</code>，看「只能」和「智能」的位置，按 Esc 取消。接着打 <code>rgfs</code> 选「人工」，马上再打 <code>vnig</code>。启用「上下文重排」时，「智能」可能提前。</p><p>这是短时搭配，不是永久固定。它不读取正文；中间别插标点或切模式。要比较差别，可在方案选项中切到「原始排序」。</p></div>
<h3>我经常用 nh 打「南海」　｜　固定当前编码</h3>
<div><p><b>1．</b>回首模式下打 <code>nh</code>。翻页或用 <kbd>↑</kbd> <kbd>↓</kbd> 把高亮移到「南海」，<strong>先别按数字或空格</strong>，否则已经选完了。</p></div>
<div><p><b>2．</b>按 <kbd>Ctrl+;</kbd>，看它是否带 ★ 并排到当前编码首位。以后打 <code>nh</code> 再看。想恢复，就在同一编码下高亮该固定词，再按一次 <kbd>Ctrl+;</kbd>。</p></div>
<h3>想让两段一起出现　｜　合并最近两词</h3>
<div><code>vg</code>　<b>选「中国」</b>　<code>nh</code>　<b>选「你好」</b>　</div>
<p>在同一输入框里连续确认上面两词。编码栏清空后立即按 <kbd>Ctrl+j</kbd>，中间不加标点。正文不会再多一份「中国你好」。下次打 <code>vgnh</code>，检查候选里有没有这个新词。</p>
<p>也可以像第 7 页那样分段选择，确认最后一段时才学习整词。合并最长 16 字，不要跨输入框操作。手机没有组合键时，优先用分段，或按下一页改绑可用的键。</p>
<div><b>在公共电脑上练习？</b><p>开启「暂停学习」会保留已有排序，但不新增次数、固定或造词。练本页的固定和造词前要恢复「调频」。PE 的 CyIME 隐身状态也会阻止学习。</p></div>

<a name="p9"></a>

## 09　给「计」加一个自己的提示码

<p>同音同调的字还很多时，再用辅助码。它是你给汉字定的字母标签，默认码表为空。</p>
<div><p><b>1．</b>用浏览器打开包内的「墨然配置.html」。电脑在解压后的根目录；手机在解压副本的 <code>mortis_pe_docs</code> 中。选对 PC 或 PE，已有设置先备份并载入。</p></div>
<div><div><b>2．</b>找到「03　个人辅助码」，每行填一个汉字、一个空格和字母。这里把 yj 设为「计」的提示码，你可以换成好记的字母。<pre>计 yj
算 sz
机 mj</pre>第一次练习，<strong>不要勾选</strong>把后续小写改作本字辅助码的选项。</div></div>
<div><div><b>3．</b>点「下载配置文件」，按下表放入对应的 Rime 用户目录，与方案文件同级。<table><tr><th>目标</th><th>保留这个文件名</th></tr><tr><td>PC</td><td>mortis_ziranma_huishou.settings.txt</td></tr><tr><td>PE</td><td>mortis_ziranma_huishou_pe.settings.txt</td></tr></table>手机若无法访问目录，可把设置文件加入方案 ZIP 副本的根层再整包导入。两端都要重新部署，切回方案。只在浏览器里改动还没有生效。</div></div>
<div><p><b>4．</b>打 <code>jsj!</code>，在第一位输入大写 <code>YJ</code>，找「计算机」。再试 <code>jsj!]SZ</code>，这次按第二字「算」筛选。第一个补码就是大写时，先用 <code>!</code> 明确锁定，避免把它当作新声母。</p></div>
<p>选学：开启「第二韵母改补辅助码」后，<code>jsj!iyj</code> 的 yj 属于首字。接着要手动按 <code>]</code> 才能去下一字，并用空格或编号确认，不再自动顶屏。</p>
<h3>经常把相邻的两键打反？</h3>
<p>在「04　模糊音与纠错」勾选「相邻换位」，按第 3 步重新应用。现在故意打 <code>jsjrii</code>，翻页找标有「纠错」的「计算机」。若分不清 z 和 zh，可启用相应模糊音，试 <code>zgso</code> 找「中国」，正确码仍是 <code>vgso</code>。</p>
<p>本地扩展只用于未锁定、未分段的 16 个字母以内输入，纠错至少 3 个字母，精确候选优先。手动项默认关闭；PE 默认还会尝试跟随可识别的宿主设置。</p>
<div><b>只想换快捷键？</b><p>在「02　编辑按键」给「锁定声母」填 <code>! Tab F9</code>，应用后试 <code>jsj</code> 再按 F9。多个键用空格分开，不能重复占用；键盘必须真的把按键交给输入法。</p></div>

<a name="p10"></a>

## 10　一个音节，怎么拆成两键？

<p>先找声母，再查韵母。上方是键位，下方是韵母。平常用小写输入。</p>
<table><tr><td><kbd>q</kbd><br>iu</td><td><kbd>w</kbd><br>ia/ua</td><td><kbd>e</kbd><br>e</td><td><kbd>r</kbd><br>uan/üan</td><td><kbd>t</kbd><br>ue/üe</td><td><kbd>y</kbd><br>ing/uai</td><td><kbd>u</kbd><br>u</td><td><kbd>i</kbd><br>i</td><td><kbd>o</kbd><br>o/uo</td><td><kbd>p</kbd><br>un/ün</td></tr><tr><td><kbd>a</kbd><br>a</td><td><kbd>s</kbd><br>ong/iong</td><td><kbd>d</kbd><br>iang/uang</td><td><kbd>f</kbd><br>en</td><td><kbd>g</kbd><br>eng</td><td><kbd>h</kbd><br>ang</td><td><kbd>j</kbd><br>an</td><td><kbd>k</kbd><br>ao</td><td><kbd>l</kbd><br>ai</td></tr><tr><td><kbd>z</kbd><br>ei</td><td><kbd>x</kbd><br>ie</td><td><kbd>c</kbd><br>iao</td><td><kbd>v</kbd><br>ui/ü</td><td><kbd>b</kbd><br>ou</td><td><kbd>n</kbd><br>in</td><td><kbd>m</kbd><br>ian</td></tr></table>
<p>斜杠分隔的韵母共用一键，如 ing、uai 都按 y。v、i、u 也可作声母。</p>
<h3>声母：先记住三个例外</h3>
<table><tr><th>zh → v</th><th>ch → i</th><th>sh → u</th></tr><tr><td>中 zhōng → <code>vs</code></td><td>吃 chī → <code>ii</code></td><td>上 shàng → <code>uh</code></td></tr></table>
<p>其余声母照打，含 y 和 w。例：「用」<code>ys</code>，「我」<code>wo</code>。锁单字可打 <code>w!o</code>。</p>
<h3>没有声母，或拼音里有 ü</h3>
<table><tr><th>读音</th><th>怎么按</th><th>例子</th></tr><tr><td>单独 a、o、e</td><td>同一键打两次</td><td>啊 aa　哦 oo　饿 ee</td></tr><tr><td>两个字母的零声母音节</td><td>照拼音打</td><td>爱 ai　安 an　恩 en　儿 er　欧 ou</td></tr><tr><td>ang、eng</td><td>首字母加韵母键</td><td>昂 ah　eng → eg</td></tr><tr><td>ü、üe</td><td>ü 用 v，üe 用 t</td><td>女 nv　绿 lv　略 lt　学 xt</td></tr></table>
<p>ju、qu、xu、yu 也可分别用 jv、qv、xv、yv。零声母参加回首时同样先取第一键，第二遍补第二键。</p>
<div><b>把查到的键放回词里</b><p>中国　<code>vs</code>、<code>go</code> → 先取 <code>vg</code>，再补 <code>so</code> → <code>vgso</code>。<br>自然码　<code>zi</code>、<code>rj</code>、<code>ma</code> → 先取 <code>zrm</code>，再补 <code>ija</code> → <code>zrmija</code>。</p></div>

<a name="p11"></a>

## 11　现在，自己打一句话

<p>打开一个空白便签，先看目标句，试着自己拆词。没有时间限制，也不用凑满每一键。</p>
<div><div><b>我用自然码打字。</b></div><br><span>按「我 / 用 / 自然码 / 打字」分四次确认。最后再按句号。</span></div>
<table><tr><th>目标</th><th>一种稳妥的打法</th><th>为什么这样打</th></tr><tr><td>我</td><td><code>w!o/</code>　选「我」</td><td>锁一字，补 o 和三声。</td></tr><tr><td>用</td><td><code>y!s.</code>　选「用」</td><td>ong 在 s，句点在这里补四声。</td></tr><tr><td>自然码</td><td><code>zrmija</code>　选「自然码」</td><td>先 zrm，再按顺序补 i、j、a。</td></tr><tr><td>打字</td><td><code>dzai/.</code>　选「打字」</td><td>三声、四声，和「大字」区分。</td></tr><tr><td>。</td><td>确认后再打句号</td><td>编码栏已空，标点由宿主处理。</td></tr></table>
<h3>第二遍，试着少打几键</h3><p>打 <code>w</code> 就看到「我」？直接选。打 <code>zrm</code> 就有「自然码」？也可以选。最后试打「明天见」，用第 6 页的连打方法，比较两种节奏。</p>
<h3>做四道小题</h3>
<div><div><b>① 「我们」是 wo、mf，回首怎么排？</b></div><p><code>wm</code> 找得到就选；否则补 <code>of</code>，完整是 <code>wmof</code>。</p></div>
<div><div><b>② 只打了 nh，想改成「你好吗」，接着按什么？</b></div><p>从 <code>nh</code> 继续打 <code>m</code>，再按需补 <code>ika</code>。完整是 <code>nhmika</code>。</p></div>
<div><div><b>③ 已打 jsj!iei，怎样只改「算」的韵母？</b></div><p><kbd>[</kbd> → <kbd>退格</kbd> → <kbd>r</kbd>，看到 <span>ji 〔sr〕 ji</span> 再选「计算机」。</p></div>
<div><div><b>④ 分段时选完「人工」，为什么正文还是空的？</b></div><p>前段暂存在编码栏。若余下 v、n，焦点在 v，补 <code>.ig</code> 选「智能」，整词一起上屏。</p></div>

<a name="p12"></a>

## 12　忘了按哪个键？

<p>平常只用第一行就能选词。这一页可以单独打印，放在键盘旁边。</p>
<table><tr><th>想做什么</th><th>默认按键</th><th>用在哪里</th></tr><tr><td>选中文</td><td>空格　/　1–5　/　点词</td><td>确认高亮或选当前页对应项</td></tr><tr><td>换候选、翻页</td><td>↑ ↓　/　<code>-</code> <code>=</code></td><td>上一页、下一页也可用 PageUp、PageDown</td></tr><tr><td>取消、删一键</td><td>Esc　/　退格</td><td>定位后退格只优先改当前字</td></tr><tr><td>直接输出编码</td><td>回车　/　<code>~</code></td><td>中文组码时，不提交候选中文</td></tr><tr><td>锁定字数</td><td><code>!</code>　/　Tab</td><td>打完声母后锁；也可把末声母大写</td></tr><tr><td>移动补码位置</td><td><code>[</code> 前　<code>]</code> 后</td><td>等效于 <code>(</code> 前、<code>)</code> 后，首尾循环</td></tr><tr><td>取首字、尾字</td><td><code>{</code> 首　<code>}</code> 尾</td><td>高亮目标词，先不要确认</td></tr><tr><td>一二三四轻</td><td><code>'</code>　<code>;</code>　<code>/</code>　<code>.</code>　<code>,</code></td><td>半角标点，按调序一一对应</td></tr><tr><td>进入、退出分段</td><td><code>@</code>　/　Shift+Tab</td><td>分段中 <code>+</code> 开关追加声母</td></tr><tr><td>调整分段范围</td><td><code>6 7 8</code>　/　<code>9 0</code></td><td>一、二、三字　/　缩小、扩大</td></tr><tr><td>固定、合并</td><td><code>Ctrl+;</code>　/　<code>Ctrl+j</code></td><td>前者高亮时按，后者确认两词后空码按</td></tr><tr><td>切换输入顺序</td><td><code>Ctrl+\</code></td><td>回首 ⇄ 普通自然码，不是中英切换</td></tr></table>
<h3>旧版用户最容易遇到的三件事</h3>
<p><strong>按 L 没锁字，数字也不补调。</strong> 新版 L、QWERT 都按字母处理。改用 <code>!</code> 锁定、半角标点补调。数字 6–0 只在分段中用来调整范围。</p>
<p><strong>手机打出的是符号或数字。</strong> 先切到中文 26 键，用主键盘数字试 <code>bu3</code>，点词确认，不用独立数字面板。若键盘直接插入文本，方案无法接收该按键；先点词，再考虑改绑。</p>
<p><strong>接着打，下一个词却没开始。</strong> 试 <code>jsJiri</code>，检查是否锁三字、焦点是否在末位、有无高亮词。再看「手动确认」、分段、第二韵母转辅助码是否开启。先用空格确认也行。</p>
<div><b>换机前先备份</b><p>个人设置、造词、固定与词频分别以 <span>.settings.txt、.words.txt、.pins.txt、.count-字母.txt</span> 结尾。文件是本地明文，不要公开分享。两端各自保存，不会自动同步。</p></div>
<p>方案作者：逸筱墨　·　<a href="https://github.com/yixiaomoya/mortis-ziranma-huishou">项目与许可 ↗</a>　·　按 PC 0.1.26、PE 0.1.12 默认规则编写。示意以 Rime 隔离试打为依据，不代表 Android 真机的手势、界面或固定排名。</p>
