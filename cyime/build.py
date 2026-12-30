from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

here = Path(__file__).resolve().parent
version = re.search(r'^version: ([0-9.]+)$', (here/'manifest.yaml').read_text('utf8'), re.M)[1]
output = here.parent/f'归鹤码-CyIME-{version}.xipk'
if __name__ == '__main__':
    with ZipFile(output,'w',ZIP_DEFLATED) as package:
        for name in ('manifest.yaml','main.lua'):
            package.write(here/name,name)
    print(output)
