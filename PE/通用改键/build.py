from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
here = Path(__file__).resolve().parent
with ZipFile(here / 'mortis-pe-config-0.1.13.xipk', 'w') as archive:
    for name in ('manifest.yaml', 'main.lua'):
        archive.writestr(ZipInfo(name), (here / name).read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
