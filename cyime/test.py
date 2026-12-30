"""Run the packaged Lua against an in-memory CyIME contract, not Android."""
import ctypes as c
import os, json, re
from zipfile import ZipFile
import yaml
from build import output, version, here

with ZipFile(output) as package:
    assert not package.testzip() and sorted(package.namelist())==['main.lua','manifest.yaml']
    manifest=yaml.safe_load(package.read('manifest.yaml'))
    assert manifest['capabilities']=={'rime':True} and manifest['version']==version
    assert manifest['id']=='io.mortis.flypy.cykeys' and manifest['minHostVersion']=='1.16.14'
    assert manifest['entry']=='main.lua' and manifest['activation']=='multi'
    assert package.read('manifest.yaml')==(here/'manifest.yaml').read_bytes()
    code=package.read(manifest['entry'])
    assert code==(here/'main.lua').read_bytes()

page=(here.parent/'package/mortis_flypy_pe_docs/归鹤配置.html').read_text('utf8')
rows=re.findall(r"(\w+):\['[^']+',([\"'])(.*?)\2\]",page.split('const defaults={')[1].split('};')[0])
assert len(rows)==33,rows
config=''.join('key '+action+' '+keys.replace(chr(92)*2,chr(92))+'\n' for action,_,keys in rows)+'second_aux 0\naux 计 ab\n'
cases=r'''
local id='mortis_flypy_huishou_pe'
local path=id..'.settings.txt'
local disk,settings,mode,chars,deny={},'',nil,nil,false
local function schema(s) assert(s==id) end
host={config={get=function(k) assert(k=='settings');return settings end},rime={
 exists=function(p) assert(p==id..'.schema.yaml' or p==path or not p:match('^mortis_'));return disk[p]~=nil end,
 read=function(p) assert(p==path or p=='mortis_flypy_cy/previous.txt');return disk[p] end,
 write=function(p,t) assert(p==path or p=='mortis_flypy_cy/previous.txt');disk[p]=t;return true end,
 delete=function(p) assert(p==path);disk[p]=nil;return true end,
 setCapitalsMode=function(s,v) schema(s);mode=v end,
 setCommitChars=function(s,v) schema(s);chars=v end,
 deploy=function() return not deny end}}
assert(plugin.onLoad() and not mode and plugin.enableKeys())
disk[id..'.schema.yaml']='installed'
assert(not plugin.enableKeys() and mode=='always' and #chars==42)
for ch in ("!@()[]{}';/.,6789012345-="):gmatch('.') do assert(chars:find(ch,1,true)) end
assert(#plugin.getSettingsSchema()==5 and plugin.applySettings())
settings='key lock ! Tab\nkey segment !';assert(plugin.applySettings() and not disk[path])
assert(plugin.models():find('未检出完整文件',1,true))
disk['t9_ngram.lm']=true;disk['t9_rerank.onnx']=true;disk['t9_rerank.vocab']=true
assert(plugin.models():find('整句重排：文件齐全',1,true))
exported=exported..'backspace_undo 0\ncy_follow 1\nfuzzy z_zh c_ch in_ing\ncorrection neighbor missing extra transpose\n'
exported=exported:gsub('lock ! Tab','lock ! Tab Ctrl+Shift+j Alt+x F11')
assert(exported:find('key raw Enter ~',1,true) and exported:find('key confirm Space',1,true))
settings=exported;assert(not plugin.applySettings() and disk[path]==settings)
assert(not plugin.restoreSettings() and not disk[path]);assert(not plugin.restoreSettings() and disk[path]==settings)
local prev=settings
for _,bad in ipairs({'key lock !',exported..'backspace_undo 1',exported:gsub('backspace_undo 0','backspace_undo 9'),exported..'fuzzy bad',exported:gsub('z_zh','invalid'),exported:gsub('key lock !','key lock Q'),exported:gsub('tone1 .','tone1 6'),exported:gsub('lock !','lock @'),(exported:gsub('second_aux 0.*','second_aux 1'))}) do
  settings=bad; assert(plugin.applySettings() and disk[path]==prev)
end
deny=true;settings=exported:gsub('second_aux 0','second_aux 1');assert(plugin.applySettings() and disk[path]==prev)
plugin.onUnload();assert(mode=='off' and chars=='' and disk[path]==prev)
host.rime=nil;assert(plugin.applySettings() and plugin.enableKeys())
'''
lib=c.CDLL(os.environ.get('RIME_DLL',r'C:\Program Files\Rime\weasel-0.18.0\rime.dll'))
ptr=c.c_void_p
lib.luaL_newstate.restype=ptr
state=ptr(lib.luaL_newstate()); assert state
try:
    lib.luaL_openlibs(state)
    script=('local exported='+json.dumps(config,ensure_ascii=False)+'\n').encode()+b'local plugin=(function()\n'+code+b'\nend)()\n'+cases.encode()
    if lib.luaL_loadstring(state,script) or lib.lua_pcallk(state,0,0,0,0,None):
        lib.lua_tolstring.restype=c.c_char_p
        raise RuntimeError(lib.lua_tolstring(state,-1,None).decode('utf8','replace'))
finally:
    lib.lua_close(state)
print('CyIME package + route, scope, settings, rollback contract PASS')
