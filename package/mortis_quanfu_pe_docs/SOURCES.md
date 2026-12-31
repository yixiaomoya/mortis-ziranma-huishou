# 全复码 PE · 来源与许可

全复码的设计、示例和编辑来自本项目；命名及《老子》题意由用户提供。基于墨然回首 PC 0.1.20 的先简后补思路、按键、Rime 接口及测试框架（© 2026 逸筱墨，见 LICENSE）。全拼变长匹配与 Tab 定界独立实现，不使用自然码映射。引用宿主默认标点与 rime-prelude 翻页绑定，附 GPL/LGPL 3.0 许可；不分发 Rime 引擎、Lua 或小狼毫。

本版移植自全复码 PC 0.1.1，适配墨然码 PE 0.1.3 的 CJIME 接口、选择路径和打包方式。L 与 F 分别替代 Tab 与 Shift+Tab。宿主 rime_ice、custom_phrase 和模型由 CJIME 提供，未随包分发。

冻结表 `mortis_quanfu_pe.txt` 由全复码 PC 的 `freeze.py` 在 jieba 0.42.1 的 `jieba/dict.txt` 中选取单字及频次至少 5 的 2–12 字词，补足 GB2312 汉字及脚本中的校正、例词，用 pypinyin 0.55.0 的 TONE3 生成拼音和声调。单字保留多音，轻声 5，不收 m/n/ng/hm/hng 等特殊独立音节。按权重降序记录拼音、调序、词、权重，共 144104 行拼音记录，另附 28407 行 `!A` 辅助码。重建：安装上述版本后执行 `python freeze.py <jieba/dict.txt路径>`，将生成的 `mortis_quanfu.lex` 原样改名为本版表名后重新打包测试。构建安装包本身不要求这些依赖。

- [jieba](https://github.com/fxsjy/jieba) © 2013 Sun Junyi，MIT；[pypinyin](https://github.com/mozillazg/python-pinyin/tree/v0.55.0) © 2016 mozillazg、闲耘，MIT。
- 默认读音数据：[pinyin-data](https://github.com/mozillazg/pinyin-data/tree/fa9761fff402f8560196b1ba085c437c52b56d7c)、[phrase-pinyin-data](https://github.com/mozillazg/phrase-pinyin-data/tree/cee0ed6e6e4898580cafd2bd5e3723e20b214aa0)，含 Unicode Unihan 上游。保留本目录全部 LICENSE 文件。
- 冻结表 SHA-256：`27a0f73916b2d9d1f602de419f312224f7f677a71cd9e96ccf8dbdcbf10c3a8e`。

## 字形辅助

只用于辅助筛选，不改变全拼编码。取自 CyIME 1.16.14 的 cyime_aux_zrm.dict.yaml，按行转换字码格式；上游 [HowcanoeWang/rime-lua-aux-code](https://github.com/HowcanoeWang/rime-lua-aux-code/tree/f9780033396f8998697c2a004d40bd543c46308b) 的 aux_code/ZRM_Aux-code_4.3.txt，源自 copperay/ZRM_Aux-code 4.3 修改版。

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
