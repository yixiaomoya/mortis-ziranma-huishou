import ctypes as c, tempfile, shutil, sys, os
from pathlib import Path
base=Path(__file__).resolve().parent
test=Path(tempfile.mkdtemp(prefix='mortis_ziranma_huishou_')) if not sys.argv[1:] else base/sys.argv[1]
print('cwd',test.name,flush=True)
source=Path(os.getenv('MORTIS_SOURCE',base/'package'))
for name in ('mortis_ziranma_huishou.schema.yaml','mortis_ziranma_huishou_vertical.schema.yaml','mortis_ziranma_huishou.lex','lua/mortis_ziranma_huishou.lua','icons/mortis_mo.ico'):
    (test/name).parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source/name,test/name)
from zipfile import ZipFile
import re
name='mortis_ziranma_huishou'
entries=[name,name+'_vertical']
version=re.search(r"version: '([0-9.]+)'",(source/f'{name}.schema.yaml').read_text('utf8'))[1]
if not os.getenv('MORTIS_SOURCE'):
    with ZipFile(base/f'墨然码-PC-{version}.zip') as z:
        assert z.testzip() is None and '墨然配置.html' in z.namelist()
        for n in z.namelist():assert z.read(n)==(source/n).read_bytes(), n
        z.extractall(test)
if os.getenv('HOST_TEST'):
    (test/'wanxiang.dict.yaml').write_text('---\nname: wanxiang\nversion: "2026"\nsort: by_weight\n...\n计\tji\t500\n算\tsuan\t500\n机\tji\t500\n稷\tji\t500\n祘\tsuan\t500\n稷祘稷\tji suan ji\t10000\n',encoding='utf8')
    for entry in entries:
        (test/f'{entry}.custom.yaml').write_text('patch:\n  translator/dictionary: wanxiang\n  translator/prism: mortis_ziranma_huishou_wanxiang\n',encoding='utf8')
(test/'default.yaml').write_text('config_version: "1"\nschema_list:\n  - schema: mortis_ziranma_huishou\n  - schema: mortis_ziranma_huishou_vertical\nswitcher:\n  hotkeys: [F4]\n  fold_options: false\npunctuator:\n  half_shape:\n    ",": "，"\n    "/": ["、", "/", "／", "÷"]\n',encoding='utf8')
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
r=c.CDLL(str(os.getenv('RIME_DLL',r'C:\Program Files\Rime\weasel-0.18.0\rime.dll')))
S=c.c_char_p;I=c.c_int;V=c.c_void_p
class Traits(c.Structure):_fields_=[('n',I)]+[(k,S) for k in 'abcdef']+[('modules',V),('level',I),('log',S),('p',S),('d',S)]
class Candidate(c.Structure):_fields_=[('text',S),('comment',S),('v',V)]
class Context(c.Structure):_fields_=[('sz',I)]+[(k,I) for k in 'abcd']+[('pre',S)]+[(k,I) for k in 'efghn']+[('cands',c.POINTER(Candidate)),('keys',S),('preview',S),('labels',V)]
class Commit(c.Structure):_fields_=[('sz',I),('text',S)]
t=Traits(c.sizeof(Traits)-4,bytes(test),bytes(test),b'Test',b'test',b'1',b'rime.test',None,2,b'')
r.RimeSetup(c.byref(t));r.RimeInitialize(c.byref(t));r.RimeStartMaintenance(1);r.RimeJoinMaintenanceThread()
compiled_path=next((test/folder/'mortis_ziranma_huishou.schema.yaml' for folder in ('test','build') if (test/folder/'mortis_ziranma_huishou.schema.yaml').is_file()),None)
assert compiled_path is not None, 'No compiled schema in test or build'
compiled=compiled_path.read_text('utf8')
assert 'icons/mortis_mo.ico' in compiled and 'mortis_ink' in compiled
assert 'type: horizontal' in compiled and 'inline_preedit: false' in compiled
vertical=compiled_path.with_name('mortis_ziranma_huishou_vertical.schema.yaml').read_text('utf8')
assert 'type: vertical' in vertical and 'horizontal: false' in vertical and 'candidate_spacing: 8' in vertical
assert (test/'icons/mortis_mo.ico').read_bytes()[:4]==b'\x00\x00\x01\x00'
print('Scheme style and icon PASS',flush=True)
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
        k,m={'`':(92,4),'\x03':(126,0),'\x01':(106,4),'\x02':(59,4),'_':(0xff54,0),'\t':(0xff09,0),'~':(0xff09,1),'\b':(0xff08,0),'\r':(0xff0d,0),'\x1b':(0xff1b,0)}.get(ch,(ord(ch),int(ch.isupper())))
        if uppercase and ch.isupper():k,m=uppercase(ch)
        r.RimeProcessKey(session,k,m);co=Commit(c.sizeof(Commit)-4)
        if r.RimeGetCommit(session,c.byref(co)):
            text+=co.text.decode();r.RimeFreeCommit(c.byref(co))
    pre,w=view(session)
    if not quiet:print(keys,repr(text),pre,w,flush=True)
    return text,pre,w
def switch_layout(vertical):
    r.RimeClearComposition(sid)
    assert r.RimeProcessKey(sid,0xffc1,0)
    label='墨然回首·'+('竖排' if vertical else '横排')
    target=b'mortis_ziranma_huishou'+(b'_vertical' if vertical else b'')
    for _ in range(4):
        menu=view()[1]
        print('F4 layout',menu,flush=True)
        if label in menu:break
        assert r.RimeProcessKey(sid,0xff56,0)
    assert label in menu,menu
    assert r.RimeProcessKey(sid,ord('1')+menu.index(label),0)
    schema=c.create_string_buffer(128)
    assert r.RimeGetCurrentSchema(sid,schema,len(schema)) and schema.value==target,schema.value
    assert not view()[0]
def check_shared_mode():
    normal=b'mortis_ziranma_huishou_normal'
    r.RimeGetOption.restype=c.c_bool
    for key,mask in [('`',0),('`',8),('\\',0),('\\',4|8),('\\',4|1),('\\',4|(1<<30))]:
        r.RimeProcessKey(sid,ord(key),mask)
        assert not r.RimeGetOption(sid,normal),(key,mask)
    r.RimeClearComposition(sid)
    other=V(r.RimeCreateSession());assert other.value
    new=None
    try:
        assert send('nh',session=other)[2][0]=='你好'
        assert send('`')==('','',[])
        assert r.RimeGetOption(sid,normal) and r.RimeGetOption(other,normal), 'existing session'
        pre,page=view(other)
        assert pre=='nh' and page and '你好' not in page,(pre,page)
        new=V(r.RimeCreateSession());assert new.value
        assert all(r.RimeGetOption(s,normal) for s in (sid,other,new)), 'new session'
        assert send('jisrj',session=new)[2][0]=='计算机'
        assert send('`',clear=False,session=other)[2][0]=='你好'
        assert not any(r.RimeGetOption(s,normal) for s in (sid,other,new))
        assert send('jsj',session=new)[2][0]=='计算机'
        # Option changes via the switcher must propagate just like the hotkey.
        r.RimeClearComposition(new)
        assert r.RimeProcessKey(new,0xffc1,0)  # F4
        menu=view(new)[1]
        print('F4',menu,flush=True)
        pos=next(i for i,w in enumerate(menu) if '回首模式' in w or '普通自然码双拼' in w)
        assert r.RimeProcessKey(new,ord('1')+pos,0)
        assert r.RimeGetOption(sid,normal) and '你好' not in view(other)[1]
    finally:
        if new and new.value:r.RimeDestroySession(new)
        r.RimeDestroySession(other)
    assert r.RimeGetOption(sid,normal)
    r.RimeSetOption(sid,normal,0)
    assert send('nh')[2][0]=='你好'
    r.RimeClearComposition(sid)
    print('Shared mode PASS',flush=True)
def counts():
    out={}
    for f in test.glob('mortis_ziranma_huishou.count-*.txt'):
        for line in f.read_text('utf8').splitlines():
            if line.startswith('F '):
                _,key,n,_=line.split()
                out[key]=int(n)
    return out

def option(s,on):r.RimeSetOption(sid,(name+'_'+s).encode(),int(on))
def key(s,**kw):return send(s,quiet=True,**kw)
def tap(i):
    assert r.RimeSelectCandidateOnCurrentPage(sid,i)
    co=Commit(c.sizeof(Commit)-4)
    if r.RimeGetCommit(sid,c.byref(co)):
        text=co.text.decode();r.RimeFreeCommit(c.byref(co));return text
    return ''

def literal_regression():
    option('manual',True)
    for seq,expected in [('jsj','jsj'),('jsjiri','jsjiri'),('jsJiri','jsJiri'),('JsJiri','JsJiri'),('JsJ\b','Js'),
                         ("jsjiri..'","jsjiri..'"),("jsjiri..'\b","jsjiri.."),('b!q','bq'),('jsj!i.r','jsji.r'),
                         ('rgvn!@7fs','rgvnfs'),('rgvn!@7fs1.ig','rgvnfs.ig'),('RGVN@7fs','RGVNfs'),
                         ('rgv!@7fs1+N+','rgvfsN'),('jsj!i.r\b','jsji.'),('jsj!]r[i','jsjri')]:
        for special in ('\r','\x03'):
            result=key(seq+special);assert result==(expected,'',[]),(seq,expected,result)
    for seq,expected in [('jsj','〔jsj〕 · 声母'),('jsjiri','jsj〔iri〕 · 补韵'),('jsj!i.r','〔ji4R〕 s j 锁3字' if os.getenv('CUSTOM_TEST') else 'ji4 〔sr〕 j 锁3字')]:
        key(seq);assert view(raw=True)[0]==expected,(seq,view(raw=True))
    option('normal',True);key('jisrji');assert view(raw=True)[0]=='jisr〔ji〕 · 双拼',view(raw=True)
    assert key('\r',clear=False)==('jisrji','',[])
    assert key('jisrji ')[0]=='计算机'
    option('normal',False);option('manual',False)
    assert key('jsjiri ')[0]=='计算机'
    print('Original preedit / Return and tilde literal commit / undo PASS')

def locked_auto_regression():
    option('manual',False)
    for normal in (False,True):
        option('normal',normal)
        raw=('jisrji' if normal else 'jsjiri')
        for prefix in (raw,raw+"..'"):
            typed=prefix+('abcdefghijklmnopqrstuvwxyz'*10)[:256]
            assert key(typed)[0]==''
            assert view(raw=True)[0]==typed,(normal,view(raw=True)[0])
            assert key('\b\bxy\r',clear=False)==(typed[:-2]+'xy','',[])
            assert key(typed+'\x03')==(typed,'',[])
            assert key(prefix+'n\b')==key(prefix)
        for code in ('jsj!iri','jsj\tiri','jsJiri','JsJiri','jsj!i.r.i\'','b!u/'):
            text,pre,page=key(code)
            assert not text and page and page[0] and '锁' in pre,(code,text,pre,page)
            assert key('n',clear=False)[:2]==(page[0],'n'),code
        for stem in ('jsj!]]i','jsJ))i','jsj\t[i','jsj!i]r]i'):
            text,pre,page=key(stem)
            assert not text and page and page[0] and '〔ji〕' in view(raw=True)[0],(stem,view(raw=True))
            result=key('n',clear=False)
            assert result[:2]==(page[0],'n'),(stem,page,result)
        for seq in ('jsj!]]','jsj!iri]','jsj!iri[','jsj!]]i[','jsJiri]'):
            assert not key(seq+'n')[0],(seq,view(raw=True))
        assert key('jsj!]]i\bn')[0]==''
        assert key('jsj!iri][n')[:2]==('计算机','n')
        assert key('jsj!]]i\r')==('jsji','',[])
        assert key('b!qn')[0]==''
        assert key('rgvn!@7fsign')[0]==''
        assert key('jsj!iri]..\'')[0]==''
        option('manual',True)
        assert key('jsj!irin')[0]=='' and key('jsJirin')[0]=='' and key('jsj!]]in')[0]==''
        option('manual',False)
    option('normal',False)
    page=key('b!u')[2];assert len(page)>=2
    assert key('_n',clear=False)[:2]==(page[1],'n')
    assert key('jsjirin\r')==('jsjirin','',[])
    key('jsj!iri');assert key('!',clear=False)[1]=='jsj'
    assert key('irin\r',clear=False)==('jsjirin','',[])
    print('Locked focused final slot / skipped vowels / unlocked 256+ / tone / manual PASS')

def slot_regression():
    for erase in ('\b','%') if undo_mode else ('\b',):
        for normal in (False,True):
            option('normal',normal)
            for prefix in ('jsj!iri','jsJiri','jisrji' if normal else 'jsjiri'):
                seq=prefix+(']' if '!' not in prefix and 'J' not in prefix else '[')
                before=key(seq[:-1]);key(seq);result=key(erase,clear=False)
                if undo_mode=='1':
                    assert result==before,(seq,before,result)
                else:
                    assert view(raw=True)[0]=='ji 〔s〕 ji 锁3字',(seq,view(raw=True))
                    assert key('r',clear=False)[0]=='' and view(raw=True)[0]=='ji 〔sr〕 ji 锁3字'
                    if '!' in prefix or 'J' in prefix:assert key(']n',clear=False)[:2]==('计算机','n')
                    assert key(seq+erase+'\r')[0]==('jisji' if prefix=='jisrji' else 'jsJii' if prefix=='jsJiri' else 'jsjii')
            if undo_mode:
                from itertools import permutations
                for parts in permutations(('SZ','.','r')):
                    suffix=''.join(parts);seq='jsj!]'+suffix
                    for count in range(1,len(suffix)+1):
                        expected=suffix[:-count]
                        assert key(seq+erase*count+'\r')[0]=='jsj'+expected,(seq,count)
                        if undo_mode=='0':
                            key(seq+erase*count)
                            slot='s'+('r' if 'r' in expected else '')+('4' if '.' in expected else '')+''.join(v for v in expected if v.isupper())
                            assert view(raw=True)[0].startswith('j 〔'+slot+'〕 j'),(seq,count,view(raw=True))
                if undo_mode=='0':
                    for seq,expected in [('jsj!]r.SZ]i[','jsjr.Si'),('jsj!]SZ.r]i[','jsjSZ.i'),('jsj!]S.rZ]i[','jsjS.ri'),('jsj!@7i]SZ.r[','jsjSZ.r'),('jsj!@7i]SZ.r','jsjiSZ.'),('jsj!@7i]r.SZ','jsjir.S')]:
                        assert key(seq+erase+'\r')[0]==expected,(seq,expected)
                    assert key('jsj!]S.rZ]i['+erase*2+'\r')[0]=='jsjS.i'
                    assert key('jsj!]S.rZ]i['+erase*3+'\r')[0]=='jsjSi'
                seq='rgvn!@7fs1.ig['
                if undo_mode=='0':
                    assert key(seq+erase+'\r')[0]=='rgvnfs.g'
                    assert key(seq+erase*2+'\r')[0]=='rgvnfsg'
                    key(seq+erase*2);assert '人工〈〔v〕 ng〉' in view(raw=True)[0],view(raw=True)
                else:assert key(seq+erase)==key(seq[:-1])
        option('normal',False)
        assert key('jsjiri'+erase+'\r')==('jsjir','',[])
        if undo_mode=='1':
            assert key('rgv!@7fs1+n+'+erase*3)==key('rgv!@7fs1')
            assert key('rgvn!@60'+erase)==key('rgvn!@6')
        else:
            assert key('rgvn!@60'+erase)==key('rgvn!')
            assert key('jsj!iri[.['+erase+'\r')[0]=='jsjri.'
            assert key('jsj!iri[.'+erase+'\r')[0]=='jsjiri'
            assert key('jsj!].r'+erase+'\r')[0]=='jsj.'
            assert key('jsj!iri['+erase+'r'+erase+'\r')[0]=='jsjii'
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
    for seq,raw in [('jsj!iri','jsjiri'),('jsJiri','jsJiri'),('rgvn!@7fs','rgvnfs')]:
        key(seq);before=view(raw=True)
        press(down);assert snap()[1]==1,(seq,snap())
        press(up);assert snap()[1]==0
        press(left);assert snap()[0]==len(seq.split('!')[0] if '!' in seq else 'jsj')-1,(seq,snap())
        press(right);assert view(raw=True)==before,(seq,view(raw=True),before)
        press(0xff50);assert snap()[0]==0
        press(0xff57);assert view(raw=True)==before
        press(left);assert key('\r',clear=False)==(raw,'',[])
    key('jsj!ir');press(left);assert key('i',clear=False)[1]=='ji sr ji 锁3字'
    key('jsj!iri');press(left);assert key('[\b',clear=False)[1]=='ji s ji 锁3字'
    key('rgvn!@7fs');press(left);assert key('1',clear=False)[1].startswith('人工')
    for seq in ('b!q',):
        key(seq);before=view(raw=True)
        for code in (up,down):press(code,0,False)
        assert view(raw=True)==before
    other=V(r.RimeCreateSession());assert other.value
    try:
        assert r.RimeSelectSchema(other,entry.encode());key('jsj!iri');key('jsj',session=other)
        press(down,session=other);assert snap(other)[1]==1 and snap()[1]==0
        press(left);assert snap()[0]==2 and snap(other)[1]==1
        assert key('\r',clear=False)[0]=='jsjiri'
    finally:r.RimeDestroySession(other)
    print(entry,'native cursor / empty and modified arrows / lock / segment / sessions PASS',os.getenv('NAV_TEST'))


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
    assert key('jsj!iyu]rvc]imj ')[0]=='计算机'
    assert key('rgvn!@7fpd]shh1.iov]gsb ')[0]=='人工智能'
    option('second_aux',False)
    for normal in (True,False):
        option('normal',normal)
        for seq in ('jsj!YU','jsj!iYU]rVC]iMJ','jsj!:yu:]VC]MJ','jsj!YQ\bU'):
            assert '计算机' in key(seq)[2],(seq,view(raw=True))
        assert '计算机' not in key('jsj!YQ')[2]
        assert key('jsj!:yu:\r')[0]=='jsjyu'
        assert '中国' not in key('zg!s/KA]oKY')[2]  # 中 also has a fourth-tone reading
        assert '中国' in key("zg!s'KA]oKY")[2],view(raw=True)
        option('fuzzy',False);assert '中国' not in view()[1],view(raw=True)
        option('fuzzy',True);assert '中国' in view()[1],view(raw=True)
        assert key('\r',clear=False)[0]=="zgs'KAoKY"
        key('zg!so');assert select('中国')=='中国'
        key('zgnh!@7sKA]oKY');assert select('中国',True)==''
        key('iRE]kNZ',clear=False);assert select('你好',True)=='中国你好'
        key('rgzn!@7fPD]sHH');assert select('人工')==''
        key('.i:ov:]gSB',clear=False);assert select('智能')=='人工智能'
        key('rgzn!@7fs1.iOV]gSB');option('fuzzy',False)
        assert view()[0].startswith('人工') and '智能' not in view()[1],view(raw=True)
        option('fuzzy',True);assert select('智能')=='人工智能'
    option('normal',False);option('fuzzy',False)
    assert r.RimeSelectSchema(sid,b'option_probe') and r.RimeSelectSchema(sid,entry.encode())
    assert state(sid)==(False,False,True,True,False,False,False),state(sid)
    assert '中国' not in key('zg!sKA]oKY')[2]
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
        assert '计算机' in key("jsj!i.YU]r.VC]i'MJ")[2]
        assert '计算机' in key(('jisrji' if normal else 'jsjiri')+"..'MJ")[2]
        assert key("rgvn!@7f;PD]s'HH1i.OV]g;SB ")[0]=='人工智能'
    option('normal',False)
    option('fuzzy',True)
    for seq in ('zgso','zg!so','zgnh!@7so'):
        page=key(seq)[2];assert '中国' in page,(seq,page);print(seq,page)
    option('fuzzy',False)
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
    print('PC / light fuzzy ranking / tone + auxiliary permutations / personal initials PASS')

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
    if not any(os.getenv(k) for k in ('CUSTOM_TEST','HOST_TEST','RULE_TEST','FOLLOW_TEST')):slot_regression()
    if not any(os.getenv(k) for k in ('CUSTOM_TEST','HOST_TEST','RULE_TEST','FOLLOW_TEST')):locked_auto_regression()
    if os.getenv('RULE_TEST'):
        option('manual',True)
        for seq,w in [('zgso','中国'),('jsjiri','计算机'),('jsjuri','计算机'),('jsjrii','计算机'),('jsjri','计算机'),('jsjiiri','计算机')]:
            page=key(seq)[2];found=False
            for _ in range(30):
                cxt=Context(c.sizeof(Context)-4);assert r.RimeGetContext(sid,c.byref(cxt))
                candidates=[(cxt.cands[i].text.decode(),(cxt.cands[i].comment or b'').decode()) for i in range(cxt.n)];r.RimeFreeContext(c.byref(cxt))
                for word,comment in candidates:
                    if word==w:
                        if seq=='jsjiri':assert '纠错' not in comment and '模糊' not in comment
                        else:assert comment.startswith('模糊' if seq=='zgso' else '纠错'),(seq,word,comment)
                        found=True;print(seq,word,comment);break
                if found:break
                nxt=key('=',clear=False)[2]
                if nxt==page:break
                page=nxt
            assert found,(seq,page)
        for seq in ('vn!i]fSB','vn!]fSB','rgvn!@7fs1.i]fSB'):
            assert '智能' in key(seq)[2],(seq,view(raw=True))
        option('fuzzy',False);assert '智能' not in view()[1]
        option('fuzzy',True)
        print(entry,'fuzzy / correction PASS');return
    if os.getenv('CUSTOM_TEST'):
        for code,mask in [(106,5),(65477,8),(65478,0)]:
            key('jsj');r.RimeProcessKey(sid,code,mask);assert view()[0]=='j s j 锁3字',(code,mask,view())
        assert key('jsJiYJ\x03')==('jsJiYJ','',[])
        assert key('jsJiYJ')[1].startswith('jiYJ s j'),key('jsJiYJ')
        assert key('JsJ')==key('jsj!')
        for seq in ('jsj%YJ','jsj%ZS','jsj%iyj','jsj!iYJ]rSZ]iMJ','jsj%]SZ','jsj%]rsz'):
            result=key(seq); assert '计算机' in result[2],(seq,result)
        assert '计算机' not in key('jsj!YU')[2]
        assert key('jsj%iyj')[1].startswith('jiYJ s j')
        assert key('jsj!i]r]imj\r')==('jsjirimj','',[])
        assert key('jsj!i]r]iMJ\r')==('jsjiriMJ','',[])
        assert key('jsj%iyj]rsz]imj1')[0]=='计算机'
        assert key('rgvn%&7fRR]s1.i]g1')[0]=='人工智能'
        print(entry,'custom bindings / aux / second-aux PASS');return
    if os.getenv('HOST_TEST'):
        page=key('jsjiri')[2];assert '稷祘稷' in page,page
        option('local',True);assert '稷祘稷' not in key('jsjiri')[2]
        option('local',False);print(entry,'synthetic native pinyin dictionary PASS');return
    option('manual',True)
    for seq in ('zgso','jsjuri','jsjrii','jsjri','jsjiiri'):
        page=key(seq)[2]
        for _ in range(30):
            cxt=Context(c.sizeof(Context)-4);assert r.RimeGetContext(sid,c.byref(cxt))
            comments=[(cxt.cands[i].comment or b'').decode() for i in range(cxt.n)];r.RimeFreeContext(c.byref(cxt))
            assert all(not v.startswith(('模糊','纠错')) for v in comments),(seq,comments)
            nxt=key('=',clear=False)[2]
            if nxt==page:break
            page=nxt
    option('manual',False)
    for seq,word in [('hxly','还行'),('buuh','补上'),('jsjiri','计算机'),('dbiauu','打不出'),('uvyieh','是这样')]:
        assert not key(seq[:3])[0]
        result=key(seq);assert word in result[2],(seq,result)
        if seq in ('hxly','buuh','jsjiri'):
            assert key(seq+'n\r')==(seq+'n','',[]),seq
            assert key(seq+'{')[0]==word[0] and key(seq+'}')[0]==word[-1]
    for seq,expected in [('jsjiri', 'jsj〔iri〕 · 补韵'),('jsj', '〔jsj〕 · 声母'),('jsj!i.r', 'ji4 〔sr〕 j 锁3字')]:
        key(seq);assert view(raw=True)[0]==expected,(seq,view(raw=True))
    for seq in ['jsj','jsjiri','b!','jsj!iri','jsJiri']:
        assert key(seq+'67890')==key(seq),seq
    for base_key,mask,seq,expected in [(49,1,'b','b!'),(50,1,'rgvn!','rgvn!@'),(91,1,'jsjiri',None)]:
        if expected:want=key(expected)
        key(seq);r.RimeProcessKey(sid,base_key,mask)
        if expected:assert view()==want[1:],(seq,view(),want)
        else:
            commit=Commit(c.sizeof(Commit)-4);assert r.RimeGetCommit(sid,c.byref(commit));assert commit.text.decode()=='计';r.RimeFreeCommit(c.byref(commit))
    for cap in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        assert key('h'+cap)==key('h'+cap.lower()+'!'),cap
    for fn in [lambda x:(ord(x),0),lambda x:(ord(x.lower()),1),lambda x:(ord(x),1)]:
        for seq in ['JsJiri','JSJiri','jsJiri','jSJiri']:
            result=key(seq,uppercase=fn);assert result==key('jsj!iri'),(seq,result)
    assert key('JsJ\b')==key('Js')
    assert key('JsJ\b\b')==key('J')
    assert key('b!u/')==key('b!/u')==key('b\tu/') and '补' in key('b!u/')[2]
    assert '锁1字' in key('b!q')[1],key('b!q')
    assert key('b!q\b')==key('b!')
    assert key('jsj!iri')[1].startswith('ji sr ji')
    assert key('jsj!]r')[1].startswith('j sr j') and '计算机' in key('jsj!)r')[2]
    assert key('jsj!]r[i')==key('jsj!)r(i')
    assert key("jsj!i.r.i'1")[0]=='计算机'
    assert key("jsJiri]..'1")[0]=='计算机'
    assert key("jsjiri..'")[1]=='jsjiri441'
    assert key('jsj=')[2]!=key('jsj')[2]
    assert key('jsjiri]')[1]=='ji sr ji 锁3字',key('jsjiri]')
    assert key('`jisrji]')[1]=='ji sr ji 锁3字',key('jisrji]')
    key('`')
    assert key('rgv!@7fs1+n+')[1].startswith('人工〈v n〉'),key('rgv!@7fs1+n+')
    assert key('rgv!@7fs1+n!')[1]==key('rgv!@7fs1+n+')[1]
    for glyph,other in zip('！＠（）｛｝［］','!@(){}[]'):
        want=key('jsj'+other)
        for code in [0x01000000+ord(glyph)]+([] if glyph in '（）' else [ord(glyph)]):
            key('jsj');r.RimeProcessKey(sid,code,0)
            co=Commit(c.sizeof(Commit)-4);text=''
            if r.RimeGetCommit(sid,c.byref(co)):text=co.text.decode();r.RimeFreeCommit(c.byref(co))
            assert (text,*view())==want,(glyph,code,want,text,view())
    assert key('jsj=-')==key('jsj')
    for seq,w in [('vg','中国'),('nh','你好'),('zrmija','自然码'),('rgvnfsig','人工智能'),('hlke/,','好了')]:
        assert w in key(seq)[2],(seq,key(seq))
    assert key('b!u/\b')==key('b!u')
    assert key('rgvn!@7fs1.ig\x1b')==('','',[])
    assert key('rgvn!fsig@71.1')[0]=='人工智能'
    assert key('rgvnfsig~71.1')[0]=='人工智能'
    assert key('jsj!iri].')[1]=='ji4 sr ji 锁3字'
    for i in range(1,6):
        page=key('jsj')[2];assert len(page)>=i,page
        assert key(str(i),clear=False)[0]==page[i-1],(i,page)
    assert key('rgvn!@7fs1.ig1')[0]=='人工智能'
    assert key('rgvn\t~7fs1.ig1')[0]=='人工智能'
    assert key('RGVN@7fs1.ig1')[0]=='人工智能'
    assert key('rgvn!@7fs1\b')==key('rgvn!@7fs')
    assert key('rgvn!@7fs')==key('rgvn!@60fs')
    for d,n in [('6',1),('7',2),('8',3),('89',2),('80',4),('69',1),('800',4)]:
        result=key('rgvn!@'+d);assert '分段 1–'+str(n) in result[1] and all(len(x)==n for x in result[2]),(d,result)
    key('rgvn!@7fs');assert not tap(0) and view()[0].startswith('人工'),view()
    key('.ig',clear=False);assert tap(0)=='人工智能'
    assert key('`nihk1')[0]=='你好'
    assert key('nihk67890')==key('nihk')
    assert key('jsj!iri1')[0]=='计算机'
    assert key('rfgsving@7'+'1.1')[0]=='人工智能'
    key('`');option('manual',True);assert key('hxlyn')[0]=='';option('manual',False)
    if name.endswith('_pe'):
        page=key('jsj')[2]
        for _ in range(12):
            if '减速机' in page:break
            page=key('=',clear=False)[2]
        assert '减速机' in page and key('xabc1')[0]=='专属短语',page
        option('local',True);assert '减速机' not in key('jsj')[2] and '专属短语' not in key('xabc')[2];option('local',False)
    print(entry,'uppercase / lock / segment / cursor / number / undo / native tap PASS',flush=True)
try:
    if os.getenv('PROBE'):
        for i,k in enumerate(os.environ['PROBE']):send(k,clear=i==0)
        sys.exit(0)
    for entry in entries:verify(entry)
    if not (os.getenv('NAV_TEST') or undo_mode or os.getenv('RULE_TEST') or os.getenv('CUSTOM_TEST') or os.getenv('HOST_TEST')):
        if not name.endswith('_pe'):
            switch_layout(False);check_shared_mode()
        assert not list(test.glob(name+'.count-*.txt'))
        option('private',False);option('normal',False)
        assert key('rgfs vnig')[2][0]=='智能'
        assert key('rgvn!@7fs1.ig1')[0]=='人工智能'
        assert '人工智能' in (test/(name+'.words.txt')).read_text('utf8')
        assert key('vg nh \x01')[0]=='中国你好'
        assert '中国你好' in (test/(name+'.words.txt')).read_text('utf8')
        second=key('nh')[2][1];assert key('nh_\x02')[2][0]==second
        assert key('nh\x02')[2][0]=='你好'
        entry_integration(entries[0]);stream_regression()
        print('learning / context / join / pin PASS')
finally:
    r.RimeDestroySession(sid);r.RimeFinalize()
    if name.endswith('_pe'):os.chdir(here);temp.cleanup()
    else:
        os.chdir(base)
        if len(sys.argv)==1 and test.resolve().parent==Path(tempfile.gettempdir()).resolve() and test.name.startswith('mortis_ziranma_huishou_'):shutil.rmtree(test)
