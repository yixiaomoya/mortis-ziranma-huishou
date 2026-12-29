"""Validate the built archive without requiring an APK or a desktop Rime engine."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile
import yaml

NAME = 'mortis_pyjj_huishou_pe'
DOCS = 'mortis_pyjj_pe_docs'
ROOT = Path(__file__).resolve().parent


def audit(z):
    assert z.testzip() is None
    files = {NAME+'.schema.yaml', NAME+'_plain.schema.yaml', NAME+'.txt',
             'lua/'+NAME+'.lua', 'xime.custom.yaml'}
    files.update(DOCS+'/'+item for item in ('LICENSE', 'SOURCES.md', '手机使用说明.md',
        'LICENSE-jieba.txt', 'LICENSE-pypinyin.txt', 'LICENSE-phrase-pinyin-data.txt',
        'LICENSE-pinyin-data.txt', 'LICENSE-Unicode.txt', 'LICENSE-GPL-3.0.txt', 'LICENSE-LGPL-3.0.txt'))
    assert set(z.namelist()) == files and len(files) == len(z.namelist())
    for f in files - {NAME+'_plain.schema.yaml'}:
        assert z.read(f) and z.read(f) == (ROOT/'package'/f).read_bytes(), f
    config = yaml.safe_load(z.read(NAME+'.schema.yaml'))
    assert config['translator']['prism'] == NAME
    assert config['translator']['dictionary'] == 'rime_ice'
    assert config['menu']['alternative_select_keys'] == '!@#$%'
    assert config['engine']['processors'][0] == 'lua_processor@*'+NAME+'*P'
    assert config['engine']['translators'][0] == 'lua_translator@*'+NAME+'*T'
    assert {x['name'] for x in config['switches']} == {'ascii_mode'} | {NAME+'_'+k for k in ('normal','context','manual','private','local')}
    for suffix in ('','_plain'):
        obj = yaml.safe_load(z.read(NAME+suffix+'.schema.yaml'))
        meta = obj['schema']
        assert meta['schema_id'] == NAME+suffix and meta['input_scheme']=='external'
        assert meta['name']=='回音码·PE'+('·无注释' if suffix else '')
        assert meta['version']==config['schema']['version'] and meta['language']=='zh'
        if suffix:
            assert obj['__include'] == NAME+'.schema:/' and set(obj)=={'__include','schema'}
    keyboard = yaml.safe_load(z.read('xime.custom.yaml'))['keyboard']
    assert set(keyboard)=={'qwerty_mortis_pyjj_pe_hints'}
    section=keyboard['qwerty_mortis_pyjj_pe_hints']
    assert section['schemas']==[NAME] and section['geometry']['shift_key'] is True
    rows=['qwertyuiop','asdfghjkl','zxcvbnm']
    assert section['layout']['rows']==list(map(list,rows))
    labels='er:ing ei e en eng iong:ong ch:u sh:i uo:o ou a ai ao an ang uang:iang ian iao in ün:un uai:ueüe uan:üan zh:ü/ui ia:ua iu ie'.split()
    assert set(section['keys'])==set(''.join(rows))
    for key, label in zip(''.join(rows), labels, strict=True):
        k=section['keys'][key]
        assert k['tap']=={'value':key,'label':key} and k['long_press']['values']==[key,key.upper()]
        hints=[k[d] for d in ('swipe_up','swipe_down') if d in k]
        assert [h['label'] for h in hints]==label.split(':')
        assert all(h['action']=='none' and h['display']=='key' and len(h['label'])<=4 for h in hints)
    data=z.read(NAME+'.txt')
    assert sha256(data).hexdigest()=='3e57e9fec8e27e4daece334cae4cdf11d1481e06637c580ac0f7a08fcff39d8a'
    rows, reverse, direct, stats = [], set(), set(), Counter()
    for line in data.decode('utf8').splitlines():
        if line.startswith('!'):
            stats[line[:2]]+=1
            continue
        path, kind, d, tones, weight, word = line.split()
        assert kind in ('R','D') and re.fullmatch('[a-z]+',d) and re.fullmatch('[1-5]+',tones)
        assert len(d)==2*len(tones)==2*len(word) and int(weight)>0
        r=d[::2]+d[1::2]
        assert path==(r if kind=='R' else d) and (kind=='R' or r!=d)
        (reverse if kind=='R' else direct).add((d,tones,weight,word))
        stats[kind]+=1
        rows.append(line)
    assert rows==sorted(set(rows))
    assert direct=={x for x in reverse if x[0]!=x[0][::2]+x[0][1::2]}
    readings={(d,word) for d,_,_,word in reverse}
    for word, forms in {'安':'af of','儿':'eq oq','偶':'op','女':'nv','绿':'lv','快':'kx',
            '熊':'xy','光':'gh','江':'jh','中':'vy','吃':'ui','是':'ii','略':'lx',
            '月':'yx','局':'ju jv','去':'qu qv','需':'xu xv','鱼':'yu yv',
            '计算机':'jiscji','人工智能':'rrgyvint','回音码':'hvylma','拼音加加':'plyljbjb'}.items():
        for d in forms.split():
            assert (d,word) in readings, (word,d)
    print('ZIP, schema, keyboard, frozen index PASS',dict(stats))


if __name__=='__main__':
    version=yaml.safe_load((ROOT/'package'/(NAME+'.schema.yaml')).read_bytes())['schema']['version']
    with ZipFile(ROOT/f'回音码-PE-{version}.zip') as z:
        audit(z)
