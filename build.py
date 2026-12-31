"""Build the CyIME archive from the frozen PE package only (Python standard library)."""
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

here = Path(__file__).resolve().parent
package = here / 'package'
name = 'mortis_flypy_huishou_pe'
docs = package / 'mortis_flypy_pe_docs'
entry = name + '_std'
schema = package / f'{entry}.schema.yaml'
module = package / 'lua' / f'{entry}.lua'
manual = docs / '手机使用说明.md'
notices = (
    'LICENSE', 'SOURCES.md', 'LICENSE-jieba.txt', 'LICENSE-pypinyin.txt',
    'LICENSE-pinyin-data.txt', 'LICENSE-phrase-pinyin-data.txt', 'LICENSE-Unicode.txt',
    'LICENSE-GPL-3.0.txt', 'LICENSE-LGPL-3.0.txt',
)
files = [schema, package / f'{name}.std.txt', module, manual, docs / '归鹤配置.html',
         *(docs / n for n in notices)]
for path in files:
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f'PE 资源缺失或为空：{path}')

match = re.search(r'''^  version:[ \t]*['"]?(\d+\.\d+\.\d+)['"]?[ \t]*$''',
                  schema.read_text('utf-8-sig'), re.M)
if not match:
    raise ValueError('PE 方案缺少 x.y.z 格式的版本号')
version = match[1]
archive = here / f'归鹤码-PE-{version}.zip'
for path in (module, manual):
    with path.open(encoding='utf-8-sig') as stream:
        if version not in stream.readline().replace('｜', ' ').split():
            raise ValueError(f'{path.name} 标题版本与方案不一致：{version}')

# Keep reproducible timestamps and permissions for every branch.
with ZipFile(archive, 'w') as z:
    def put(filename, data):
        info = ZipInfo(filename)
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)

    for path in files:
        put(path.relative_to(package).as_posix(), path.read_bytes())
print(archive, archive.stat().st_size)
