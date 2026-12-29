"""One-time import of the original frozen PE table. Not used for packaging."""
from pathlib import Path
from hashlib import sha256
import sys

SOURCE_SHA = "1390879d7ecafd231ec417d9a63b0fa2b67812add829ebba5789751737399fce"
ZERO = dict(aa='aa', ai='ai', an='an', ah='ay', ao='ao', ee='ue', ei='ui',
            en='en', eg='uf', er='er', oo='oo', ou='ou')
# Natural Code and Shoudao share some merged finals. Split ia/ua and üe/ue
# by initial before changing sh (u) to e. Both ing/uai move to g.
FINALS = {
    **{k: k for k in 'aeiouvql'},
    'r': 't', 'y': 'g', 'p': 'z', 's': 'h', 'd': 'x', 'f': 'k', 'g': 'f',
    'h': 'y', 'm': 'n', 'j': 'j', 'c': 'p', 'k': 'd', 'z': 'm', 'x': 'r',
    'b': 's', 'n': 'c',
}


def syllable(pair):
    a, b = pair
    if a in 'aoe':
        return ZERO[pair]
    if b == 'w':
        key = 'k' if a in 'djlmqxn' else 'w'
    elif b == 't':
        key = 'b' if a in 'ln' else 'l'
    else:
        key = FINALS[b]
    return ('e' if a == 'u' else a) + key


def convert(source):
    if sha256(source).hexdigest() != SOURCE_SHA:
        raise ValueError('需要墨然码 PE 0.1.3 的原始冻结表')
    stats, rows = [], set()
    def add(d, t, f, w):
        assert len(d) == 2 * len(t) == 2 * len(w)
        path = d[::2] + d[1::2]
        rows.add(f'{path} R {d} {t} {f} {w}')
        if path != d:
            rows.add(f'{d} D {d} {t} {f} {w}')
    for line in source.decode('utf-8-sig').splitlines():
        if line.startswith('!'):
            stats.append(line)
            continue
        path, kind, direct, tones, freq, word = line.split()
        if kind == 'R':
            assert path == direct[::2] + direct[1::2]
            code = ''.join(syllable(direct[i:i+2]) for i in range(0, len(direct), 2))
            add(code, tones, freq, word)
    add('uf', '1', 1, '鞥')
    add('dk', '4', 1, '扽')
    add('esdd', '34', 2000, '首道')
    add('esddexpc', '3411', 2000, '首道双拼')
    add('hvesma', '233', 2000, '回首码')
    return '\n'.join(stats + sorted(rows)) + '\n'


if __name__ == '__main__':
    target = Path(__file__).resolve().parent / 'package/mortis_shoudao_huishou_pe.txt'
    target.write_text(convert(Path(sys.argv[1]).read_bytes()), encoding='utf8', newline='\n')
