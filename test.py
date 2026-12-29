from pathlib import Path
from zipfile import ZipFile
import os,ctypes as c,sys,tempfile,re
import yaml
here=Path(__file__).resolve().parent
name='mortis_pyjj_huishou_pe'
plain=name+'_plain'
temp=tempfile.TemporaryDirectory(prefix='mortis_pyjj_pe_');test=Path(temp.name)
if len(sys.argv)!=2:raise SystemExit('usage: python test.py CJIME.apk')
apk=Path(sys.argv[1])
with ZipFile(apk) as z:
    for f in z.namelist():
        if f.startswith('assets/rime_ice/') and (f.endswith('.dict.yaml') or f.endswith(('/rime_ice.schema.yaml','/symbols_v.yaml'))) or f=='assets/rime_chinese/cyime_particle_shortcuts.yaml':
            path=(test/f.split('/',2)[2]).resolve()
            if not path.is_relative_to(test.resolve()):raise ValueError('invalid resource path')
            path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists():path.write_bytes(z.read(f))
version=re.search(r"version: '([0-9.]+)'",(here/'package'/f'{name}.schema.yaml').read_text('utf8'))[1]
with ZipFile(here/f'回音码-PE-{version}.zip') as z:
    from audit import audit
    audit(z)
    entries=(name,plain)
    z.extractall(test)
(test/'default.yaml').write_text('config_version: "1"\nschema_list:\n  - schema: '+name+'\n  - schema: '+plain+'\npunctuator:\n  full_shape: {}\n  half_shape:\n    ",": "，"\n    ".": "。"\n',encoding='utf8')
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
    # Rime accepts raw keys even if the Android front end consumes them first.
    # Check the V2.8 external-code gate BEFORE testing raw engine input.
    for entry in entries:
        config=yaml.safe_load(compiled_schema(entry))
        assert config['schema']['schema_id']==entry,entry
        for section in ('engine','speller','translator','menu','switches'):
            assert config[section]==main[section],(entry,section)
        alphabet=config['speller']['alphabet']
        assert set('ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890')<=set(alphabet),entry
        def forwarded(kind,select):
            if kind!='external':return ''
            return ''.join(d for d in '1234567890' if d in alphabet and d not in (select or '1234567890'))
        select=config['menu']['alternative_select_keys']
        assert not forwarded('double_pinyin',select) and not forwarded('external','')
        assert forwarded('external','12345')=='67890'
        assert forwarded(config['schema']['input_scheme'],select)=='1234567890',entry
        assert 'cylm_model.lm' in compiled_schema(entry) and 't9_rerank' in compiled_schema(entry)
        r.RimeClearComposition(sid)
        assert r.RimeSelectSchema(sid,entry.encode()),entry
        option('private',True)
        assert config['engine']['processors'][0]=='lua_processor@*'+name+'*P'
        assert config['translator']['prism']==name and config['translator']['dictionary']=='rime_ice'
        for d in '1234567890':
            text,pre,page=key(d)
            assert not pre and not page and text in ('',d), (entry,d,text,pre,page)
        assert key('jsjiciR96')==key('jsjici996')
        assert key('jsjiciRRQ\b')==key('jsjici99')
        assert key('rgvnLryitL1\b')==key('rgvnLryitL')
        assert key('`jiscji1')[0]=='计算机'; key('`')
        print(entry, 'bi',key('bi'), 'biug',key('biug'),flush=True)
        assert key('bi2')[0]==key('bi')[2][1]=='补上',entry
        page=key('jsj')[2]
        assert len(page)==5 and all(key('jsj'+str(i))[0]==word for i,word in enumerate(page,1)),entry
        for digit,cap in zip('67890','QWERT'):
            expected=key('ma'+digit)
            assert expected[1]=='ma'+str('67890'.index(digit)+1),entry
            for event in (lambda x:(ord(x),0),lambda x:(ord(x.lower()),1),lambda x:(ord(x),1)):
                assert key('ma'+cap,uppercase=event)==expected,(entry,cap)
        assert key('jsjici996')==key('jsjiciRRQ') and key('jsjiciRRQ')[2][0]=='计算机',entry
        for event in (lambda x:(ord(x),0),lambda x:(ord(x.lower()),1),lambda x:(ord(x),1)):
            assert key('rgvnLryitL1R1',uppercase=event)[0]=='人工智能',entry
        print(entry, '1-5, 67890, QWERT, L and mixed selection PASS')
    assert r.RimeSelectSchema(sid,name.encode())
    print('CJIME V2.8 digit routing simulation PASS: 1234567890')
    option('private',True)
    for raw in ('jsj','jsj=','bi','rgvnLryitL'):
        page=key(raw)[2];assert len(page)==5,(raw,page)
        for i,w in enumerate(page):
            result=key(raw+str(i+1))
            if raw.endswith('L'):
                assert not result[0] and result[1].startswith(w),(raw,i,w,result)
            else:assert result==(w,'',[]),(raw,i,w,result)
        print(raw,'1-5 PASS',page)
    assert key('jsj=-')==key('jsj')
    assert key('bi2')[0]==key('bi')[2][1]=='补上'
    for raw in ('ma','ni','hd','ee','wo','de','zf','eq','la'):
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
    for raw in ('jsjici996','jsjiciRRQ',"jsjici..'",'jsjiciR96'):
        assert key(raw)==key('jsjici996') and key(raw)[2][0]=='计算机'
    assert key('hlde80')==key('hldeET')==key('hlde/,')
    assert key('jsjiciRRQ\b')==key('jsjici99')
    assert key('rgvnLWQRWryit')[2][0]=='人工智能'
    assert key('rgvnLryitL1R1')[0]=='人工智能'
    assert key('rgvnLryitL19')==key('rgvnLryitL1.')
    assert key('rgvnLryitL1\b')==key('rgvnLryitL')
    print('tones, aliases, locked input, undo PASS')
    for code,word in [('hxsq','还行'),('biug','补上'),('jsjici','计算机')]:
        assert not key(code[:3])[0]
        assert key(code+'w')[:2]==(word,'w'),(code,key(code+'w'))
        assert key(code+'[')[0]==word[0] and key(code+']')[0]==word[-1]
    for raw,word in [('dbuauu','打不出'),('ivyieg','是这样'),('hlde','好了'),('hkse','海客')]:
        result=key(raw);assert result[0]=='' and word in result[2],(raw,result)
    assert key('mrmofa')[0]==''
    option('manual',True)
    assert key('jsjiciw')[0]==''
    option('manual',False)
    option('local',True)
    assert key('hym')[2][0]=='回音码'
    assert '拼音加加' in key('pyjj')[2]
    option('local',False)
    for code,word in [('hymvla','回音码'),('pyjjllbb','拼音加加'),('vgyo','中国'),('xaif','西安'),('xoif','西安'),('oopq','偶尔'),('oepq','偶尔')]:
        result=key(code)
        assert not result[0] and word in result[2], (code,word,result)
    for code,word in [('jsjiri','计算机'),('hxly','还行'),('buuh','补上')]:
        assert word not in key(code)[2],code
    option('normal',True)
    for code,word in [('hsxq','还行'),('buig','补上'),('vygo','中国'),('xiaf','西安'),('xiof','西安'),('hvylma','回音码'),('plyljbjb','拼音加加'),('opoq','偶尔'),('opeq','偶尔')]:
        result=key(code)
        assert word in result[2],(code,word,result)
    option('normal',False)
    print('PYJJ initials, finals, zero aliases, normal order, negative cases PASS')
    assert key('`nihd1')[0]=='你好';key('`')
    assert key('xabc1')[0]=='专属短语'
    assert '减速机' in key('jsj')[2]
    assert '减速机' in key('jsjjui')[2],view()
    option('local',True)
    assert '减速机' not in key('jsjjui')[2]
    assert '减速机' not in key('jsj')[2] and '专属短语' not in key('xabc')[2]
    option('local',False)
    assert key('rgvnLryitL')[2][0]=='人工'
    assert view(raw=True)[0].endswith(' · rgvnryit'),view(raw=True)
    assert not tap(0) and view()[0].startswith('人工')
    assert key('9',clear=False)[2][0]=='智能'
    assert tap(0)=='人工智能' and view()==('',[])
    assert not list(test.glob(name+'.*.txt'))
    option('private',False)
    assert key('jsj2')[0]=='减速机'
    assert '减速机' in (test/(name+'.words.txt')).read_text('utf8')
    assert key('rgry1')[0]=='人工';assert key('vnit')[2][0]=='智能',view()
    r.RimeClearComposition(sid)
    assert r.RimeSelectSchema(sid,plain.encode())
    option('local',True);option('private',True)
    assert '减速机' in key('jsj')[2]
    print('tap, top-up, host vocabulary, custom phrase, privacy, learning, context PASS')
try:verify()
finally:
    r.RimeDestroySession(sid);r.RimeFinalize();os.chdir(here);temp.cleanup()
