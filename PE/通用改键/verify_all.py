from pathlib import Path
from zipfile import ZipFile
import os,ctypes as c,sys,tempfile,re
import yaml
from build import archive,base
root=base.parents[1]
with ZipFile(archive) as z:
    assert z.testzip() is None and set(z.namelist())=={'main.lua','manifest.yaml'}
    code=z.read('main.lua');assert code==(base/'plugin/main.lua').read_bytes()
    assert z.read('manifest.yaml')==(base/'plugin/manifest.yaml').read_bytes()
lib=c.CDLL(os.environ.get('RIME_DLL',r'C:\Program Files\Rime\weasel-0.18.0\rime.dll'))
lib.luaL_newstate.restype=c.c_void_p;state=c.c_void_p(lib.luaL_newstate());assert state
try:
    lib.luaL_openlibs(state)
    script=b'local plugin=(function()\n'+code+b'\nend)()\n'+r"""
local calls,fields={},{}
local ids={'mortis_ziranma_pe_gen2_std','mortis_ziranma_huishou_pe_std','mortis_flypy_huishou_pe_std','mortis_pyjj_huishou_pe_std','mortis_xundao_pe_std'}
local function cap(s,m) assert(m=='always');calls[#calls+1]=s;return true end
local function chars(s,x) assert(calls[#calls]==s and #x==42 and not x:match('%a'));for i=33,126 do local ch=string.char(i);assert((x:find(ch,1,true)~=nil)==(not ch:match('%a'))) end;calls[#calls+1]=s;return true end
local rows={{schemaId=ids[1],isEnabled=true},{schema_id=ids[2],enabled=1},{id=ids[3],enabled='true'},[ids[4]]={enabled=true},[ids[5]]={enabled=true},{id='not_ours',enabled=true},{id='mortis_xundao_pe_digits',enabled=true}}
host={config={get=function(k) return fields[k] end},rime={schemas=function() return rows end,setCapitalsMode=cap,setCommitChars=chars}}
assert(plugin.onLoad() and #calls==0 and plugin.checkSchemes():find('gen2') and #calls==0)
assert(plugin.generate():sub(1,7)=='mpeadou' and plugin.resetCode():sub(1,7)=='mpeaaal' and plugin.toneCode():sub(1,7)=='mpetone')
assert(plugin.routeStandard():find('已登记按键',1,true) and #calls==10)
for i,v in ipairs(ids) do assert(calls[i*2-1]==v and calls[i*2]==v) end
calls={};rows={{id=ids[1],enabled=false},ids[2],{id=ids[3],enabled=true},{id=ids[3],enabled=false},{id='mortis_xundao_pe_digits',enabled=true},{id='not_ours',enabled=true}}
local msg=plugin.routeStandard();assert(msg:find('状态冲突') and msg:find('仅旧入口') and #calls==0)
rows={{id=ids[1],enabled=true}};host.rime.setCommitChars=nil;assert(plugin.routeStandard():find('缺少') and #calls==0)
host.rime.setCommitChars=function() error('stub') end;assert(plugin.routeStandard():find('符号登记失败') and #calls==1)
host.rime.setCapitalsMode=function() return false end;assert(plugin.routeStandard():find('大写登记失败'))
host.rime.schemas=function() error('stub') end;assert(plugin.checkSchemes():find('无法'))
host.rime=nil;assert(plugin.generate():sub(1,7)=='mpeadou' and plugin.checkSchemes():find('无法',1,true))
local form=plugin.getSettingsSchema();local seen={};local count=0;local items={}
for _,row in ipairs(form) do
 assert(not items[row.key]);items[row.key]=row
 if row.type=='button' then assert(type(plugin[row.key])=='function') end
end
assert(items.infoCode and items.pureCode and items.inspectKeys)
assert(plugin.infoCode():sub(1,7)=='mpeinfo' and plugin.pureCode():sub(1,7)=='mpepure')
local function query(i) return 'mpek'..string.char(97+math.floor((i-1)/26),97+(i-1)%26)..'u' end
for i,title in ipairs(items.target.options) do
 fields.target=title;assert(plugin.inspectKeys():sub(1,7)==query(i))
 for j,key in ipairs(items.binding.options) do
  fields.binding=key;local value=plugin.generate():sub(1,7)
  local n=key=='，' and 18 or key=='。' and 17 or j-1
  if value:sub(1,3)=='mpe' then
   local x,y,z,h=value:byte(4,7);x,y,z=x-97,y-97,z-97;assert(676*x+26*y+z==i*64+n and h==97+(11+3*x+5*y+7*z)%26)
   if j<=43 then assert(not seen[value]);seen[value]=true;count=count+1 else assert(seen[value]) end
  else assert((i>=8 and i<=12 and j>=7 and j<=11) or ((i==18 or i==19) and j>=2 and j<=11)) end
 end
end
assert(#items.target.options==33 and #items.binding.options==45 and count==1374)
fields.target='轻声';assert(plugin.inspectKeys():sub(1,7)=='mpekalu')
fields.target='四声';assert(plugin.inspectKeys():sub(1,7)=='mpekaku')
""".encode()
    if lib.luaL_loadstring(state,script) or lib.lua_pcallk(state,0,0,0,0,None):
        lib.lua_tolstring.restype=c.c_char_p;raise RuntimeError(lib.lua_tolstring(state,-1,None).decode())
finally:lib.lua_close(state)
print('Universal plugin identity, wire format, scope and fallback PASS')
temp=tempfile.TemporaryDirectory(prefix='mortis_pe_');test=Path(temp.name)
apk=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads'/'CyIME-1.16.14-coexist-arm64-v8a.apk.1'
with ZipFile(apk) as z:
    for f in z.namelist():
        if f.startswith('assets/rime_ice/') and (f.endswith('.dict.yaml') or f.endswith(('/rime_ice.schema.yaml','/symbols_v.yaml'))) or f=='assets/rime_chinese/cyime_particle_shortcuts.yaml':
            path=(test/f.split('/',2)[2]).resolve();assert path.is_relative_to(test.resolve());path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists():path.write_bytes(z.read(f))
entries=[];versions={}
for d,title in [('PE','墨然码'),('PE-小鹤双拼','归鹤码'),('PE-拼音加加','回音码'),('PE-首道双拼','循道码')]:
    project=root/d if d=='PE' else root.parent/d; schema=(project/'package/mortis_ziranma_pe_gen2_std.schema.yaml') if d=='PE' else next((project/'package').glob('*_std.schema.yaml'));meta=yaml.safe_load(schema.read_bytes())['schema'];entry=meta['schema_id'];entries.append(entry);versions[entry]=title+' '+meta['version']
    with ZipFile(project/(title+'-PE-'+meta['version']+'.zip')) as z:
        assert z.testzip() is None and z.read(schema.name)==schema.read_bytes()
        for item in z.namelist():
            assert z.read(item)==(project/'package'/item).read_bytes()
        z.extractall(test)
assert len(set(entries))==4
(test/'default.yaml').write_text(yaml.safe_dump({
    'config_version':'1','schema_list':[{'schema':entry} for entry in entries],
    'punctuator':{'full_shape':{},'half_shape':{',':'，','.':'。'}}},allow_unicode=True),encoding='utf8')
(test/'custom_phrase.txt').write_text('专属短语\txabc\t500\n',encoding='utf8')
os.chdir(test)
r=c.CDLL(os.environ.get('RIME_DLL',r'C:\Program Files\Rime\weasel-0.18.0\rime.dll'))
S=c.c_char_p;I=c.c_int;V=c.c_void_p
class Traits(c.Structure):_fields_=[('n',I)]+[(k,S) for k in 'abcdef']+[('modules',V),('level',I),('log',S),('p',S),('d',S)]
class Candidate(c.Structure):_fields_=[('text',S),('comment',S),('v',V)]
class Context(c.Structure):_fields_=[('sz',I)]+[(k,I) for k in 'abcd']+[('pre',S)]+[(k,I) for k in 'efghn']+[('cands',c.POINTER(Candidate)),('keys',S),('preview',S),('labels',V)]
class Commit(c.Structure):_fields_=[('sz',I),('text',S)]
t=Traits(c.sizeof(Traits)-4,bytes(test),bytes(test),b'Test',b'test',b'1',b'rime.test',None,2,b'')
r.RimeSetup(c.byref(t));r.RimeInitialize(c.byref(t));r.RimeStartMaintenance(1);r.RimeJoinMaintenanceThread()
r.RimeCreateSession.restype=V;sid=V(r.RimeCreateSession());assert sid.value
def view(session=sid,raw=False):
    ctx=Context(c.sizeof(Context)-4);words=[];pre=''
    if r.RimeGetContext(session,c.byref(ctx)):
        pre=(ctx.pre or b'').decode()
        words=[ctx.cands[i].text.decode() for i in range(ctx.n)];r.RimeFreeContext(c.byref(ctx))
    if not raw:
        pre=pre.partition(' · ')[0].replace('〔','').replace('〕','')
    return pre,words
def send(keys,clear=True,quiet=False,uppercase=None,session=sid,raw=False):
    if clear:r.RimeClearComposition(session)
    text=''
    for ch in keys:
        # In test sequences, ` represents Ctrl+backslash, not a literal grave.
        k,m={'`':(92,4),'\x03':(126,0),'\x01':(106,4),'\x02':(59,4),'_':(0xff54,0),'\t':(0xff09,0),'~':(0xff09,1),'\b':(0xff08,0),'\r':(0xff0d,0),'\x1b':(0xff1b,0)}.get(ch,(ord(ch),int(ch.isupper())))
        if uppercase and ch.isupper():k,m=uppercase(ch)
        r.RimeProcessKey(session,k,m);co=Commit(c.sizeof(Commit)-4)
        if r.RimeGetCommit(session,c.byref(co)):
            text+=co.text.decode();r.RimeFreeCommit(c.byref(co))
    pre,w=view(session,raw)
    if not quiet:print(keys,repr(text),pre,w,flush=True)
    return text,pre,w

try:
    for i,entry in enumerate(entries):
        r.RimeClearComposition(sid);assert r.RimeSelectSchema(sid,entry.encode())
        prefix=entry.removesuffix('_std');r.RimeSetOption(sid,(prefix+'_private').encode(),1)
        for q,part in [('mpeinfo',versions[entry]),('mpepure','临时'),('mpeview','锁定声母'),('mpekalu','轻声'),('mpekaku','四声')]+[('mpek'+chr(97+j//26)+chr(97+j%26)+'u','换项') for j in range(33)]:
            text,pre,page=send(q,quiet=True,raw=True);assert not text and part in pre and part in page[0],(entry,q,pre,page)
            assert send('n',clear=False,quiet=True)==('','',[])
        for keys in ('mpetone','`mpetone','`mpetone'):
            text,pre,page=send(keys,quiet=True,raw=True);assert not text and '确认' in page[0] and '确认' in pre,(entry,keys,pre,page)
            assert send('n',clear=False,quiet=True)==('','',[])
        assert '已启用' in send('mpetoney',quiet=True)[2][0]
        assert '补' in send('bu3',quiet=True)[2]
        assert '已应用' in send('mpeadouy',quiet=True)[2][0]
        assert send('b%u3 ',quiet=True)[0]=='补'
        assert len(list(test.glob('*.pe-bindings.txt')))==i+1
        print(entry,'tone prompt / confirm / old codes PASS')
    for entry in entries:
        r.RimeClearComposition(sid);assert r.RimeSelectSchema(sid,entry.encode())
        assert send('b%u3 ',quiet=True)[0]=='补'
        assert '已应用' in send('mpeaaaly',quiet=True)[2][0]
        assert send('b!u3 ',quiet=True)[0]=='补'
        assert '已恢复' in send('mpetoney',quiet=True)[2][0]
        assert send('bu3',quiet=True)[0]
    print('4 standard schemas / persisted settings and isolation PASS')
finally:r.RimeDestroySession(sid);r.RimeFinalize();os.chdir(root);temp.cleanup()
