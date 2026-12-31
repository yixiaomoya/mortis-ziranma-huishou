from pathlib import Path
from zipfile import ZipFile
import os,ctypes as c,sys,tempfile,re
import yaml
here=Path(__file__).resolve().parent
name='mortis_flypy_huishou_pe'
temp=tempfile.TemporaryDirectory(prefix='mortis_pe_');test=Path(temp.name)
if len(sys.argv)<2: raise SystemExit('Usage: python -B test.py CyIME.apk')
apk=Path(sys.argv[1])
with ZipFile(apk) as z:
    for f in z.namelist():
        if f.startswith('assets/rime_ice/') and (f.endswith('.dict.yaml') or f.endswith(('/rime_ice.schema.yaml','/symbols_v.yaml'))) or f=='assets/rime_chinese/cyime_particle_shortcuts.yaml':
            path=test/f.split('/',2)[2];path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists():path.write_bytes(z.read(f))
version=re.search(r"version: '([0-9.]+)'",(here/'package'/f'{name}.schema.yaml').read_text('utf8'))[1]
with ZipFile(here/f'归鹤码-PE-{version}.zip') as z:
    assert z.testzip() is None
    entries=[name]
    assert 'xime.custom.yaml' not in z.namelist()
    assert [n for n in z.namelist() if n.endswith('.schema.yaml')]==[name+'.schema.yaml']
    for n in z.namelist():assert z.read(n)==(here/'package'/n).read_bytes(),n
    meta=yaml.safe_load(z.read(f'{name}.schema.yaml'))
    assert meta['schema']['input_scheme']=='external' and meta['menu']=={'page_size':5}
    assert meta['engine']['processors'][0].startswith('lua_processor')
    assert 'mortis_flypy_pe_docs/归鹤配置.html' in z.namelist()
    z.extractall(test)
(test/'default.yaml').write_text(yaml.safe_dump({
    'config_version':'1','schema_list':[{'schema':entry} for entry in entries],
    'punctuator':{'full_shape':{},'half_shape':{',':'，','.':'。'}}},allow_unicode=True),encoding='utf8')
(test/'custom_phrase.txt').write_text('专属短语\txabc\t500\n',encoding='utf8')
import atexit
atexit.register(os.chdir,here)
settings=test/f'{name}.settings.txt'
if os.getenv('CUSTOM_TEST'):
    settings.write_text('key lock ! Tab % Ctrl+Shift+j Alt+F8 F9\nkey segment @ Shift+Tab &\nsecond_aux 1\naux 计 yj\naux 计 zs\naux 算 sz\naux 机 mj\naux 人 rr\n',encoding='utf8')
if os.getenv('RULE_TEST'):
    settings.write_text('fuzzy z_zh c_ch s_sh n_l f_h r_l an_ang en_eng in_ing ian_iang uan_uang\ncorrection neighbor transpose missing extra\n',encoding='utf8')
undo_mode=os.getenv('UNDO_TEST')
if undo_mode:
    settings.write_text('key undo BackSpace %\naux 算 sz\naux 计 yj\nbackspace_undo '+undo_mode+'\n',encoding='utf8')
if os.getenv('NAV_TEST')=='legacy':
    settings.write_text('key up Up\nkey down Down\nkey confirm Space Enter\n',encoding='utf8')
if os.getenv('NAV_TEST')=='custom':
    settings.write_text('key up %\nkey down & Ctrl+Down\n',encoding='utf8')
os.chdir(test)
r=c.CDLL(os.environ.get('RIME_DLL',r'C:\Program Files\Rime\weasel-0.18.0\rime.dll'))
S=c.c_char_p;I=c.c_int;V=c.c_void_p
class Traits(c.Structure):_fields_=[('n',I)]+[(k,S) for k in 'abcdef']+[('modules',V),('level',I),('log',S),('p',S),('d',S)]
class Candidate(c.Structure):_fields_=[('text',S),('comment',S),('v',V)]
class Context(c.Structure):_fields_=[('sz',I)]+[(k,I) for k in 'abcd']+[('pre',S)]+[(k,I) for k in 'efghn']+[('cands',c.POINTER(Candidate)),('keys',S),('preview',S),('labels',V)]
class Commit(c.Structure):_fields_=[('sz',I),('text',S)]
t=Traits(c.sizeof(Traits)-4,bytes(test),bytes(test),b'Test',b'test',b'1',b'rime.test',None,2,b'')
r.RimeSetup(c.byref(t));r.RimeInitialize(c.byref(t));r.RimeStartMaintenance(1);r.RimeJoinMaintenanceThread()
import string
compiled=next((test/d/f'{name}.schema.yaml') for d in ('test','build') if (test/d/f'{name}.schema.yaml').exists())
obj=yaml.safe_load(compiled.read_text('utf8'))
assert set(string.ascii_letters+string.digits+string.punctuation)<=set(obj['speller']['alphabet'])
assert obj['grammar']['language']=='wanxiang-lts-zh-hans' and obj['translator']['contextual_suggestions']
for k,v in {'ngram_model':'t9_ngram','sentence_model':'t9_rerank'}.items():assert obj['t9'][k]==v,(k,obj['t9'][k])
assert obj['cylm']['model']=='cylm_model.lm'
print('CyIME ZIP without plugin / alphabet / host models PASS')
follow=os.getenv('FOLLOW_TEST')
if follow:
    for n,body in [('double_pinyin_flypy', ['"speller/algebra":', '  - "fuzz/^zh/z/"','"translator/enable_correction": true']),('rime_ice',['"translator/cyime_extra_letter_correction": false'])]:
        (test/f'{n}.custom.yaml').write_text('patch:\n  # BEGIN CYIME SPELLING\n  '+'\n  '.join(body)+'\n  # END CYIME SPELLING\n',encoding='utf8')
    if follow=='off':settings.write_text('cy_follow 0\n',encoding='utf8')
    if follow=='manual':settings.write_text('fuzzy n_l\ncorrection extra\n',encoding='utf8')
    if follow=='host':(test/(name+'.host.txt')).write_text('fuzzy n_l\ncorrection extra\n',encoding='utf8')
r.RimeCreateSession.restype=V;sid=V(r.RimeCreateSession());assert sid.value
def view(session=sid,raw=False):
    ctx=Context(c.sizeof(Context)-4);words=[];pre=''
    if r.RimeGetContext(session,c.byref(ctx)):
        pre=(ctx.pre or b'').decode()
        words=[ctx.cands[i].text.decode() for i in range(ctx.n)];r.RimeFreeContext(c.byref(ctx))
    if not raw:
        pre=pre.partition(' · ')[0].replace('〔','').replace('〕','')
    return pre,words
def send(keys,clear=True,quiet=False,uppercase=None,session=sid):
    if clear:r.RimeClearComposition(session)
    text=''
    for ch in keys:
        # In test sequences, ` represents Ctrl+backslash, not a literal grave.
        k,m={'`':(92,4),'\x03':(126,0),'\x01':(106,4),'\x02':(59,4),'_':(0xff54,0),'\t':(0xff09,0),'~':(0xff09,1),'\b':(0xff08,0),'\r':(0xff0d,0),'\x1b':(0xff1b,0)}.get(ch,(ord(ch),int(ch.isupper())))
        if uppercase and ch.isupper():k,m=uppercase(ch)
        r.RimeProcessKey(session,k,m);co=Commit(c.sizeof(Commit)-4)
        if r.RimeGetCommit(session,c.byref(co)):
            text+=co.text.decode();r.RimeFreeCommit(c.byref(co))
    pre,w=view(session)
    if not quiet:print(keys,repr(text),pre,w,flush=True)
    return text,pre,w
assert send('jsj')[2], 'no candidates'
def tap(i):
    assert r.RimeSelectCandidateOnCurrentPage(sid,i)
    co=Commit(c.sizeof(Commit)-4)
    if r.RimeGetCommit(sid,c.byref(co)):
        text=co.text.decode();r.RimeFreeCommit(c.byref(co));return text
    return ''
def option(s,on):r.RimeSetOption(sid,(name+'_'+s).encode(),int(on))
def key(s,**kw):return send(s,quiet=True,**kw)


hx,vowel,head,tail,label,lockcode,conflict,resetcode=('hxdk', 'r', 'fs', 'ig', '归鹤码', 'mpeadou', 'mpeacyh', 'mpeaaal')

def trial():
 for seq,word in [(hx,'还行'),(hx+'22','还行'),('jsji'+vowel+'i','计算机'),('jsji'+vowel+'i441','计算机'),('bu3','补'),('b!u3','补'),('rgvn'+head+tail,'人工智能')]:
  text,pre,w=key(seq);print(seq,pre,w);assert not text and word in w,(seq,w)
 for seq,expected in [('jsj','〔jsj〕 · 声母'),('jsji'+vowel+'i','jsj〔i'+vowel+'i〕 · 补韵'),('jsj!i4'+vowel,'ji4 〔s'+vowel+'〕 j 锁3字')]:
  key(seq);assert view(raw=True)[0]==expected,view(raw=True)
 assert key('jsj!i'+vowel+'i]441\r')[0]=='jsji'+vowel+'i441'
 assert key('b!u3 ')[0]=='补' and key('jsJi'+vowel+'in')[:2]==('计算机','n')
 option('normal',True);assert key('jis'+vowel+'ji ')[0]=='计算机';option('normal',False)
 key('rgvn!@7'+head);assert not tap(view()[1].index('人工'));key('4'+tail,clear=False);assert tap(view()[1].index('智能'))=='人工智能'
 key(lockcode);print(view(raw=True));assert '%' in view()[1][0] and label in view()[1][0] and '%' not in view(raw=True)[0];key('n',clear=False);assert not overlay.exists()
 key(lockcode);assert not tap(0) and not overlay.exists() and view()==('',[])
 key(lockcode+'y');assert overlay.exists() and '已应用' in view()[1][0];assert key('b%u3 ')[0]=='补'
 before=overlay.read_bytes();key(conflict+'y');assert '冲突' in view()[1][0] and overlay.read_bytes()==before
 assert r.RimeSelectSchema(sid,name.encode());assert key('b%u3 ')[0]=='补';key(resetcode+'y');assert not overlay.read_bytes();assert key('b!u3 ')[0]=='补'
 print(label,'preedit / segments / number tones / apply conflict persist reset PASS')
overlay=test/(name+'.pe-bindings.txt')
try:trial()
finally:r.RimeDestroySession(sid);r.RimeFinalize();os.chdir(here)
