"""Pack only the stand-alone PC runtime, manual and notices."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re

base = Path(__file__).resolve().parent
package = base / 'package'
name = 'mortis_quanfu'
runtime = [name+'.schema.yaml', name+'.lex', 'lua/'+name+'.lua',
           name+'_vertical.schema.yaml', 'icons/'+name+'.ico']
version = re.search(r"^  version: '(\d+\.\d+\.\d+)'$", (package/runtime[0]).read_text('utf8'), re.M)[1]
archive = base / f'全复码-PC-{version}.zip'
docs = ['README.md', '全复码配置.html', 'SOURCES.md', 'LICENSE', 'LICENSE-jieba.txt', 'LICENSE-pypinyin.txt',
        'LICENSE-pinyin-data.txt', 'LICENSE-phrase-pinyin-data.txt', 'LICENSE-Unicode.txt',
        'LICENSE-GPL-3.0.txt', 'LICENSE-LGPL-3.0.txt']
files = runtime + ['mortis_quanfu_docs/'+f for f in docs]

def vertical_schema(main):
    """Keep both standalone schemas in sync without a runtime include."""
    for old, new in [
        ('schema_id: '+name+'\n', 'schema_id: '+name+'_vertical\n'),
        ('name: 全复码·横排', 'name: 全复码·竖排'),
        ('horizontal: true', 'horizontal: false'),
        ('type: horizontal', 'type: vertical'),
        ('candidate_spacing: 21', 'candidate_spacing: 8'),
    ]:
        if main.count(old) != 1:
            raise ValueError('无法同步竖排配置: '+old)
        main = main.replace(old, new)
    return '# 由 build.py 根据横排主方案生成。\n' + main


if __name__ == '__main__':
    vertical = vertical_schema((package/runtime[0]).read_text('utf8'))
    (package/runtime[3]).write_text(vertical, encoding='utf8', newline='\n')
    for f in files:
        if not (package/f).stat().st_size:
            raise ValueError(f)
    for f in [runtime[2], 'mortis_quanfu_docs/README.md', '../README.md']:
        if version not in (package/f).read_text('utf8').splitlines()[0].split():
            raise ValueError('版本不一致: '+f)
    with ZipFile(archive, 'w', ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            z.write(package/f, f)
    print(archive, archive.stat().st_size)
