"""Rebuild the versioned archive from the reviewed file list only."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from io import BytesIO
from hashlib import sha256
base = Path(__file__).resolve().parent
source = base / 'plugin'
archive = base / '墨然回首-通用改键-0.1.16.xipk'
entries = [
    ('main.lua', (2027, 1, 2, 4, 15, 0), 0, 25165824),
    ('manifest.yaml', (2027, 1, 2, 4, 15, 0), 0, 25165824),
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
