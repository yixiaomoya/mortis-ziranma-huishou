"""Validate the built archive without requiring an APK or a desktop Rime engine."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile
import yaml

NAME = 'mortis_xundao_pe'
ENTRY = NAME+'_std'
DOCS = 'mortis_xundao_pe_docs'
ROOT = Path(__file__).resolve().parent


def audit(z):
    assert z.testzip() is None
    files = {ENTRY+'.schema.yaml', NAME+'.std.txt',
             'lua/'+'mortis_xundao_pe_std_v0_1_9'+'.lua', DOCS+'/循道配置.html'}
    files.update(DOCS+'/'+item for item in ('LICENSE', 'SOURCES.md', '手机使用说明.md',
        'LICENSE-jieba.txt', 'LICENSE-pypinyin.txt', 'LICENSE-phrase-pinyin-data.txt',
        'LICENSE-pinyin-data.txt', 'LICENSE-Unicode.txt', 'LICENSE-GPL-3.0.txt', 'LICENSE-LGPL-3.0.txt'))
    assert set(z.namelist()) == files and len(files) == len(z.namelist())
    for f in files:
        assert z.read(f) and z.read(f) == (ROOT/'package'/f).read_bytes(), f
    config = yaml.safe_load(z.read(ENTRY+'.schema.yaml'))
    assert config['translator']['prism'] == ENTRY
    assert config['translator']['dictionary'] == 'rime_ice'
    assert config['menu'] == {'page_size':5}
    assert config['engine']['processors'][0] == 'lua_processor@*'+'mortis_xundao_pe_std_v0_1_9'+'*P'
    assert config['engine']['translators'][0] == 'lua_translator@*'+'mortis_xundao_pe_std_v0_1_9'+'*T'
    assert {x['name'] for x in config['switches']} == {'ascii_mode'} | {NAME+'_'+k for k in ('normal','context','manual','private','local','fuzzy','second_aux','pure_first')}
    assert all('reset' not in x for x in config['switches'] if x['name']!='ascii_mode')
    assert 'Copyright (c) 2023 浩瀚猫' in z.read(DOCS+'/SOURCES.md').decode('utf8')
    meta=config['schema']
    assert (meta['schema_id'],meta['name'],meta['language'],meta['input_scheme'])==(ENTRY,'循道码·标准26键 0.1.9 正式版','zh','external')
    version=meta['version']
    for f in ('lua/'+'mortis_xundao_pe_std_v0_1_9'+'.lua',DOCS+'/手机使用说明.md'):
        assert version in z.read(f).decode('utf8').splitlines()[0].replace('｜',' ').split()
    page=z.read(DOCS+'/循道配置.html').decode('utf8')
    assert NAME in page and 'cy_follow' in page and 'backspace_undo' in page
    data=z.read(NAME+'.std.txt')
    assert sha256(data).hexdigest()=='5db6d7983dca5ded4e73ccbbf624985f16c9ad918c4bfb5ea19dc244f6d764f6'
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
    assert stats['!A']==28407
    assert rows==sorted(set(rows))
    assert direct=={x for x in reverse if x[0]!=x[0][::2]+x[0][1::2]}
    readings={(d,word) for d,_,_,word in reverse}
    for pair in 'aa啊 ai爱 an安 ay昂 ao奥 ue饿 ui诶 en恩 uf鞥 er儿 oo哦 ou欧 ee社 ei是 ef生 dk嗲 dk扽 jk家 gw瓜 xl学 lb略 nb虐 nv女 ju居 jv居'.split():
        assert (pair[:2],pair[2:]) in readings,pair
    assert ('jistji','计算机') in readings and ('rkghvinf','人工智能') in readings
    print('ZIP, schema, settings, frozen index PASS',dict(stats))


if __name__=='__main__':
    version=yaml.safe_load((ROOT/'package'/(ENTRY+'.schema.yaml')).read_bytes())['schema']['version']
    with ZipFile(ROOT/f'循道码-PE-{version}.zip') as z:
        audit(z)
