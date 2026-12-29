"""Build the CJIME archive from the frozen PE package only (Python standard library)."""
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

here = Path(__file__).resolve().parent
package = here / 'package'
name = 'mortis_shoudao_huishou_pe'
docs = package / 'mortis_shoudao_pe_docs'
schema = package / f'{name}.schema.yaml'
module = package / 'lua' / f'{name}.lua'
manual = docs / '手机使用说明.md'
notices = (
    'LICENSE', 'SOURCES.md', 'LICENSE-jieba.txt', 'LICENSE-pypinyin.txt',
    'LICENSE-pinyin-data.txt', 'LICENSE-phrase-pinyin-data.txt', 'LICENSE-Unicode.txt',
    'LICENSE-GPL-3.0.txt', 'LICENSE-LGPL-3.0.txt',
)
files = [schema, package / 'xime.custom.yaml', package / f'{name}.txt', module, manual,
         *(docs / n for n in notices)]
for path in files:
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f'PE 资源缺失或为空：{path}')

match = re.search(r'''^  version:[ \t]*['"]?(\d+\.\d+\.\d+)['"]?[ \t]*$''',
                  schema.read_text('utf-8-sig'), re.M)
if not match:
    raise ValueError('PE 方案缺少 x.y.z 格式的版本号')
version = match[1]
archive = here / f'回首码-PE-{version}.zip'
for path in (module, manual):
    with path.open(encoding='utf-8-sig') as stream:
        if version not in stream.readline().replace('｜', ' ').split():
            raise ValueError(f'{path.name} 标题版本与方案不一致：{version}')

# 两个入口都依赖 CJIME V2.8 的 external 数字透传。
plain = f"""__include: {name}.schema:/
schema:
  schema_id: {name}_plain
  name: 回首码·无注释
  version: '{version}'
  language: zh
  input_scheme: external
  author: [逸筱墨]
  description: 首道双拼，使用宿主键盘，与回首码共用词表和学习数据。
"""

with ZipFile(archive, 'w', ZIP_DEFLATED, compresslevel=9) as z:
    for path in files:
        z.writestr(path.relative_to(package).as_posix(), path.read_bytes())
    z.writestr(f'{name}_plain.schema.yaml', plain)
print(archive, archive.stat().st_size)
