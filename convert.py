"""One-time migration of the frozen PE 0.1.3 dictionary, not user data."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse

SOURCE = '1390879d7ecafd231ec417d9a63b0fa2b67812add829ebba5789751737399fce'
ZERO = dict(aa='aa oa', ai='as os', an='af of', ah='ag og', ao='ad od',
            ee='ee oe', ei='ew ow', en='er or', eg='et ot', er='eq oq', oo='oo', ou='op')
# Original initials i=ch, u=sh. Original y splits, other shared finals stay together.
FINALS = {
    'a':'a', 'b':'p', 'c':'k', 'd':'h', 'e':'e', 'f':'r', 'g':'t', 'h':'g',
    'i':'i', 'j':'f', 'k':'d', 'l':'s', 'm':'j', 'n':'l', 'o':'o', 'p':'z',
    'q':'n', 'r':'c', 's':'y', 't':'x', 'u':'u', 'v':'v', 'w':'b', 'x':'m', 'z':'w',
}


def convert_pair(pair):
    if pair in ZERO:
        return ZERO[pair].split()
    head, tail = pair
    if head in 'aoe':
        raise ValueError(pair)
    if tail == 'y':
        if head not in 'gkhiuvbpmdtnljqxy':
            raise ValueError(pair)
        final = 'x' if head in 'gkhiuv' else 'q'
    else:
        final = FINALS[tail]
    return [{'i': 'u', 'u': 'i'}.get(head, head) + final]


def migrate(data):
    if sha256(data).hexdigest() != SOURCE:
        raise ValueError('Expected the unmodified PE 0.1.3 frozen table, not a personal dictionary')
    rows, metadata = set(), []

    def add(d, tones, freq, word):
        path = d[::2] + d[1::2]
        suffix = f' {d} {tones} {freq} {word}'
        rows.add(path + ' R' + suffix)
        if d != path:
            rows.add(d + ' D' + suffix)

    for line in data.decode('utf8').splitlines():
        if line.startswith('!'):
            metadata.append(line)
            continue
        path, kind, direct, tones, freq, word = line.split()
        if kind == 'D':
            continue
        if kind != 'R' or path != direct[::2] + direct[1::2] or len(direct) != 2 * len(tones):
            raise ValueError(line)
        for pairs in product(*(convert_pair(direct[i:i+2]) for i in range(0, len(direct), 2))):
            add(''.join(pairs), tones, freq, word)
    add('hvylma', '213', '2000', '回音码')
    add('plyljbjb', '1111', '2000', '拼音加加')
    return ('\n'.join(sorted(rows) + metadata) + '\n').encode('utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path, help='new file; will not overwrite existing files')
    args = parser.parse_args()
    result = migrate(args.source.read_bytes())
    with args.output.open('xb') as output:
        output.write(result)
    print(args.output, len(result.splitlines()), sha256(result).hexdigest())
