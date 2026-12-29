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
    entries={name:'',digits:'·数字行',name+'_plain':'·无注释',digits+'_plain':'·数字行·无注释'}
    schemas={entry+'.schema.yaml' for entry in entries}
    notices={'LICENSE','SOURCES.md','手机使用说明.md'} | {
        'LICENSE-'+n+'.txt' for n in ('GPL-3.0','LGPL-3.0','Unicode','pinyin-data','phrase-pinyin-data','pypinyin','jieba')}
    files=schemas | {name+'.txt','lua/'+name+'.lua','xime.custom.yaml'} | {'mortis_flypy_pe_docs/'+n for n in notices}
    assert len(z.namelist())==len(files) and set(z.namelist())==files
    for entry,title in entries.items():
        obj=yaml.safe_load(z.read(entry+'.schema.yaml'))
        meta=obj['schema']
        assert meta['name']=='归鹤码·PE'+title
        assert (meta['schema_id'],meta['version'],meta['language'],meta['input_scheme'])==(entry,version,'zh','external')
        if entry!=name:assert obj['__include']==name+'.schema:/'
    keyboard=yaml.safe_load(z.read('xime.custom.yaml'))['keyboard']
    assert set(keyboard)=={'qwerty_flypy_pe_hints'}
    section=keyboard['qwerty_flypy_pe_hints']
    assert section['schemas']==[name,digits] and section['geometry']['shift_key'] is True
    assert section['button_layout']=='standard'
    layout=['qwertyuiop','asdfghjkl','zxcvbnm']
    assert section['layout']['rows']==list(map(list,layout))
    keys=section['keys'];letters=''.join(layout)
    assert set(keys)==set(letters)
    # Flypy keyboard: each pair lists upper and lower hints, not Ziranma finals.
    top='- - - üan üe ün sh ch uo - - iong - - - - - uai uang ou ua - zh - - -'.split()
    bottom='iu ei e uan ue un u i o ie a ong ai en eng ang an ing iang - ia ao ü/ui in iao ian'.split()
    for k,up,down in zip(letters,top,bottom,strict=True):
        expected={'tap':{'label':k,'value':k},'long_press':{'values':[k,k.upper()]}}
        for pos,label in [('swipe_up',up),('swipe_down',down)]:
            if label!='-':
                assert 0<len(label)<=4
                expected[pos]={'label':label,'display':'key','action':'none'}
        assert keys[k]==expected,(k,keys[k])
    print('Archive manifest, four entries, isolated keyboard and all Flypy hints PASS')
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
        if f in schemas and f!=name+'.schema.yaml':continue
        assert f in (f'{name}.schema.yaml',f'{name}.txt',f'lua/{name}.lua','xime.custom.yaml') or f.startswith('mortis_flypy_pe_docs/')
        assert z.read(f)==(here/'package'/f).read_bytes()
    z.extractall(test)
(test/'default.yaml').write_text(yaml.safe_dump({
    'config_version':'1','schema_list':[{'schema':entry} for entry in entries],
    'punctuator':{'full_shape':{},'half_shape':{',':'，','.':'。'}}},allow_unicode=True),encoding='utf8')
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
    for entry in entries:
        cfg=yaml.safe_load(compiled_schema(entry))
        assert cfg['schema']['input_scheme']=='external' and cfg['schema']['schema_id']==entry
        assert cfg['schema']['version']==version and cfg['translator']['prism']==name
        for field in ('engine','speller','translator','menu','switches'):
            assert main[field]==cfg[field],(entry,field)
        assert cfg['engine']['processors'][0]=='lua_processor@*'+name+'*P'
        assert all(k in compiled_schema(entry) for k in ('cylm_model.lm','t9_rerank','rime_ice'))
        # CJIME V2.8 external 26-key routing with an active candidate menu.
        numbers='1234567890'
        def routed(select):
            return ''.join(d for d in numbers if d in cfg['speller']['alphabet'] and d not in (select or numbers))
        assert routed('12345')=='67890' and not routed('')
        assert cfg['menu']['alternative_select_keys']=='!@#$%' and routed(cfg['menu']['alternative_select_keys'])==numbers
        r.RimeClearComposition(sid)
        assert r.RimeSelectSchema(sid,entry.encode())
        option('private',True)
        for digit in numbers:
            # A declined key is passed back to the frontend, not a composition.
            handled=r.RimeProcessKey(sid,ord(digit),0)
            co=Commit(c.sizeof(Commit)-4);text=''
            if r.RimeGetCommit(sid,c.byref(co)):
                text=co.text.decode();r.RimeFreeCommit(c.byref(co))
            assert not view()[0] and (text==digit or (not handled and not text)),(entry,digit,handled,text)
        assert key('hxdk')[2][0]=='还行' and key('xhupnelb')[2][0]=='小鹤双拼'
        page=key('bu')[2];assert len(page)==5
        for pos,word in enumerate(page,1):assert key('bu'+str(pos))[0]==word
        for pos,(num,cap) in enumerate(zip('67890','QWERT'),1):
            result=key('ma'+num)
            assert result[1]=='ma'+str(pos) and result==key('ma'+cap)
        assert key('jsjiri996')==key('jsjiriRRQ')==key('jsjiriR96')
        assert key('jsjiriRRQ\b')==key('jsjiri99')
        assert key('rgvnLfsigL1R1')[0]=='人工智能'
        assert key('rgvnLfsigL1\b')==key('rgvnLfsigL')
        print(entry,'Rime input, Shift aliases, undo and simulated digit routing PASS')
    r.RimeClearComposition(sid)
    assert r.RimeSelectSchema(sid,name.encode())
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
    # A host-only choice learned in the main schema must now be available offline.
    for entry in entries:
        r.RimeClearComposition(sid)
        assert r.RimeSelectSchema(sid,entry.encode())
        option('private',True);option('local',True)
        assert '减速机' in key('jsj')[2],entry
    assert not list(test.glob('mortis_ziranma_huishou_pe.*.txt'))
    print('tap, top-up, host vocabulary, custom phrase, privacy, shared learning, context PASS')
try:verify()
finally:
    r.RimeDestroySession(sid);r.RimeFinalize();os.chdir(here);temp.cleanup()
