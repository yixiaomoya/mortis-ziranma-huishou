from pathlib import Path
from zipfile import ZipFile
import os,ctypes as c,sys,tempfile,re
import yaml
here=Path(__file__).resolve().parent
name='mortis_flypy_huishou_pe'
digits=name+'_digits'
temp=tempfile.TemporaryDirectory(prefix='mortis_flypy_pe_');test=Path(temp.name)
if len(sys.argv)!=2:sys.exit('用法: python test.py <CJIME的APK路径>')
apk=Path(sys.argv[1])
with ZipFile(apk) as z:
    for f in z.namelist():
        if f.startswith('assets/rime_ice/') and (f.endswith('.dict.yaml') or f.endswith(('/rime_ice.schema.yaml','/symbols_v.yaml'))) or f=='assets/rime_chinese/cyime_particle_shortcuts.yaml':
            path=test/f.split('/',2)[2];path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists():path.write_bytes(z.read(f))
version=re.search(r"version: '([0-9.]+)'",(here/'package'/f'{name}.schema.yaml').read_text('utf8'))[1]
with ZipFile(here/f'归鹤码-PE-{version}.zip') as z:
    assert z.testzip() is None
    assert [f for f in z.namelist() if f.endswith('.schema.yaml')]==[f'{name}.schema.yaml',f'{digits}.schema.yaml']
    for entry,kind in [(name,'double_pinyin'),(digits,'external')]:
        meta=yaml.safe_load(z.read(f'{entry}.schema.yaml'))['schema']
        assert meta['name']==('归鹤码·PE' if entry==name else '归鹤码·PE·数字行')
        assert (meta['schema_id'],meta['version'],meta['language'],meta['input_scheme'])==(entry,version,'zh',kind)
    keyboard=yaml.safe_load(z.read('xime.custom.yaml'))['keyboard']
    labels='iu ei e uan/üan ue/üe un/ün sh·u ch·i o/uo ie a ong/iong ai en eng ang an ing/uai iang/uang ou ia/ua ao zh·ü/ui in iao ian'.split()
    expected={k:{'swipe_down':{'label':label,'display':'key','action':'none'}}
              for k,label in zip('qwertyuiopasdfghjklzxcvbnm',labels)}
    assert len(expected)==26 and keyboard=={'qwerty':{'keys':expected}}
    print('CJIME schema metadata and 26 display-only lower hints PASS')
    rows=z.read(name+'.txt').decode('utf8').splitlines()
    rows=[row for row in rows if not row.startswith('!')]
    assert rows==sorted(set(rows))
    direct=set();expected_direct=set()
    for row in rows:
        path,kind,d,t,f,w=row.split()
        assert len(d)==len(t)*2==len(w)*2
        if kind=='R':
            assert path==d[::2]+d[1::2]
            if path!=d:expected_direct.add(f'{d} D {d} {t} {f} {w}')
        else:direct.add(row)
    assert direct==expected_direct
    print('Sorted R/D indexes and word lengths PASS')
    for f in z.namelist():
        if f==f'{digits}.schema.yaml':continue
        assert f in (f'{name}.schema.yaml',f'{name}.txt',f'lua/{name}.lua','xime.custom.yaml') or f.startswith('mortis_flypy_pe_docs/')
        assert z.read(f)==(here/'package'/f).read_bytes()
    z.extractall(test)
(test/'default.yaml').write_text('config_version: "1"\nschema_list:\n  - schema: '+name+'\n  - schema: '+digits+'\npunctuator:\n  full_shape: {}\n  half_shape:\n    ",": "，"\n    ".": "。"\n',encoding='utf8')
(test/'custom_phrase.txt').write_text('专属短语\txabc\t500\n',encoding='utf8')
import atexit
atexit.register(os.chdir,here)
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
        pre=(ctx.pre or b'').decode();words=[ctx.cands[i].text.decode() for i in range(ctx.n)];r.RimeFreeContext(c.byref(ctx))
    if not raw:
        pre=pre.partition(' · ')[0].replace('〔','').replace('〕','')
    return pre,words
def send(keys,clear=True,quiet=False,uppercase=None,session=sid):
    if clear:r.RimeClearComposition(session)
    text=''
    for ch in keys:
        # In test sequences, ` represents Ctrl+backslash, not a literal grave.
        k,m={'`':(92,4),'!':(106,4),'@':(59,4),'_':(0xff54,0),'\t':(0xff09,0),'~':(0xff09,1),'\b':(0xff08,0),'\r':(0xff0d,0),'\x1b':(0xff1b,0)}.get(ch,(ord(ch),int(ch.isupper())))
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
def verify():
    def compiled_schema(entry):
        return next((test/d/f'{entry}.schema.yaml').read_text('utf8') for d in ('test','build') if (test/d/f'{entry}.schema.yaml').exists())
    main=yaml.safe_load(compiled_schema(name))
    compiled=compiled_schema(digits)
    compat=yaml.safe_load(compiled)
    assert main['schema']['input_scheme']=='double_pinyin' and compat['schema']['input_scheme']=='external'
    for section in ('engine','speller','translator','menu','switches'):
        assert main[section]==compat[section],section
    assert key('jsjiri')[2][0]=='计算机'
    assert r.RimeSelectSchema(sid,digits.encode())
    option('private',True)  # Keep the baseline ranking intact for the main schema.
    assert key('bu2')[0]=='补上'
    assert r.RimeSelectSchema(sid,name.encode())
    print('Switch between both PE schemas PASS')
    assert all(k in compiled for k in ['cylm_model.lm','t9_rerank','1234567890','external','rime_ice'])
    # CJIME V2.8 ImeKeyRouter.shouldRouteExternalDigitToRime: ordinary
    # external 26-key input with candidates, no recognizer prefix.
    def field(key):
        match=re.search(r'^  '+key+r': (.+)$',compiled,re.M)
        return match[1].strip().strip("\"'") if match else ''
    alphabet=field('alphabet')
    def forwarded(select_keys):
        keys=select_keys or '1234567890'
        return ''.join(d for d in '1234567890' if d in alphabet and d not in keys)
    assert forwarded('12345')=='67890' and not forwarded('')
    assert forwarded(field('alternative_select_keys'))=='1234567890'
    print('CJIME V2.8 digit routing simulation PASS: 1234567890')
    option('private',True)
    examples=[('hxdk','hdxk','还行'),('uplb','ulpb','双拼'),('xhne','xnhe','小鹤'),
              ('xhupnelb','xnheulpb','小鹤双拼'),('nhic','nihc','你好')]
    for local in (True,False):
        option('local',local)
        for normal in (False,True):
            option('normal',normal)
            for reverse,plain,word in examples:
                code=plain if normal else reverse
                result=key(code)
                assert not result[0] and word in result[2],(local,normal,code,result)
    option('normal',False)
    assert key('xhupnelb8966')[2][0]=='小鹤双拼'
    print('Flypy examples, local/host, both modes and tones PASS')
    for raw in ('jsj','jsj=','bu','rgvnLfsigL'):
        page=key(raw)[2];assert len(page)==5,(raw,page)
        for i,w in enumerate(page):
            result=key(raw+str(i+1))
            if raw.endswith('L'):
                assert not result[0] and result[1].startswith(w),(raw,i,w,result)
            else:assert result==(w,'',[]),(raw,i,w,result)
        print(raw,'1-5 PASS',page)
    assert key('jsj=-')==key('jsj')
    assert key('bu2')[0]=='补上'
    for raw in ('ma','ni','hc','ee','wo','de','zj','er','la'):
        last=key(raw)
        for _ in range(100):
            if 0<len(last[2])<5:break
            now=key('=',clear=False)
            if now==last:break
            last=now
        if 0<len(last[2])<5:
            assert key('5',clear=False)==last
            print('short page PASS',raw,last);break
    else:raise AssertionError('missing short page')
    for digit,cap,sym in zip('67890','QWERT',"';/.,"):
        expected=key('ma'+digit)
        assert not expected[0] and expected[1]=='ma'+str('67890'.index(digit)+1),expected
        for form in [lambda x:(ord(x),0),lambda x:(ord(x.lower()),1),lambda x:(ord(x),1)]:
            assert key('ma'+cap,uppercase=form)==expected
        assert key('ma'+sym)==expected
    for raw in ('jsjiri996','jsjiriRRQ',"jsjiri..'",'jsjiriR96'):
        assert key(raw)==key('jsjiri996') and key(raw)[2][0]=='计算机'
    assert key('hlce80')==key('hlceET')==key('hlce/,')
    assert key('jsjiriRRQ\b')==key('jsjiri99')
    assert key('rgvnLWQRWfsig')[2][0]=='人工智能'
    assert key('rgvnLfsigL1R1')[0]=='人工智能'
    assert key('rgvnLfsigL19')==key('rgvnLfsigL1.')
    assert key('rgvnLfsigL1\b')==key('rgvnLfsigL')
    print('tones, aliases, locked input, undo PASS')
    for code,word in [('hxdk','还行'),('buuh','补上'),('jsjiri','计算机')]:
        assert not key(code[:3])[0]
        assert key(code+'w')[:2]==(word,'w'),(code,key(code+'w'))
        assert key(code+'[')[0]==word[0] and key(code+']')[0]==word[-1]
    for raw,word in [('dbiauu','打不出'),('uvyieh','是这样'),('hlce','好了'),('hkde','海客')]:
        result=key(raw);assert result[0]=='' and word in result[2],(raw,result)
    assert key('mrmoja')[0]==''
    assert key('`nihc1')[0]=='你好';key('`')
    assert key('xabc1')[0]=='专属短语'
    assert '减速机' in key('jsj')[2]
    option('local',True)
    assert '减速机' not in key('jsj')[2] and '专属短语' not in key('xabc')[2]
    option('local',False)
    assert key('rgvnLfsigL')[2][0]=='人工'
    assert view(raw=True)[0].endswith(' · rgvnfsig'),view(raw=True)
    assert not tap(0) and view()[0].startswith('人工')
    assert key('9',clear=False)[2][0]=='智能'
    assert tap(0)=='人工智能' and view()==('',[])
    assert not list(test.glob(name+'.*.txt'))
    option('private',False)
    assert key('jsj2')[0]=='减速机'
    assert '减速机' in (test/(name+'.words.txt')).read_text('utf8')
    assert key('rgfs1')[0]=='人工';assert key('vnig')[2][0]=='智能',view()
    print('tap, top-up, host vocabulary, custom phrase, privacy, learning, context PASS')
try:verify()
finally:
    r.RimeDestroySession(sid);r.RimeFinalize();os.chdir(here);temp.cleanup()
