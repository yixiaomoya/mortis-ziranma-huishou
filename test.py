from pathlib import Path
from zipfile import ZipFile
import os,ctypes as c,sys,tempfile,re
import yaml
here=Path(__file__).resolve().parent
name='mortis_xundao_pe'
standard=name+'_std'
temp=tempfile.TemporaryDirectory(prefix='mortis_pe_');test=Path(temp.name)
if len(sys.argv)!=2:sys.exit('usage: python test.py CyIME.apk')
apk=Path(sys.argv[1])
with ZipFile(apk) as z:
    for f in z.namelist():
        if f.startswith('assets/rime_ice/') and (f.endswith('.dict.yaml') or f.endswith(('/rime_ice.schema.yaml','/symbols_v.yaml'))) or f=='assets/rime_chinese/cyime_particle_shortcuts.yaml':
            path=(test/f.split('/',2)[2]).resolve()
            if not path.is_relative_to(test.resolve()):raise ValueError('invalid resource path')
            path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists():path.write_bytes(z.read(f))
version=re.search(r"version: '([0-9.]+)'",(here/'package'/f'{standard}.schema.yaml').read_text('utf8'))[1]
with ZipFile(here/f'循道码-PE-{version}.zip') as z:
    from audit import audit
    audit(z)
    entries=[standard]
    assert 'xime.custom.yaml' not in z.namelist()
    assert [n for n in z.namelist() if n.endswith('.schema.yaml')]==[standard+'.schema.yaml']
    for n in z.namelist():assert z.read(n)==(here/'package'/n).read_bytes(),n
    meta=yaml.safe_load(z.read(f'{standard}.schema.yaml'))
    assert meta['schema']['input_scheme']=='external' and meta['menu']=={'page_size':5}
    assert meta['engine']['processors'][0].startswith('lua_processor')
    assert 'mortis_xundao_pe_docs/循道配置.html' in z.namelist()
    assert meta['schema']['schema_id']==standard and meta['translator']['prism']==standard
    assert meta['engine']['processors'][0]=='lua_processor@*'+'mortis_xundao_pe_std_v0_1_9'+'*P'
    assert meta['engine']['translators'][0]=='lua_translator@*'+'mortis_xundao_pe_std_v0_1_9'+'*T'
    assert 'lua/'+'mortis_xundao_pe_std_v0_1_9'+'.lua' in z.namelist() and name+'.std.txt' in z.namelist()
    z.extractall(test)
# A stale engine and layout must neither be loaded nor rewritten by the new package.
(test/'lua'/(name+'.lua')).write_text('error("legacy module loaded")',encoding='utf8')
(test/(name+'.txt')).write_text('legacy data only',encoding='utf8')
legacy_layout=yaml.safe_dump({'keyboard':{'qwerty_old_hints':{'schemas':[name,name+'_digits',name+'_plain']},'qwerty_user':{'schemas':['personal']}}})
(test/'xime.custom.yaml').write_text(legacy_layout,encoding='utf8')
assert all(standard not in row['schemas'] for row in yaml.safe_load(legacy_layout)['keyboard'].values())
if os.getenv('HOST_TEST'):
    with (test/'rime_ice.dict.yaml').open('a',encoding='utf8') as out:out.write('\n稷祘稷\tji suan ji\t9999999\n')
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
(test/'option_probe.schema.yaml').write_text('schema: {schema_id: option_probe, name: Probe, version: "1"}\nengine: {processors: [speller], segmentors: [abc_segmentor], translators: []}\n',encoding='utf8')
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
compiled=next((test/d/f'{standard}.schema.yaml') for d in ('test','build') if (test/d/f'{standard}.schema.yaml').exists())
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
def tap(i):
    assert r.RimeSelectCandidateOnCurrentPage(sid,i)
    co=Commit(c.sizeof(Commit)-4)
    if r.RimeGetCommit(sid,c.byref(co)):
        text=co.text.decode();r.RimeFreeCommit(c.byref(co));return text
    return ''
def option(s,on):r.RimeSetOption(sid,(name+'_'+s).encode(),int(on))
def key(s,**kw):return send(s,quiet=True,**kw)

def literal_regression():
    option('manual',True)
    for seq,expected in [('jsj','jsj'),('jsjiti','jsjiti'),('jsJiti','jsJiti'),('JsJiti','JsJiti'),('JsJ\b','Js'),
                         ("jsjiti..'","jsjiti..'"),("jsjiti..'\b","jsjiti.."),('b!q','bq'),('jsj!i.t','jsji.t'),
                         ('rgvn!@7kh','rgvnkh'),('rgvn!@7kh1.if','rgvnkh.if'),('RGVN@7kh','RGVNkh'),
                         ('rgv!@7kh1+N+','rgvkhN'),('jsj!i.t\b','jsji.'),('jsj!]t[i','jsjti')]:
        for special in ('\r','\x03'):
            result=key(seq+special);assert result==(expected,'',[]),(seq,expected,result)
    for seq,expected in [('jsj','〔jsj〕 · 声母'),('jsjiti','jsj〔iti〕 · 补韵'),('jsj!i.t','〔ji4T〕 s j 锁3字' if os.getenv('CUSTOM_TEST') else 'ji4 〔st〕 j 锁3字')]:
        key(seq);assert view(raw=True)[0]==expected,(seq,view(raw=True))
    option('normal',True);key('jistji');assert view(raw=True)[0]=='jist〔ji〕 · 双拼',view(raw=True)
    assert key('\r',clear=False)==('jistji','',[])
    assert key('jistji ')[0]=='计算机'
    option('normal',False);option('manual',False)
    assert key('jsjiti ')[0]=='计算机'
    print('Original preedit / Return and tilde literal commit / undo PASS')

def locked_auto_regression():
    option('manual',False)
    for normal in (False,True):
        option('normal',normal)
        raw=('jistji' if normal else 'jsjiti')
        for prefix in (raw,raw+"..'"):
            typed=prefix+('abcdefghijklmnopqrstuvwxyz'*10)[:256]
            assert key(typed)[0]==''
            assert view(raw=True)[0]==typed,(normal,view(raw=True)[0])
            assert key('\b\bxy\r',clear=False)==(typed[:-2]+'xy','',[])
            assert key(typed+'\x03')==(typed,'',[])
            assert key(prefix+'n\b')==key(prefix)
        for code in ('jsj!iti','jsj\titi','jsJiti','JsJiti','jsj!i.t.i\'','b!u/'):
            text,pre,page=key(code)
            assert not text and page and page[0] and '锁' in pre,(code,text,pre,page)
            assert key('n',clear=False)[:2]==(page[0],'n'),code
        for stem in ('jsj!]]i','jsJ))i','jsj\t[i','jsj!i]t]i'):
            text,pre,page=key(stem)
            assert not text and page and page[0] and '〔ji〕' in view(raw=True)[0],(stem,view(raw=True))
            result=key('n',clear=False)
            assert result[:2]==(page[0],'n'),(stem,page,result)
        for seq in ('jsj!]]','jsj!iti]','jsj!iti[','jsj!]]i[','jsJiti]'):
            assert not key(seq+'n')[0],(seq,view(raw=True))
        assert key('jsj!]]i\bn')[0]==''
        assert key('jsj!iti][n')[:2]==('计算机','n')
        assert key('jsj!]]i\r')==('jsji','',[])
        assert key('b!qn')[0]==''
        assert key('rgvn!@7khifn')[0]==''
        assert key('jsj!iti]..\'')[0]==''
        option('manual',True)
        assert key('jsj!itin')[0]=='' and key('jsJitin')[0]=='' and key('jsj!]]in')[0]==''
        option('manual',False)
    option('normal',False)
    page=key('b!u')[2];assert len(page)>=2
    assert key('_n',clear=False)[:2]==(page[1],'n')
    assert key('jsjitin\r')==('jsjitin','',[])
    key('jsj!iti');assert key('!',clear=False)[1]=='jsj'
    assert key('itin\r',clear=False)==('jsjitin','',[])
    print('Locked focused final slot / skipped vowels / unlocked 256+ / tone / manual PASS')

def slot_regression():
    for erase in ('\b','%') if undo_mode else ('\b',):
        for normal in (False,True):
            option('normal',normal)
            for prefix in ('jsj!iti','jsJiti','jistji' if normal else 'jsjiti'):
                seq=prefix+(']' if '!' not in prefix and 'J' not in prefix else '[')
                before=key(seq[:-1]);key(seq);result=key(erase,clear=False)
                if undo_mode=='1':
                    assert result==before,(seq,before,result)
                else:
                    assert view(raw=True)[0]=='ji 〔s〕 ji 锁3字',(seq,view(raw=True))
                    assert key('t',clear=False)[0]=='' and view(raw=True)[0]=='ji 〔st〕 ji 锁3字'
                    if '!' in prefix or 'J' in prefix:assert key(']n',clear=False)[:2]==('计算机','n')
                    assert key(seq+erase+'\r')[0]==('jisji' if prefix=='jistji' else 'jsJii' if prefix=='jsJiti' else 'jsjii')
            if undo_mode:
                from itertools import permutations
                for parts in permutations(('SZ','.','t')):
                    suffix=''.join(parts);seq='jsj!]'+suffix
                    for count in range(1,len(suffix)+1):
                        expected=suffix[:-count]
                        assert key(seq+erase*count+'\r')[0]=='jsj'+expected,(seq,count)
                        if undo_mode=='0':
                            key(seq+erase*count)
                            slot='s'+('t' if 't' in expected else '')+('4' if '.' in expected else '')+''.join(v for v in expected if v.isupper())
                            assert view(raw=True)[0].startswith('j 〔'+slot+'〕 j'),(seq,count,view(raw=True))
                if undo_mode=='0':
                    for seq,expected in [('jsj!]t.SZ]i[','jsjt.Si'),('jsj!]SZ.t]i[','jsjSZ.i'),('jsj!]S.tZ]i[','jsjS.ti'),('jsj!@7i]SZ.t[','jsjSZ.t'),('jsj!@7i]SZ.t','jsjiSZ.'),('jsj!@7i]t.SZ','jsjit.S')]:
                        assert key(seq+erase+'\r')[0]==expected,(seq,expected)
                    assert key('jsj!]S.tZ]i['+erase*2+'\r')[0]=='jsjS.i'
                    assert key('jsj!]S.tZ]i['+erase*3+'\r')[0]=='jsjSi'
                seq='rgvn!@7kh1.if['
                if undo_mode=='0':
                    assert key(seq+erase+'\r')[0]=='rgvnkh.f'
                    assert key(seq+erase*2+'\r')[0]=='rgvnkhf'
                    key(seq+erase*2);assert '人工〈〔v〕 nf〉' in view(raw=True)[0],view(raw=True)
                else:assert key(seq+erase)==key(seq[:-1])
        option('normal',False)
        assert key('jsjiti'+erase+'\r')==('jsjit','',[])
        if undo_mode=='1':
            assert key('rgv!@7kh1+n+'+erase*3)==key('rgv!@7kh1')
            assert key('rgvn!@60'+erase)==key('rgvn!@6')
        else:
            assert key('rgvn!@60'+erase)==key('rgvn!')
            assert key('jsj!iti[.['+erase+'\r')[0]=='jsjti.'
            assert key('jsj!iti[.'+erase+'\r')[0]=='jsjiti'
            assert key('jsj!].t'+erase+'\r')[0]=='jsj.'
            assert key('jsj!iti['+erase+'t'+erase+'\r')[0]=='jsjii'
    print('Focused backspace / raw / segment / history PASS',undo_mode)

def navigation_regression(entry):
    left,up,right,down=range(0xff51,0xff55)
    def snap(session=sid):
        ctx=Context(c.sizeof(Context)-4);assert r.RimeGetContext(session,c.byref(ctx))
        try:return ctx.c,ctx.h,ctx.n  # composition cursor, highlighted row, page count
        finally:r.RimeFreeContext(c.byref(ctx))
    def press(code,mask=0,handled=True,session=sid):
        actual=r.RimeProcessKey(session,code,mask)
        assert bool(actual)==handled,(entry,hex(code),mask,actual,view(session,True))
        co=Commit(c.sizeof(Commit)-4)
        if r.RimeGetCommit(session,c.byref(co)):
            text=co.text.decode();r.RimeFreeCommit(c.byref(co));raise AssertionError((code,text))
    r.RimeClearComposition(sid)
    for mask in (0,1,4,8,5,9):
        for code in (left,right,up,down):press(code,mask,False)
    assert view()==('',[])
    key('jsj');original=view(raw=True)
    for mask in (1,4,8,5,9):
        for code in (left,right,up,down):
            if os.getenv('NAV_TEST')=='custom' and (code,mask)==(down,4):continue
            press(code,mask,False)
    assert view(raw=True)==original and snap()[1]==0
    press(down);assert snap()[1]==1,snap()
    press(up);assert snap()[1]==0,snap()
    if os.getenv('NAV_TEST')=='custom':
        press(down,4);assert snap()[1]==1
        press(ord('%'));assert snap()[1]==0
        press(ord('&'));assert snap()[1]==1
    press(left);assert snap()[0]==2,snap()
    press(0xff50);assert snap()[0]==0,snap()
    press(right);assert snap()[0]>0,snap()
    press(0xff57);assert view(raw=True)==original
    key('jsj');press(left);press(0xffff);assert key('\r',clear=False)[0]=='js'
    for seq,raw in [('jsj!iti','jsjiti'),('jsJiti','jsJiti'),('rgvn!@7kh','rgvnkh')]:
        key(seq);before=view(raw=True)
        press(down);assert snap()[1]==1,(seq,snap())
        press(up);assert snap()[1]==0
        press(left);assert snap()[0]==len(seq.split('!')[0] if '!' in seq else 'jsj')-1,(seq,snap())
        press(right);assert view(raw=True)==before,(seq,view(raw=True),before)
        press(0xff50);assert snap()[0]==0
        press(0xff57);assert view(raw=True)==before
        press(left);assert key('\r',clear=False)==(raw,'',[])
    key('jsj!it');press(left);assert key('i',clear=False)[1]=='ji st ji 锁3字'
    key('jsj!iti');press(left);assert key('[\b',clear=False)[1]=='ji s ji 锁3字'
    key('rgvn!@7kh');press(left);assert key('1',clear=False)[1].startswith('人工')
    for seq in ('b!q',):
        key(seq);before=view(raw=True)
        assert before[1]==[''],(seq,before)
        for code in (up,down):press(code,0,False)
        assert view(raw=True)==before
    other=V(r.RimeCreateSession());assert other.value
    try:
        assert r.RimeSelectSchema(other,entry.encode());key('jsj!iti');key('jsj',session=other)
        press(down,session=other);assert snap(other)[1]==1 and snap()[1]==0
        press(left);assert snap()[0]==2 and snap(other)[1]==1
        assert key('\r',clear=False)[0]=='jsjiti'
    finally:r.RimeDestroySession(other)
    print(entry,'native cursor / empty and modified arrows / lock / segment / sessions PASS',os.getenv('NAV_TEST'))


def keysym_regression():
    def event(code, mask=0):
        r.RimeProcessKey(sid,code,mask)
        co=Commit(c.sizeof(Commit)-4)
        if r.RimeGetCommit(sid,c.byref(co)):
            text=co.text.decode();r.RimeFreeCommit(c.byref(co))
            assert not text, (hex(code),mask,text)
    for normal in (False,True):
        option('normal',normal)
        for mask in (0,1):
            for code in (0xff51,0xff52,0xff53,0xff54,0xff50,0xff57,0xff58,0xff63,0xff20,0xff3b,0xff3d):
                r.RimeClearComposition(sid);event(code,mask)
                assert view()==('',[]),(hex(code),mask,view())
                for seq,raw in [('jsj','jsj'),('jsJiti','jsJiti'),('jsj!iti','jsjiti'),('rgvn!@7kh','rgvnkh')]:
                    key(seq);event(code,mask)
                    result=key('\r',clear=False)
                    assert result==(raw,'',[]),(seq,hex(code),mask,result)
        # Native left/right must not add spelling letters.
        key('jsj');event(0xff51);assert key('a\r',clear=False)[0]=='jsaj'
        key('jsj');event(0xff51);event(0xff53);assert key('a\r',clear=False)[0]=='jsja'
        page=key('b!u')[2];event(0xff54);assert key(' ',clear=False)[0]==page[1]
        key('b!u');event(0xff54);event(0xff52);assert key(' ',clear=False)[0]==page[0]
    option('normal',False)
    for letter in 'qrst':
        key('jsj');event(0x01000000+0xfee0+ord(letter));assert key('\r',clear=False)[0]=='jsj'+letter
    print('Rime arrows / Shift / caret / slot / Home / End / Unicode PASS')

def option_regression(entry):
    names=('normal','manual','private','context','local','fuzzy','second_aux')
    def state(session):return tuple(bool(r.RimeGetOption(session,(name+'_'+k).encode())) for k in names)
    def select(word,by_tap=False):
        for _ in range(50):
            page=view()[1]
            if word in page:
                i=page.index(word)
                return tap(i) if by_tap else key(str(i+1),clear=False)[0]
            if not page or key('=',clear=False)[2]==page:break
        raise AssertionError((word,view(raw=True)))
    assert state(sid)==(False,False,True,True,False,False,False),state(sid)
    expected=(True,True,True,False,True,True,True)
    for k,on in zip(names,expected):option(k,on)
    assert r.RimeSelectSchema(sid,b'option_probe') and state(sid) is not None
    schema=c.create_string_buffer(128)
    assert r.RimeGetCurrentSchema(sid,schema,len(schema)) and schema.value==b'option_probe'
    assert r.RimeSelectSchema(sid,entry.encode()) and state(sid)==expected,state(sid)
    other=V(r.RimeCreateSession());assert other.value
    try:
        assert r.RimeSelectSchema(other,entries[-1].encode()) and state(other)==expected,state(other)
        option('context',True);option('normal',False);option('manual',False);option('local',False)
        assert state(other)==state(sid)
    finally:r.RimeDestroySession(other)
    assert key('jsj!iyu]tvc]imj ')[0]=='计算机'
    assert key('rgvn!@7kpd]hhh1.iov]fsb ')[0]=='人工智能'
    option('second_aux',False)
    for normal in (True,False):
        option('normal',normal)
        for seq in ('jsj!YU','jsj!iYU]tVC]iMJ','jsj!:yu:]VC]MJ','jsj!YQ\bU'):
            assert '计算机' in key(seq)[2],(seq,view(raw=True))
        assert '计算机' not in key('jsj!YQ')[2]
        assert key('jsj!:yu:\r')[0]=='jsjyu'
        assert '中国' not in key('zg!h/KA]oKY')[2]  # 中 also has a fourth-tone reading
        assert '中国' in key("zg!h'KA]oKY")[2],view(raw=True)
        option('fuzzy',False);assert '中国' not in view()[1],view(raw=True)
        option('fuzzy',True);assert '中国' in view()[1],view(raw=True)
        assert key('\r',clear=False)[0]=="zgh'KAoKY"
        key('zg!ho');assert select('中国')=='中国'
        key('zgnh!@7hKA]oKY');assert select('中国',True)==''
        key('iRE]dNZ',clear=False);assert select('你好',True)=='中国你好'
        key('rgzn!@7kPD]hHH');assert select('人工')==''
        key('.i:ov:]fSB',clear=False);assert select('智能')=='人工智能'
        key('rgzn!@7kh1.iOV]fSB');option('fuzzy',False)
        assert view()[0].startswith('人工') and '智能' not in view()[1],view(raw=True)
        option('fuzzy',True);assert select('智能')=='人工智能'
    option('normal',False);option('fuzzy',False)
    assert r.RimeSelectSchema(sid,b'option_probe') and r.RimeSelectSchema(sid,entry.encode())
    assert state(sid)==(False,False,True,True,False,False,False),state(sid)
    assert '中国' not in key('zg!hKA]oKY')[2]
    assert not settings.exists()
    print(entry,'option round trip / built-in shape / fuzzy lock + segments / native tap PASS',flush=True)

def stream_regression():
    option('normal',False);option('private',True);option('fuzzy',False)
    for raw in ('j'*6, 'jsj'+'abcdefghijklmnopqrstuvwxyz'*10, 'x'*257):
        for i,ch in enumerate(raw):
            text,pre,page=key(ch,clear=i==0)
            assert not text and page and all(page),(i,pre,page)
        if len(raw)>32:
            assert view(raw=True)[0]==raw,(raw,view(raw=True))
            prefix=page[0];tail=raw[len(prefix):]
            assert key('1',clear=False)[0]==prefix
            assert key('\r',clear=False)[0]==tail
            page=key(raw)[2];assert tap(0)==page[0],view(raw=True)
            assert key('\r',clear=False)[0]==tail
            assert key(raw+'\b\r')[0]==raw[:-1]
    print('Continuous initials to 263 keys / native tap / tail preservation PASS')

def entry_integration(entry):
    from itertools import permutations
    def switch():
        r.RimeClearComposition(sid)
        assert r.RimeSelectSchema(sid,b'option_probe') and r.RimeSelectSchema(sid,entry.encode())
    def host(schema,rules):
        # Match the managed block emitted by CyIME SpellingPatches, including
        # unrelated transforms and the separate user-fuzzy marker.
        lines=['patch:', '  # BEGIN CYIME SPELLING','  "speller/algebra":']
        lines += ['    - "'+item+'"' for item in rules+['xform/^zh/V/']]
        if rules:lines.append('  "translator/cyime_user_fuzzy": true')
        lines+=['  # END CYIME SPELLING','']
        (test/(schema+'.custom.yaml')).write_text('\r\n'.join(lines),encoding='utf-8-sig')
    def enabled():return bool(r.RimeGetOption(sid,(name+'_fuzzy').encode()))
    for normal in (False,True):
        option('normal',normal)
        for order in permutations(('u','/','YB')):
            seq='b!'+''.join(order)
            assert key(seq)==('','bu3YB 锁1字',['补']),(seq,view(raw=True))
            assert key(seq+'\b\r')[0]=='b'+''.join(order)[:-1]
        for seq in ('bu/YB','bu/:yb:','b!uYb/','b!u/Yb','b!Y/uB','b!u:YB:/'):
            assert key(seq)==('','bu3YB 锁1字',['补']),(seq,view(raw=True))
        assert '补' not in key('bu/YQ')[2]
        assert key('bu/YB\r')[0]=='bu/YB'
        assert '计算机' in key("jsj!i.YU]t.VC]i'MJ")[2]
        assert '计算机' in key(('jistji' if normal else 'jsjiti')+"..'MJ")[2]
        assert key("rgvn!@7k;PD]h'HH1i.OV]f;SB ")[0]=='人工智能'
    option('normal',False)
    assert '智能' not in key('zn!i.OV]k;SB')[2]
    z='fuzz/^zh/z/';nl='fuzz/^n/l/';base='double_pinyin_shoudao'
    host('double_pinyin_flypy',[nl]);host('rime_ice',[nl,z]);host(base,[z]);switch()
    assert enabled()
    for seq in ('zgho','zg!ho','zgnh!@7ho'):
        page=key(seq)[2];assert '中国' in page,(seq,page);print(seq,page)
    assert '你好' not in key('lh!iRE]dNZ')[2]
    option('fuzzy',False);switch();assert not enabled()
    host(base,[nl]);switch();assert enabled()
    assert '中国' not in key('zg!hKA]oKY')[2]
    assert '你好' in key('lh!id')[2],view(raw=True)
    host(base,[]);switch();assert not enabled()
    host(base,[z,nl,'fuzz/eng$/en/']);switch();assert enabled()
    assert '智能' in key('zn!i.OV]k;SB')[2],view(raw=True)
    assert key('rgzn!@7kh1.iOV]k;SB ')[0]=='人工智能'
    host(base,[]);switch();assert not enabled()
    for size in (4,5,6,7,16):
        raw='j'*size
        page=key(raw+'!@6i.YU')[2];assert '计' in page,page
        for i in range(size):
            if i:page=key('6i.YU',clear=False)[2]
            assert '计' in page,(i,page)
            text=key(str(page.index('计')+1),clear=False)[0]
        assert text=='计'*size,(size,text)
        assert text in key(raw)[2],(size,view())
        assert text in key(raw+'!')[2],(size,view())
        switch();assert text in key(raw)[2],(size,view())
    print('Host groups / light fuzzy ranking / tone + auxiliary permutations / personal initials PASS')


def upgrade_regression():
    def reload():
        r.RimeClearComposition(sid)
        assert r.RimeSelectSchema(sid,b'option_probe') and r.RimeSelectSchema(sid,standard.encode())
    mode=test/(name+'.digit-mode.txt');overlay=test/(name+'.pe-bindings.txt')
    option('normal',False);option('private',True)
    assert '确认' in key('mpeadou')[2][0]
    assert key('n',clear=False)==('','',[]) and not overlay.exists()
    assert '已应用' in key('mpeadouy')[2][0]
    key('\b',clear=False);assert '锁1字' in key('b%')[1]
    saved=overlay.read_bytes();assert saved.strip()==b'1 28'
    reload();assert '锁1字' in key('b%')[1]
    assert '启用' in key('mpetone')[2][0];key('n',clear=False);assert not mode.exists()
    assert '已启用' in key('mpetoney')[2][0];key('\b',clear=False)
    assert '补' in key('bu3')[2] and not key('bu3')[0]
    assert '补' in key('b%u3YB')[2]
    assert key('bu3\r')[0]=='bu3'
    reload();assert '补' in key('b%u3YB')[2] and mode.read_bytes()==b'1'
    assert '已恢复' in key('mpetoney')[2][0];key('\b',clear=False)
    assert key('bu3')[0] and '锁1字' in key('b%')[1]
    assert saved==overlay.read_bytes() and mode.read_bytes()==b'0'
    assert '已应用' in key('mpeaaaly')[2][0];key('\b',clear=False);reload()
    assert '锁1字' in key('b!')[1] and not overlay.read_bytes()
    assert (test/'xime.custom.yaml').read_text('utf8')==legacy_layout
    assert (test/(name+'.txt')).read_text('utf8')=='legacy data only'
    original=settings.read_bytes() if settings.exists() else None
    prior=''.join(f'key tone{i} {i}\nkey pick{i} Ctrl+{i}\n' for i in range(1,6))
    settings.write_text(prior,encoding='utf8');reload()
    assert '补' in key('bu3')[2] and settings.read_text('utf8')==prior
    if original is not None:settings.write_bytes(original)
    print(standard,'legacy overlay / mpetone / stale layout and Lua isolation PASS')

def verify(entry):
    r.RimeClearComposition(sid)
    assert r.RimeSelectSchema(sid,entry.encode()),entry
    option('normal',False);option('private',True)
    if os.getenv('NAV_TEST'):
        navigation_regression(entry);return
    if undo_mode:
        slot_regression();return
    if not any(os.getenv(k) for k in ('CUSTOM_TEST','HOST_TEST','RULE_TEST','FOLLOW_TEST')):option_regression(entry)
    literal_regression()
    if not any(os.getenv(k) for k in ("CUSTOM_TEST","RULE_TEST","FOLLOW_TEST")):
        keysym_regression()
        navigation_regression(entry)
    if not any(os.getenv(k) for k in ('CUSTOM_TEST','HOST_TEST','RULE_TEST','FOLLOW_TEST')):slot_regression()
    if not any(os.getenv(k) for k in ('CUSTOM_TEST','HOST_TEST','RULE_TEST','FOLLOW_TEST')):locked_auto_regression()
    if follow:
        option('manual',True)
        for seq,word,expected in [('zgho','中国',follow=='on'),('jsjuti','计算机',follow=='on'),('jsjtii','计算机',follow=='on'),('jsjti','计算机',follow=='on'),('jsjiiti','计算机',follow in ('manual','host'))]:
            page=key(seq)[2];found=False
            for _ in range(40):
                cxt=Context(c.sizeof(Context)-4);assert r.RimeGetContext(sid,c.byref(cxt))
                found=any(cxt.cands[i].text.decode()==word and (cxt.cands[i].comment or b'').decode().startswith(('模糊','纠错')) for i in range(cxt.n));r.RimeFreeContext(c.byref(cxt))
                if found:break
                nxt=key('=',clear=False)[2]
                if nxt==page:break
                page=nxt
            assert found==expected,(seq,follow,found)
        print('CyIME follow',follow,'PASS');return
    if os.getenv('RULE_TEST'):
        option('manual',True)
        for seq,w in [('zgho','中国'),('jsjiti','计算机'),('jsjuti','计算机'),('jsjtii','计算机'),('jsjti','计算机'),('jsjiiti','计算机')]:
            page=key(seq)[2];found=False
            for _ in range(30):
                cxt=Context(c.sizeof(Context)-4);assert r.RimeGetContext(sid,c.byref(cxt))
                candidates=[(cxt.cands[i].text.decode(),(cxt.cands[i].comment or b'').decode()) for i in range(cxt.n)];r.RimeFreeContext(c.byref(cxt))
                for word,comment in candidates:
                    if word==w:
                        if seq=='jsjiti':assert '纠错' not in comment and '模糊' not in comment
                        else:assert comment.startswith('模糊' if seq=='zgho' else '纠错'),(seq,word,comment)
                        found=True;print(seq,word,comment);break
                if found:break
                nxt=key('=',clear=False)[2]
                if nxt==page:break
                page=nxt
            assert found,(seq,page)
        for seq in ('vn!i]kSB','vn!]kSB','rgvn!@7kh1.i]kSB'):
            assert '智能' in key(seq)[2],(seq,view(raw=True))
        option('fuzzy',False);assert '智能' not in view()[1]
        option('fuzzy',True)
        print(entry,'fuzzy / correction PASS');return
    if os.getenv('CUSTOM_TEST'):
        for code,mask in [(106,5),(65477,8),(65478,0)]:
            key('jsj');r.RimeProcessKey(sid,code,mask);assert view()[0]=='j s j 锁3字',(code,mask,view())
        assert key('jsJiYJ')[1].startswith('jiYJ s j'),key('jsJiYJ')
        assert key('JsJ')==key('jsj!')
        for seq in ('jsj%YJ','jsj%ZS','jsj%iyj','jsj!iYJ]tSZ]iMJ','jsj%]SZ','jsj%]tsz'):
            result=key(seq); assert '计算机' in result[2],(seq,result)
        assert '计算机' not in key('jsj!YU')[2]
        assert key('jsj%iyj')[1].startswith('jiYJ s j')
        assert key('\r',clear=False)==('jsjiyj','',[])
        assert key('jsj!i]t]imj\r')==('jsjitimj','',[])
        assert key('jsj!i]t]iMJ\r')==('jsjitiMJ','',[])
        assert key('jsJiYJ\x03')==('jsJiYJ','',[])
        assert key('jsj%iyj]tsz]imj1')[0]=='计算机'
        assert key('rgvn%&7kRR]h1.i]f1')[0]=='人工智能'
        print(entry,'custom bindings / aux / second-aux PASS');return
    if os.getenv('HOST_TEST'):
        page=key('jsjiti')[2];assert '稷祘稷' in page,page
        option('local',True);assert '稷祘稷' not in key('jsjiti')[2]
        option('local',False);print(entry,'synthetic native pinyin dictionary PASS');return
    option('manual',True)
    for seq in ('zgho','jsjuti','jsjtii','jsjti','jsjiiti'):
        page=key(seq)[2]
        for _ in range(30):
            cxt=Context(c.sizeof(Context)-4);assert r.RimeGetContext(sid,c.byref(cxt))
            comments=[(cxt.cands[i].comment or b'').decode() for i in range(cxt.n)];r.RimeFreeContext(c.byref(cxt))
            assert all(not v.startswith(('模糊','纠错')) for v in comments),(seq,comments)
            nxt=key('=',clear=False)[2]
            if nxt==page:break
            page=nxt
    option('manual',False)
    r.RimeClearComposition(sid)
    for k in string.digits+'!@+':
        assert not r.RimeProcessKey(sid,ord(k),0) and view()==('',[]),(k,view())
    assert key(',')[0]=='，'
    before=key('jsj');assert not r.RimeProcessKey(sid,ord('%'),0) and view()==before[1:],view()
    for seq,word in [('hxlg','还行'),('beuy','补上'),('jsjiti','计算机'),('dbiauu','打不出'),('evyiey','是这样')]:
        assert not key(seq[:3])[0]
        result=key(seq);assert word in result[2],(seq,result)
        if seq in ('hxlg','beuy','jsjiti'):
            assert key(seq+'n\r')==(seq+'n','',[]),seq
            assert key(seq+'{')[0]==word[0] and key(seq+'}')[0]==word[-1]
    for seq,expected in [('jsjiti', 'jsj〔iti〕 · 补韵'),('jsj', '〔jsj〕 · 声母'),('jsj!i.t', 'ji4 〔st〕 j 锁3字')]:
        key(seq);assert view(raw=True)[0]==expected,(seq,view(raw=True))
    for seq in ['jsj','jsjiti','b!','jsj!iti','jsJiti']:
        assert key(seq+'67890')==key(seq),seq
    for base_key,mask,seq,expected in [(49,1,'b','b!'),(50,1,'rgvn!','rgvn!@'),(91,1,'jsjiti',None)]:
        if expected:want=key(expected)
        key(seq);r.RimeProcessKey(sid,base_key,mask)
        if expected:assert view()==want[1:],(seq,view(),want)
        else:
            commit=Commit(c.sizeof(Commit)-4);assert r.RimeGetCommit(sid,c.byref(commit));assert commit.text.decode()=='计';r.RimeFreeCommit(c.byref(commit))
    for cap in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        assert key('h'+cap)==key('h'+cap.lower()+'!'),cap
    for fn in [lambda x:(ord(x),0),lambda x:(ord(x.lower()),1),lambda x:(ord(x),1)]:
        for seq in ['JsJiti','JSJiti','jsJiti','jSJiti']:
            result=key(seq,uppercase=fn);assert result==key('jsj!iti'),(seq,result)
    assert key('JsJ\b')==key('Js')
    assert key('JsJ\b\b')==key('J')
    assert key('b!u/')==key('b!/u')==key('b\tu/') and '补' in key('b!u/')[2]
    assert '锁1字' in key('b!q')[1],key('b!q')
    assert key('b!q\b')==key('b!')
    assert key('jsj!iti')[1].startswith('ji st ji')
    assert key('jsj!]t')[1].startswith('j st j') and '计算机' in key('jsj!)t')[2]
    assert key('jsj!]t[i')==key('jsj!)t(i')
    assert key("jsj!i.t.i'1")[0]=='计算机'
    assert key("jsJiti]..'1")[0]=='计算机'
    assert key("jsjiti..'")[1]=='jsjiti441'
    assert key('jsj=')[2]!=key('jsj')[2]
    assert key('jsjiti]')[1]=='ji st ji 锁3字',key('jsjiti]')
    assert key('`jistji]')[1]=='ji st ji 锁3字',key('jistji]')
    key('`')
    assert key('rgv!@7kh1+n+')[1].startswith('人工〈v n〉'),key('rgv!@7kh1+n+')
    assert key('rgv!@7kh1+n!')[1]==key('rgv!@7kh1+n+')[1]
    for glyph,other in zip('！＠（）｛｝［］','!@(){}[]'):
        want=key('jsj'+other)
        for code in [0x01000000+ord(glyph)]+([] if glyph in '（）＠［］' else [ord(glyph)]):
            key('jsj');r.RimeProcessKey(sid,code,0)
            co=Commit(c.sizeof(Commit)-4);text=''
            if r.RimeGetCommit(sid,c.byref(co)):text=co.text.decode();r.RimeFreeCommit(c.byref(co))
            assert (text,*view())==want,(glyph,code,want,text,view())
    assert key('jsj=-')==key('jsj')
    for seq,w in [('vg','中国'),('nh','你好'),('xdmzda','循道码'),('rgvnkhif','人工智能'),('hlde/,','好了')]:
        assert w in key(seq)[2],(seq,key(seq))
    assert key('b!u/\b')==key('b!u')
    assert key('rgvn!@7kh1.if\x1b')==('','',[])
    assert key('rgvn!khif@71.1')[0]=='人工智能'
    assert key('rgvnkhif~71.1')[0]=='人工智能'
    assert key('jsj!iti].')[1]=='ji4 st ji 锁3字'
    for i in range(1,6):
        page=key('jsj')[2];assert len(page)>=i,page
        assert key(str(i),clear=False)[0]==page[i-1],(i,page)
    assert key('rgvn!@7kh1.if1')[0]=='人工智能'
    assert key('rgvn\t~7kh1.if1')[0]=='人工智能'
    assert key('RGVN@7kh1.if1')[0]=='人工智能'
    assert key('rgvn!@7kh1\b')==key('rgvn!@7kh')
    assert key('rgvn!@7kh')==key('rgvn!@60kh')
    for d,n in [('6',1),('7',2),('8',3),('89',2),('80',4),('69',1),('800',4)]:
        result=key('rgvn!@'+d);assert '分段 1–'+str(n) in result[1] and all(len(x)==n for x in result[2]),(d,result)
    key('rgvn!@7kh');assert not tap(0) and view()[0].startswith('人工'),view()
    key('.if',clear=False);assert tap(0)=='人工智能'
    assert key('`nihd1')[0]=='你好'
    assert key('nihd67890')==key('nihd')
    assert key('jsj!iti1')[0]=='计算机'
    assert key('rkghvinf@7'+'1.1')[0]=='人工智能'
    key('`');option('manual',True);assert key('hxlgn')[0]=='';option('manual',False)
    if name.endswith('_pe'):
        page=key('jsj')[2]
        for _ in range(12):
            if '减速机' in page:break
            page=key('=',clear=False)[2]
        assert '减速机' in page and key('xabc1')[0]=='专属短语',page
        option('local',True);assert '减速机' not in key('jsj')[2] and '专属短语' not in key('xabc')[2];option('local',False)
    for reverse,direct,w in [('edsd', 'esdd', '首道'), ('xdmzda', 'xzddma', '循道码'), ('epxc', 'expc', '双拼'), ('xxli', 'xlxi', '学习')]:
        assert w in key(reverse)[2],(reverse,w,view())
        option('normal',True)
        assert w in key(direct)[2],(direct,w,view())
        option('normal',False)
    for code,w in [('hxly', '还行'), ('jsjiri', '计算机'), ('buuh', '补上')]:
        assert w not in key(code)[2],(code,w,view())
    for i,tone in enumerate("';/.,",1):
        assert key('ma'+tone)[1]=='ma'+str(i)
    for seq in ('jsj=','be','rgvn!@7kh'):
        page=key(seq)[2]
        for pos,w in enumerate(page,1):
            result=key(seq+str(pos))
            if '@' in seq:assert not result[0] and result[1].startswith(w)
            else:assert result==(w,'',[])
    print(entry,'uppercase / lock / segment / cursor / number / undo / native tap PASS',flush=True)
try:
    assert send('jsj')[2], 'no candidates'
    if os.getenv('PROBE'):
        for i,k in enumerate(os.environ['PROBE']):send(k,clear=i==0)
        sys.exit(0)
    for entry in entries:verify(entry)
    if not (os.getenv('NAV_TEST') or undo_mode or follow or os.getenv('RULE_TEST') or os.getenv('CUSTOM_TEST') or os.getenv('HOST_TEST')):
        assert not list(test.glob(name+'.count-*.txt'))
        option('private',False);option('normal',False)
        assert key('rgkh vnif')[2][0]=='智能'
        assert key('rgvn!@7kh1.if1')[0]=='人工智能'
        assert '人工智能' in (test/(name+'.words.txt')).read_text('utf8')
        option('pure_first',True)  # 测试两组简拼合词，不采用单字声韵解读
        got=key('vg nh \x01');assert got[0]=='中国你好',got
        assert '中国你好' in (test/(name+'.words.txt')).read_text('utf8')
        second=key('nh')[2][1];assert key('nh_\x02')[2][0]==second
        assert key('nh\x02')[2][0]=='你好'
        page=key('jsjnui')[2];assert '减速机' in page,page
        assert key(str(page.index('减速机')+1),clear=False)[0]=='减速机'
        assert '减速机' in (test/(name+'.words.txt')).read_text('utf8')
        option('local',True);assert '减速机' in key('jsjnui')[2]
        assert all(f.name.startswith(name+'.') for f in test.glob('mortis_*.*.txt'))
        entry_integration(entries[0]);stream_regression();upgrade_regression()
        print('learning / context / join / pin / isolation PASS')
finally:
    r.RimeDestroySession(sid);r.RimeFinalize()
    os.chdir(here);temp.cleanup()
