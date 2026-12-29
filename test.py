from pathlib import Path
from zipfile import ZipFile
import os,ctypes as c,sys,tempfile,re
import yaml
here=Path(__file__).resolve().parent
name='mortis_shoudao_huishou_pe'
temp=tempfile.TemporaryDirectory(prefix='mortis_shoudao_pe_');test=Path(temp.name)
apk=Path(sys.argv[1]) if len(sys.argv)>1 else Path(r'C:\Users\Administrator\Downloads\base.apk')
with ZipFile(apk) as z:
    for f in z.namelist():
        if f.startswith('assets/rime_ice/') and (f.endswith('.dict.yaml') or f.endswith(('/rime_ice.schema.yaml','/symbols_v.yaml'))) or f=='assets/rime_chinese/cyime_particle_shortcuts.yaml':
            path=test/f.split('/',2)[2];path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists():path.write_bytes(z.read(f))
version=re.search(r"version: '([0-9.]+)'",(here/'package'/f'{name}.schema.yaml').read_text('utf8'))[1]
with ZipFile(here/f'回首码-PE-{version}.zip') as z:
    assert z.testzip() is None
    entries={entry:'external' for entry in (name,name+'_plain')}
    assert sorted(f for f in z.namelist() if f.endswith('.schema.yaml'))==sorted(k+'.schema.yaml' for k in entries)
    for entry,kind in entries.items():
        obj=yaml.safe_load(z.read(f'{entry}.schema.yaml'))
        meta=obj['schema']
        assert (meta['schema_id'],meta['version'],meta['language'],meta['input_scheme'])==(entry,version,'zh',kind)
        if entry!=name:assert obj['__include']==name+'.schema:/'
    keyboard=yaml.safe_load(z.read('xime.custom.yaml'))['keyboard']
    assert set(keyboard)=={'qwerty_mortis_shoudao_pe_hints'}  # qwerty.keys would leak to plain entries
    section=keyboard['qwerty_mortis_shoudao_pe_hints']
    assert section['schemas']==[name]
    assert section['geometry']['shift_key'] is True
    rows=['qwertyuiop','asdfghjkl','zxcvbnm']
    assert section['layout']['rows']==[list(row) for row in rows]
    keys=section['keys']
    assert set(keys)==set(''.join(rows))
    labels='iu ua sh/e ie uan/üan ang u ch/i o/uo iao a ou ao eng ing/uai ong/iong an en/ia ai/ue un/ün iang/uang in zh/ü/ui üe ian ei'.split()
    for k,label in zip(''.join(rows),labels,strict=True):
        config=keys[k]
        assert config['tap']=={'label':k,'value':k}
        assert config['long_press']['values']==[k,k.upper()]
        seen=[]
        for pos in ('swipe_up','swipe_down'):
            if pos not in config:continue
            g=config[pos]
            assert g['action']=='none' and g['display']=='key' and 0<len(g['label'])<=4
            seen.extend(g['label'][:4].split('/'))
        assert sorted(seen)==sorted(label.split('/')),(k,seen)
    for k in 'szx':assert 'swipe_up' in keys[k]
    print('Keyboard binding, plain isolation and complete 26-key labels PASS')
    for f in z.namelist():
        if f.endswith('.schema.yaml') and f!=name+'.schema.yaml':continue
        assert f in (f'{name}.schema.yaml',f'{name}.txt',f'lua/{name}.lua','xime.custom.yaml') or f.startswith('mortis_shoudao_pe_docs/')
        assert z.read(f)==(here/'package'/f).read_bytes()
    assert len(z.namelist())==15 and sum('/LICENSE' in f for f in z.namelist())==8
    table=z.read(name+'.txt').decode().splitlines()
    codes=[row for row in table if not row.startswith('!')]
    assert codes==sorted(codes)
    for row in codes:
        path,kind,d,t,f,w=row.split()
        assert len(d)==2*len(w)==2*len(t)
        assert path==(d[::2]+d[1::2] if kind=='R' else d)
    assert sum(' R ' in row for row in codes)==33174
    single={}
    for row in codes:
        code,kind,d,t,f,w=row.split()
        if len(w)==1:single.setdefault(code,set()).add(w)
    for pair in 'aa啊 ai爱 an安 ay昂 ao奥 ue饿 ui诶 en恩 uf鞥 er儿 oo哦 ou欧 ee社 ei是 ef生 dk嗲 dk扽 jk家 gw瓜 xl学 lb略 nb虐 nv女 ju居 jv居'.split():
        code,word=pair[:2],pair[2:]
        assert word in single.get(code,set()),pair
    z.extractall(test)
(test/'default.yaml').write_text('config_version: "1"\nschema_list:\n  - schema: '+name+'\n  - schema: '+name+'_plain\npunctuator:\n  full_shape: {}\n  half_shape:\n    ",": "，"\n    ".": "。"\n',encoding='utf8')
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
        for number in '1234567890':
            assert key(number)[1:]==('',[]), (entry,number)
        assert key('jsjitiRRQ\b')==key('jsjiti99')
        assert key('rgvnLkhifL1\b')==key('rgvnLkhifL')
        assert key('be2')[0]==key('be')[2][1],entry
        assert key('beuy1')[0]=='补上',entry
        assert config['translator']['prism']==name
        assert config['engine']['processors'][0]=='lua_processor@*'+name+'*P'
        for code,word in [('edsd','首道'),('hemvsa','回首码'),('epxc','双拼'),('xxli','学习')]:
            assert word in key(code)[2],(entry,code,key(code))
        assert '计算机' not in key('jsjiri')[2]
        option('normal',True)
        for code,word in [('esdd','首道'),('hvesma','回首码'),('expc','双拼'),('lb','略'),('nb','虐'),('nv','女'),('uf','鞥'),('dk','嗲'),('dk','扽')]:
            assert word in key(code)[2],(entry,code,key(code))
        option('normal',False)
        page=key('jsj')[2]
        assert len(page)==5 and all(key('jsj'+str(i))[0]==word for i,word in enumerate(page,1)),entry
        for digit,cap in zip('67890','QWERT'):
            expected=key('ma'+digit)
            assert expected[1]=='ma'+str('67890'.index(digit)+1),entry
            for event in (lambda x:(ord(x),0),lambda x:(ord(x.lower()),1),lambda x:(ord(x),1)):
                assert key('ma'+cap,uppercase=event)==expected,(entry,cap)
        assert key('jsjiti996')==key('jsjitiRRQ') and key('jsjitiRRQ')[2][0]=='计算机',entry
        for event in (lambda x:(ord(x),0),lambda x:(ord(x.lower()),1),lambda x:(ord(x),1)):
            assert key('rgvnLkhifL1R1',uppercase=event)[0]=='人工智能',entry
        print(entry, '1-5, 67890, QWERT, L and mixed selection PASS')
    assert r.RimeSelectSchema(sid,name.encode())
    print('CJIME V2.8 digit routing simulation PASS: 1234567890')
    option('private',True)
    for raw in ('jsj','jsj=','be','rgvnLkhifL'):
        page=key(raw)[2];assert len(page)==5,(raw,page)
        for i,w in enumerate(page):
            result=key(raw+str(i+1))
            if raw.endswith('L'):
                assert not result[0] and result[1].startswith(w),(raw,i,w,result)
            else:assert result==(w,'',[]),(raw,i,w,result)
        print(raw,'1-5 PASS',page)
    assert key('jsj=-')==key('jsj')
    assert key('beuy')[2][0]=='补上'
    for raw in ('ma','ni','hd','ee','wo','de','zj','er','la'):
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
    for raw in ('jsjiti996','jsjitiRRQ',"jsjiti..'",'jsjitiR96'):
        assert key(raw)==key('jsjiti996') and key(raw)[2][0]=='计算机'
    assert key('hlde80')==key('hldeET')==key('hlde/,')
    assert key('jsjitiRRQ\b')==key('jsjiti99')
    assert key('rgvnLWQRWkhif')[2][0]=='人工智能'
    assert key('rgvnLkhifL1R1')[0]=='人工智能'
    assert key('rgvnLkhifL19')==key('rgvnLkhifL1.')
    assert key('rgvnLkhifL1\b')==key('rgvnLkhifL')
    print('tones, aliases, locked input, undo PASS')
    for code,word in [('hxlg','还行'),('beuy','补上'),('jsjiti','计算机')]:
        assert not key(code[:3])[0]
        assert key(code+'w')[:2]==(word,'w'),(code,key(code+'w'))
        assert key(code+'[')[0]==word[0] and key(code+']')[0]==word[-1]
    for raw,word in [('dbiauu','打不出'),('evyiey','是这样'),('hlde','好了'),('hkle','海客')]:
        result=key(raw);assert result[0]=='' and word in result[2],(raw,result)
    assert key('hem1')[0]=='回首码'
    assert key('edepLsdxc1')[0]=='首道双拼'
    assert key('`nihd1')[0]=='你好';key('`')
    assert key('xabc1')[0]=='专属短语'
    def candidates(raw):
        key(raw)
        ctx=Context(c.sizeof(Context)-4)
        assert r.RimeGetContext(sid,c.byref(ctx))
        try:
            return [(x.text.decode(), (x.comment or b'').decode()) for x in ctx.cands[:ctx.n]]
        finally:
            r.RimeFreeContext(c.byref(ctx))
    # Test the host on a complete reading instead of assuming a fixed
    # rank for a three-initial abbreviation in different CJ dictionaries.
    assert '减速机' in key('jsj')[2]
    host_code='jsjnui'
    page=candidates(host_code)
    print('Host',page)
    assert any(w=='减速机' and 'CJ jnsuji ' in comment for w,comment in page),page
    option('local',True)
    assert '减速机' not in key('jsj')[2]
    assert not any('CJ ' in comment for _,comment in candidates(host_code))
    assert '专属短语' not in key('xabc')[2]
    option('local',False)
    assert key('rgvnLkhifL')[2][0]=='人工'
    assert view(raw=True)[0].endswith(' · rgvnkhif'),view(raw=True)
    assert not tap(0) and view()[0].startswith('人工')
    assert key('9',clear=False)[2][0]=='智能'
    assert tap(0)=='人工智能' and view()==('',[])
    assert not list(test.glob(name+'.*.txt'))
    option('private',False)
    pos=key(host_code)[2].index('减速机')+1
    assert key(host_code+str(pos))[0]=='减速机'
    assert '减速机' in (test/(name+'.words.txt')).read_text('utf8')
    assert key('rgkh1')[0]=='人工';assert key('vnif')[2][0]=='智能',view()
    r.RimeClearComposition(sid)
    assert r.RimeSelectSchema(sid,(name+'_plain').encode())
    option('local',True)
    assert '减速机' in key('jsj')[2]
    assert '减速机' in key(host_code)[2]
    assert all(path.name.startswith(name+'.') for path in test.glob('mortis_*.*.txt'))
    print('tap, top-up, host vocabulary, custom phrase, privacy, shared learning, context PASS')
try:verify()
finally:
    r.RimeDestroySession(sid);r.RimeFinalize();os.chdir(here);temp.cleanup()
