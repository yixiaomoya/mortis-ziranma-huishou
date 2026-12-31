"""Optional dictionary refresh, not needed to build the distributable."""
from itertools import product
from pathlib import Path
import re
import sys

from pypinyin import Style, pinyin

output = Path(__file__).resolve().parent / 'package/mortis_quanfu.lex'

# Ordinary dictionary entries, not shortcuts. Use the spoken reading in context.
extra = {
    '全复码': ('quan2 fu4 ma3', 20000), '回首码': ('hui2 shou3 ma3', 5000),
    '全拼': ('quan2 pin1', 5000), '分隔键': ('fen1 ge2 jian4', 3000),
    '韵母': ('yun4 mu3', 3000), '声母': ('sheng1 mu3', 3000),
    '输入法': ('shu1 ru4 fa3', 8000), '计算机': ('ji4 suan4 ji1', 18000),
    '人工智能': ('ren2 gong1 zhi4 neng2', 10000), '还行': ('hai2 xing2', 9000),
    '补上': ('bu3 shang4', 10000), '你好': ('ni3 hao3', 18000),
    '你好吗': ('ni3 hao3 ma5', 5000), '独立': ('du2 li4', 8000),
    '对立': ('dui4 li4', 6000), '女儿': ('nv3 er2', 5000),
    '西安': ('xi1 an1', 8000), '长安': ('chang2 an1', 4000),
    '方案': ('fang1 an4', 5000), '重庆': ('chong2 qing4', 8000),
    '中国人': ('zhong1 guo2 ren2', 8000), '早上好': ('zao3 shang4 hao3', 5000),
    '我们': ('wo3 men5', 3000), '好了': ('hao3 le5', 10000),
    '万物并作': ('wan4 wu4 bing4 zuo4', 2000), '吾以观复': ('wu2 yi3 guan1 fu4', 2000),
    '各复归其根': ('ge4 fu4 gui1 qi2 gen1', 2000), '公乃全': ('gong1 nai3 quan2', 2000),
    '全乃天': ('quan2 nai3 tian1', 2000),
}


def freeze(source):
    freq = {}
    for line in source.read_text('utf8').splitlines():
        word, weight, _ = line.split()
        if re.fullmatch('[一-鿿]{1,12}', word) and (len(word) == 1 or int(weight) >= 5):
            freq[word] = int(weight)
    for i in range(0xb0, 0xf8):
        for j in range(0xa1, 0xff):
            ch = bytes((i, j)).decode('gb2312', 'ignore')
            if ch:
                freq.setdefault(ch, 1)
    for word, (_, weight) in extra.items():
        freq[word] = max(freq.get(word, 0), weight)
    rows = []
    for word, weight in freq.items():
        readings = pinyin(word, style=Style.TONE3, neutral_tone_with_five=True, heteronym=len(word) == 1)
        if word in extra:
            readings = [[p] for p in extra[word][0].split()]
        if len(readings) != len(word):
            continue
        for pos, seq in enumerate(product(*readings)):
            if not all(re.fullmatch('[a-z]+[1-5]', p) and p[:-1] not in ('m','n','ng','hm','hng') for p in seq):
                continue
            py = "'".join(p[:-1] for p in seq)
            tone = ''.join(p[-1] for p in seq)
            rows.append((-(weight if not pos else max(1, weight // 100)), py, tone, word))
    with output.open('w', encoding='utf8', newline='\n') as stream:
        for weight, py, tone, word in sorted(rows):
            print(py, tone, word, -weight, file=stream)
        for entry in (output.parents[1]/'zrm_aux.txt').read_text('utf8').splitlines():
            if not re.fullmatch(r'.\t[a-z]{2}',entry):raise ValueError(entry)
            print('!A',*entry.split(),file=stream)
    print(len(rows), output)


if __name__ == '__main__':
    freeze(Path(sys.argv[1]))
