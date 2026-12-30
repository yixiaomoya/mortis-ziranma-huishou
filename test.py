from pathlib import Path
from zipfile import ZipFile
import os,ctypes as c,sys,tempfile,re
import yaml
here=Path(__file__).resolve().parent
name='mortis_pyjj_huishou_pe'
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
version=re.search(r"version: '([0-9.]+)'",(here/'package'/f'{name}.schema.yaml').read_text('utf8'))[1]
with ZipFile(here/f'回音码-PE-{version}.zip') as z:
    from audit import audit
    audit(z)
    entries=[name]
    assert 'xime.custom.yaml' not in z.namelist()
    assert [n for n in z.namelist() if n.endswith('.schema.yaml')]==[name+'.schema.yaml']
    for n in z.namelist():assert z.read(n)==(here/'package'/n).read_bytes(),n
    meta=yaml.safe_load(z.read(f'{name}.schema.yaml'))
    assert meta['schema']['input_scheme']=='external' and meta['menu']=={'page_size':5}
    assert meta['engine']['processors'][0].startswith('lua_processor')
    assert 'mortis_pyjj_pe_docs/回音配置.html' in z.namelist()
    z.extractall(test)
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
    for seq,expected in [('jsj','jsj'),('jsjici','jsjici'),('jsJici','jsJici'),('JsJici','JsJici'),('JsJ\b','Js'),
                         ("jsjici..'","jsjici..'"),("jsjici..'\b","jsjici.."),('b!y','by'),('jsj!i.c','jsji.c'),
                         ('rgvn!@7ry','rgvnry'),('rgvn!@7ry1.it','rgvnry.it'),('RGVN@7ry','RGVNry'),
                         ('rgv!@7ry1+N+','rgvryN'),('jsj!i.c\b','jsji.'),('jsj!]c[i','jsjci')]:
        for special in ('\r','\x03'):
            result=key(seq+special);assert result==(expected,'',[]),(seq,expected,result)
    for seq,expected in [('jsj','〔jsj〕 · 声母'),('jsjici','jsj〔ici〕 · 补韵'),('jsj!i.c','〔ji4C〕 s j 锁3字' if os.getenv('CUSTOM_TEST') else 'ji4 〔sc〕 j 锁3字')]:
        key(seq);assert view(raw=True)[0]==expected,(seq,view(raw=True))
    option('normal',True);key('jiscji');assert view(raw=True)[0]=='jisc〔ji〕 · 双拼',view(raw=True)
    assert key('\r',clear=False)==('jiscji','',[])
    assert key('jiscji ')[0]=='计算机'
    option('normal',False);option('manual',False)
    assert key('jsjici ')[0]=='计算机'
    print('Original preedit / Return and tilde literal commit / undo PASS')

def locked_auto_regression():
    option('manual',False)
    for normal in (False,True):
        option('normal',normal)
        raw=('jiscji' if normal else 'jsjici')
        for prefix in (raw,raw+"..'"):
            typed=prefix+('abcdefghijklmnopqrstuvwxyz'*10)[:256]
            assert key(typed)[0]==''
            assert view(raw=True)[0]==typed,(normal,view(raw=True)[0])
            assert key('\b\bxy\r',clear=False)==(typed[:-2]+'xy','',[])
            assert key(typed+'\x03')==(typed,'',[])
            assert key(prefix+'n\b')==key(prefix)
        for code in ('jsj!ici','jsj\tici','jsJici','JsJici','jsj!i.c.i\'','b!u/'):
            text,pre,page=key(code)
            assert not text and page and page[0] and '锁' in pre,(code,text,pre,page)
            assert key('n',clear=False)[:2]==(page[0],'n'),code
        for stem in ('jsj!]]i','jsJ))i','jsj\t[i','jsj!i]c]i'):
            text,pre,page=key(stem)
            assert not text and page and page[0] and '〔ji〕' in view(raw=True)[0],(stem,view(raw=True))
            result=key('n',clear=False)
            assert result[:2]==(page[0],'n'),(stem,page,result)
        for seq in ('jsj!]]','jsj!ici]','jsj!ici[','jsj!]]i[','jsJici]'):
            assert not key(seq+'n')[0],(seq,view(raw=True))
        assert key('jsj!]]i\bn')[0]==''
        assert key('jsj!ici][n')[:2]==('计算机','n')
        assert key('jsj!]]i\r')==('jsji','',[])
        assert key('b!yn')[0]==''
        assert key('rgvn!@7ryitn')[0]==''
        assert key('jsj!ici]..\'')[0]==''
        option('manual',True)
        assert key('jsj!icin')[0]=='' and key('jsJicin')[0]=='' and key('jsj!]]in')[0]==''
        option('manual',False)
    option('normal',False)
    page=key('b!u')[2];assert len(page)>=2
    assert key('_n',clear=False)[:2]==(page[1],'n')
    assert key('jsjicin\r')==('jsjicin','',[])
    key('jsj!ici');assert key('!',clear=False)[1]=='jsj'
    assert key('icin\r',clear=False)==('jsjicin','',[])
    print('Locked focused final slot / skipped vowels / unlocked 256+ / tone / manual PASS')

def slot_regression():
    for erase in ('\b','%') if undo_mode else ('\b',):
        for normal in (False,True):
            option('normal',normal)
            for prefix in ('jsj!ici','jsJici','jiscji' if normal else 'jsjici'):
                seq=prefix+(']' if '!' not in prefix and 'J' not in prefix else '[')
                before=key(seq[:-1]);key(seq);result=key(erase,clear=False)
                if undo_mode=='1':
                    assert result==before,(seq,before,result)
                else:
                    assert view(raw=True)[0]=='ji 〔s〕 ji 锁3字',(seq,view(raw=True))
                    assert key('c',clear=False)[0]=='' and view(raw=True)[0]=='ji 〔sc〕 ji 锁3字'
                    if '!' in prefix or 'J' in prefix:assert key(']n',clear=False)[:2]==('计算机','n')
                    assert key(seq+erase+'\r')[0]==('jisji' if prefix=='jiscji' else 'jsJii' if prefix=='jsJici' else 'jsjii')
            if undo_mode:
                from itertools import permutations
                for parts in permutations(('SZ','.','c')):
                    suffix=''.join(parts);seq='jsj!]'+suffix
                    for count in range(1,len(suffix)+1):
                        expected=suffix[:-count]
                        assert key(seq+erase*count+'\r')[0]=='jsj'+expected,(seq,count)
                        if undo_mode=='0':
                            key(seq+erase*count)
                            slot='s'+('c' if 'c' in expected else '')+('4' if '.' in expected else '')+''.join(v for v in expected if v.isupper())
                            assert view(raw=True)[0].startswith('j 〔'+slot+'〕 j'),(seq,count,view(raw=True))
                if undo_mode=='0':
                    for seq,expected in [('jsj!]c.SZ]i[','jsjc.Si'),('jsj!]SZ.c]i[','jsjSZ.i'),('jsj!]S.cZ]i[','jsjS.ci'),('jsj!@7i]SZ.c[','jsjSZ.c'),('jsj!@7i]SZ.c','jsjiSZ.'),('jsj!@7i]c.SZ','jsjic.S')]:
                        assert key(seq+erase+'\r')[0]==expected,(seq,expected)
                    assert key('jsj!]S.cZ]i['+erase*2+'\r')[0]=='jsjS.i'
                    assert key('jsj!]S.cZ]i['+erase*3+'\r')[0]=='jsjSi'
                seq='rgvn!@7ry1.it['
                if undo_mode=='0':
                    assert key(seq+erase+'\r')[0]=='rgvnry.t'
                    assert key(seq+erase*2+'\r')[0]=='rgvnryt'
                    key(seq+erase*2);assert '人工〈〔v〕 nt〉' in view(raw=True)[0],view(raw=True)
                else:assert key(seq+erase)==key(seq[:-1])
        option('normal',False)
        assert key('jsjici'+erase+'\r')==('jsjic','',[])
        if undo_mode=='1':
            assert key('rgv!@7ry1+n+'+erase*3)==key('rgv!@7ry1')
            assert key('rgvn!@60'+erase)==key('rgvn!@6')
        else:
            assert key('rgvn!@60'+erase)==key('rgvn!')
            assert key('jsj!ici[.['+erase+'\r')[0]=='jsjci.'
            assert key('jsj!ici[.'+erase+'\r')[0]=='jsjici'
            assert key('jsj!].c'+erase+'\r')[0]=='jsj.'
            assert key('jsj!ici['+erase+'c'+erase+'\r')[0]=='jsjii'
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
    for seq,raw in [('jsj!ici','jsjici'),('jsJici','jsJici'),('rgvn!@7ry','rgvnry')]:
        key(seq);before=view(raw=True)
        press(down);assert snap()[1]==1,(seq,snap())
        press(up);assert snap()[1]==0
        press(left);assert snap()[0]==len(seq.split('!')[0] if '!' in seq else 'jsj')-1,(seq,snap())
        press(right);assert view(raw=True)==before,(seq,view(raw=True),before)
        press(0xff50);assert snap()[0]==0
        press(0xff57);assert view(raw=True)==before
        press(left);assert key('\r',clear=False)==(raw,'',[])
    key('jsj!ic');press(left);assert key('i',clear=False)[1]=='ji sc ji 锁3字'
    key('jsj!ici');press(left);assert key('[\b',clear=False)[1]=='ji s ji 锁3字'
    key('rgvn!@7ry');press(left);assert key('1',clear=False)[1].startswith('人工')
    for seq in ('b!y','x'*40):
        key(seq);before=view(raw=True)
        assert before[1]==[''],(seq,before)
        for code in (up,down):press(code,0,False)
        assert view(raw=True)==before
    other=V(r.RimeCreateSession());assert other.value
    try:
        assert r.RimeSelectSchema(other,entry.encode());key('jsj!ici');key('jsj',session=other)
        press(down,session=other);assert snap(other)[1]==1 and snap()[1]==0
        press(left);assert snap()[0]==2 and snap(other)[1]==1
        assert key('\r',clear=False)[0]=='jsjici'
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
                for seq,raw in [('jsj','jsj'),('jsJici','jsJici'),('jsj!ici','jsjici'),('rgvn!@7ry','rgvnry')]:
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

def verify(entry):
    r.RimeClearComposition(sid)
    assert r.RimeSelectSchema(sid,entry.encode()),entry
    option('normal',False);option('private',True)
    if os.getenv('NAV_TEST'):
        navigation_regression(entry);return
    if undo_mode:
        slot_regression();return
    literal_regression()
    if not any(os.getenv(k) for k in ("CUSTOM_TEST","RULE_TEST","FOLLOW_TEST")):
        keysym_regression()
        navigation_regression(entry)
    if not any(os.getenv(k) for k in ('CUSTOM_TEST','HOST_TEST','RULE_TEST','FOLLOW_TEST')):slot_regression()
    if not any(os.getenv(k) for k in ('CUSTOM_TEST','HOST_TEST','RULE_TEST','FOLLOW_TEST')):locked_auto_regression()
    if follow:
        option('manual',True)
        for seq,word,expected in [('zgyo','中国',follow=='on'),('jsjuci','计算机',follow=='on'),('jsjcii','计算机',follow=='on'),('jsjci','计算机',follow=='on'),('jsjiici','计算机',follow in ('manual','host'))]:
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
        for seq,w in [('zgyo','中国'),('jsjici','计算机'),('jsjuci','计算机'),('jsjcii','计算机'),('jsjci','计算机'),('jsjiici','计算机')]:
            page=key(seq)[2];found=False
            for _ in range(30):
                cxt=Context(c.sizeof(Context)-4);assert r.RimeGetContext(sid,c.byref(cxt))
                candidates=[(cxt.cands[i].text.decode(),(cxt.cands[i].comment or b'').decode()) for i in range(cxt.n)];r.RimeFreeContext(c.byref(cxt))
                for word,comment in candidates:
                    if word==w:
                        if seq=='jsjici':assert '纠错' not in comment and '模糊' not in comment
                        else:assert comment.startswith('模糊' if seq=='zgyo' else '纠错'),(seq,word,comment)
                        found=True;print(seq,word,comment);break
                if found:break
                nxt=key('=',clear=False)[2]
                if nxt==page:break
                page=nxt
            assert found,(seq,page)
        print(entry,'fuzzy / correction PASS');return
    if os.getenv('CUSTOM_TEST'):
        for code,mask in [(106,5),(65477,8),(65478,0)]:
            key('jsj');r.RimeProcessKey(sid,code,mask);assert view()[0]=='j s j 锁3字',(code,mask,view())
        assert key('jsJiYJ')[1].startswith('jiYJ s j'),key('jsJiYJ')
        assert key('JsJ')==key('jsj!')
        for seq in ('jsj%YJ','jsj%ZS','jsj%iyj','jsj!iYJ]cSZ]iMJ','jsj%]SZ','jsj%]csz'):
            result=key(seq); assert '计算机' in result[2],(seq,result)
        assert key('jsj%iyj')[1].startswith('jiYJ s j')
        assert key('\r',clear=False)==('jsjiyj','',[])
        assert key('jsj!i]c]imj\r')==('jsjicimj','',[])
        assert key('jsj!i]c]iMJ\r')==('jsjiciMJ','',[])
        assert key('jsJiYJ\x03')==('jsJiYJ','',[])
        assert key('jsj%iyj]csz]imj1')[0]=='计算机'
        assert key('rgvn%&7rRR]y1.i]t1')[0]=='人工智能'
        print(entry,'custom bindings / aux / second-aux PASS');return
    if os.getenv('HOST_TEST'):
        page=key('jsjici')[2];assert '稷祘稷' in page,page
        option('local',True);assert '稷祘稷' not in key('jsjici')[2]
        option('local',False);print(entry,'synthetic native pinyin dictionary PASS');return
    option('manual',True)
    for seq in ('zgyo','jsjuci','jsjcii','jsjci','jsjiici'):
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
    for seq,word in [('hxsq','还行'),('biug','补上'),('jsjici','计算机'),('dbuauu','打不出'),('ivyieg','是这样')]:
        assert not key(seq[:3])[0]
        result=key(seq);assert word in result[2],(seq,result)
        if seq in ('hxsq','biug','jsjici'):
            assert key(seq+'n\r')==(seq+'n','',[]),seq
            assert key(seq+'{')[0]==word[0] and key(seq+'}')[0]==word[-1]
    for seq,expected in [('jsjici', 'jsj〔ici〕 · 补韵'),('jsj', '〔jsj〕 · 声母'),('jsj!i.c', 'ji4 〔sc〕 j 锁3字')]:
        key(seq);assert view(raw=True)[0]==expected,(seq,view(raw=True))
    for seq in ['jsj','jsjici','b!','jsj!ici','jsJici']:
        assert key(seq+'67890')==key(seq),seq
    for base_key,mask,seq,expected in [(49,1,'b','b!'),(50,1,'rgvn!','rgvn!@'),(91,1,'jsjici',None)]:
        if expected:want=key(expected)
        key(seq);r.RimeProcessKey(sid,base_key,mask)
        if expected:assert view()==want[1:],(seq,view(),want)
        else:
            commit=Commit(c.sizeof(Commit)-4);assert r.RimeGetCommit(sid,c.byref(commit));assert commit.text.decode()=='计';r.RimeFreeCommit(c.byref(commit))
    for cap in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        assert key('h'+cap)==key('h'+cap.lower()+'!'),cap
    for fn in [lambda x:(ord(x),0),lambda x:(ord(x.lower()),1),lambda x:(ord(x),1)]:
        for seq in ['JsJici','JSJici','jsJici','jSJici']:
            result=key(seq,uppercase=fn);assert result==key('jsj!ici'),(seq,result)
    assert key('JsJ\b')==key('Js')
    assert key('JsJ\b\b')==key('J')
    assert key('b!u/')==key('b!/u')==key('b\tu/') and '补' in key('b!u/')[2]
    assert '锁1字' in key('b!y')[1],key('b!y')
    assert key('b!y\b')==key('b!')
    assert key('jsj!ici')[1].startswith('ji sc ji')
    assert key('jsj!]c')[1].startswith('j sc j') and '计算机' in key('jsj!)c')[2]
    assert key('jsj!]c[i')==key('jsj!)c(i')
    assert key("jsj!i.c.i'1")[0]=='计算机'
    assert key("jsJici]..'1")[0]=='计算机'
    assert key("jsjici..'")[1]=='jsjici441'
    assert key('jsj=')[2]!=key('jsj')[2]
    assert key('jsjici]')[1]=='ji sc ji 锁3字',key('jsjici]')
    assert key('`jiscji]')[1]=='ji sc ji 锁3字',key('jiscji]')
    key('`')
    assert key('rgv!@7ry1+n+')[1].startswith('人工〈v n〉'),key('rgv!@7ry1+n+')
    assert key('rgv!@7ry1+n!')[1]==key('rgv!@7ry1+n+')[1]
    for glyph,other in zip('！＠（）｛｝［］','!@(){}[]'):
        want=key('jsj'+other)
        for code in [0x01000000+ord(glyph)]+([] if glyph in '（）＠［］' else [ord(glyph)]):
            key('jsj');r.RimeProcessKey(sid,code,0)
            co=Commit(c.sizeof(Commit)-4);text=''
            if r.RimeGetCommit(sid,c.byref(co)):text=co.text.decode();r.RimeFreeCommit(c.byref(co))
            assert (text,*view())==want,(glyph,code,want,text,view())
    assert key('jsj=-')==key('jsj')
    for seq,w in [('vg','中国'),('nh','你好'),('hymvla','回音码'),('rgvnryit','人工智能'),('hlde/,','好了')]:
        assert w in key(seq)[2],(seq,key(seq))
    assert key('b!u/\b')==key('b!u')
    assert key('rgvn!@7ry1.it\x1b')==('','',[])
    assert key('rgvn!ryit@71.1')[0]=='人工智能'
    assert key('rgvnryit~71.1')[0]=='人工智能'
    assert key('jsj!ici].')[1]=='ji4 sc ji 锁3字'
    for i in range(1,6):
        page=key('jsj')[2];assert len(page)>=i,page
        assert key(str(i),clear=False)[0]==page[i-1],(i,page)
    assert key('rgvn!@7ry1.it1')[0]=='人工智能'
    assert key('rgvn\t~7ry1.it1')[0]=='人工智能'
    assert key('RGVN@7ry1.it1')[0]=='人工智能'
    assert key('rgvn!@7ry1\b')==key('rgvn!@7ry')
    assert key('rgvn!@7ry')==key('rgvn!@60ry')
    for d,n in [('6',1),('7',2),('8',3),('89',2),('80',4),('69',1),('800',4)]:
        result=key('rgvn!@'+d);assert '分段 1–'+str(n) in result[1] and all(len(x)==n for x in result[2]),(d,result)
    key('rgvn!@7ry');assert not tap(0) and view()[0].startswith('人工'),view()
    key('.it',clear=False);assert tap(0)=='人工智能'
    assert key('`nihd1')[0]=='你好'
    assert key('nihd67890')==key('nihd')
    assert key('jsj!ici1')[0]=='计算机'
    assert key('rrgyvint@7'+'1.1')[0]=='人工智能'
    key('`');option('manual',True);assert key('hxsqn')[0]=='';option('manual',False)
    if name.endswith('_pe'):
        page=key('jsj')[2]
        for _ in range(12):
            if '减速机' in page:break
            page=key('=',clear=False)[2]
        assert '减速机' in page and key('xabc1')[0]=='专属短语',page
        option('local',True);assert '减速机' not in key('jsj')[2] and '专属短语' not in key('xabc')[2];option('local',False)
    for reverse,direct,w in [('hymvla', 'hvylma', '回音码'), ('pyjjllbb', 'plyljbjb', '拼音加加'), ('xaif', 'xiaf', '西安'), ('xoif', 'xiof', '西安'), ('oopq', 'opoq', '偶尔'), ('oepq', 'opeq', '偶尔')]:
        assert w in key(reverse)[2],(reverse,w,view())
        option('normal',True)
        assert w in key(direct)[2],(direct,w,view())
        option('normal',False)
    for code,w in [('hxly', '还行'), ('jsjiri', '计算机'), ('buuh', '补上')]:
        assert w not in key(code)[2],(code,w,view())
    for i,tone in enumerate("';/.,",1):
        assert key('ma'+tone)[1]=='ma'+str(i)
    for seq in ('jsj=','bi','rgvn!@7ry'):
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
        assert key('rgry vnit')[2][0]=='智能'
        assert key('rgvn!@7ry1.it1')[0]=='人工智能'
        assert '人工智能' in (test/(name+'.words.txt')).read_text('utf8')
        assert key('vg nh \x01')[0]=='中国你好'
        assert '中国你好' in (test/(name+'.words.txt')).read_text('utf8')
        second=key('nh')[2][1];assert key('nh_\x02')[2][0]==second
        assert key('nh\x02')[2][0]=='你好'
        page=key('jsjjui')[2];assert '减速机' in page,page
        assert key(str(page.index('减速机')+1),clear=False)[0]=='减速机'
        assert '减速机' in (test/(name+'.words.txt')).read_text('utf8')
        option('local',True);assert '减速机' in key('jsjjui')[2]
        assert all(f.name.startswith(name+'.') for f in test.glob('mortis_*.*.txt'))
        print('learning / context / join / pin / isolation PASS')
finally:
    r.RimeDestroySession(sid);r.RimeFinalize()
    os.chdir(here);temp.cleanup()
