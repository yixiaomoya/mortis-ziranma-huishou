from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import yaml
base=Path(__file__).resolve().parent
meta=yaml.safe_load((base/'plugin/manifest.yaml').read_bytes())
assert meta['id']=='io.mortis.ziranma.peconfig' and meta['activation']=='multi'
archive=base/('墨然回首-通用改键-'+meta['version']+'.xipk')
if __name__=='__main__':
    with ZipFile(archive,'w',ZIP_DEFLATED) as z:
        for item in ['main.lua','manifest.yaml']:z.write(base/'plugin'/item,item)
    print(archive.name)
