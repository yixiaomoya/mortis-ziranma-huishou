"""Rebuild the versioned archive from the reviewed file list only."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from io import BytesIO
from hashlib import sha256
base = Path(__file__).resolve().parent
source = base / 'package'
archive = base / '墨然码-PE-0.1.15.zip'
entries = [
    ('lua/mortis_ziranma_pe_gen2_std_v0_1_15.lua', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2.std.txt', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/LICENSE', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/LICENSE-GPL-3.0.txt', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/LICENSE-LGPL-3.0.txt', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/LICENSE-Unicode.txt', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/LICENSE-jieba.txt', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/LICENSE-phrase-pinyin-data.txt', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/LICENSE-pinyin-data.txt', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/LICENSE-pypinyin.txt', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/SOURCES.md', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/墨然配置.html', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_docs/手机使用说明.md', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('mortis_ziranma_pe_gen2_std.schema.yaml', (2027, 1, 2, 4, 15, 0), 0, 25165824),
]

def make():
    data = BytesIO()
    with ZipFile(data, 'x') as z:
        for name, stamp, system, attrs in entries:
            file = source / name
            if not file.resolve().is_relative_to(source.resolve()) or file.is_symlink():
                raise ValueError(name)
            info = ZipInfo(name, stamp)
            info.create_system = system
            info.external_attr = attrs
            z.writestr(info, file.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    return data.getvalue()

if __name__ == '__main__':
    payload = make()
    if archive.exists() and archive.read_bytes() != payload:
        raise FileExistsError('Back up the previous archive before rebuilding.')
    if not archive.exists():
        with archive.open('xb') as stream:
            stream.write(payload)
    print(archive.name, sha256(payload).hexdigest())
