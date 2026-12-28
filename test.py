import ctypes as c, tempfile, shutil, sys, os
from pathlib import Path
base=Path(__file__).resolve().parent
test=Path(tempfile.mkdtemp(prefix='mortis_ziranma_huishou_')) if not sys.argv[1:] else base/sys.argv[1]
print('cwd',test.name,flush=True)
source=Path(os.getenv('MORTIS_SOURCE',base/'package'))
for name in ('mortis_ziranma_huishou.schema.yaml','mortis_ziranma_huishou_vertical.schema.yaml','mortis_ziranma_huishou.lex','lua/mortis_ziranma_huishou.lua','icons/mortis_mo.ico'):
    (test/name).parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source/name,test/name)
(test/'default.yaml').write_text('config_version: "1"\nschema_list:\n  - schema: mortis_ziranma_huishou\n  - schema: mortis_ziranma_huishou_vertical\nswitcher:\n  hotkeys: [F4]\n  fold_options: false\npunctuator:\n  half_shape:\n    ",": "，"\n    "/": ["、", "/", "／", "÷"]\n',encoding='utf8')
os.chdir(test)
r=c.CDLL(str(os.getenv('RIME_DLL',base/'runtime/dist/lib/rime.dll')))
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
        k,m={'`':(92,4),'!':(106,4),'@':(59,4),'_':(0xff54,0),'\t':(0xff09,0),'~':(0xff09,1),'\b':(0xff08,0),'\r':(0xff0d,0),'\x1b':(0xff1b,0)}.get(ch,(ord(ch),int(ch.isupper())))
        if uppercase and ch.isupper():k,m=uppercase(ch)
        r.RimeProcessKey(session,k,m);co=Commit(c.sizeof(Commit)-4)
        if r.RimeGetCommit(session,c.byref(co)):
            text+=co.text.decode();r.RimeFreeCommit(c.byref(co))
    pre,w=view(session)
    if not quiet:print(keys,repr(text),pre,w,flush=True)
    return text,pre,w
def check_preedit():
    for keys,shown in [('jsj','〔jsj〕 · 声母'),('jsji','jsj〔i〕 · 补韵'),
                       ('jsjiri','jsj〔iri〕 · 补韵'),('jsjiri996','jsjiri〔441〕 · 补调'),
                       ('mrmoja~','  〔mo rj〕 ma 分段 1/3'),('mrmoja~==','  〔mo〕 rj ma 分段 1/3'),
                       ('`nihk','ni〔hk〕 · 双拼')]:
        assert not send(keys,quiet=True)[0]
        actual=view(raw=True)[0]
        assert actual==shown,(keys,shown,actual)
    send('`',quiet=True)
    print('Preedit PASS',flush=True)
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
def check_layouts():
    original=send('mrm',quiet=True)
    switch_layout(True)
    assert send('mrm',quiet=True)==original
    assert send('=',False,True)[2]!=original[2]
    assert send('-',False,True)==original
    check_preedit()
    switch_layout(False)
    assert send('mrm',quiet=True)==original
    print('F4 horizontal / vertical PASS',flush=True)
def check_shared_mode():
    normal=b'mortis_ziranma_huishou_normal'
    r.RimeGetOption.restype=c.c_bool
    for key,mask in [('`',0),('`',8),('\\',0),('\\',4|8),('\\',4|1),('\\',4|(1<<30))]:
        r.RimeProcessKey(sid,ord(key),mask)
        assert not r.RimeGetOption(sid,normal),(key,mask)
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
def find_word(keys,word):
    text,pre,page=send(keys)
    assert not text and pre==keys,(keys,word,text,pre)
    return locate(word)
def locate(word,ordered=False):
    page=view()[1];last=16
    for _ in range(500):
        if ordered:
            for item in page:
                assert len(item)<=last,(word,page,last)
                last=len(item)
        if word in page:return str(page.index(word)+1)
        assert len(page)==5,(word,page)
        nxt=send('=',clear=False,quiet=True)[2]
        assert nxt!=page,(word,page)
        page=nxt
    raise AssertionError(word)
def select_part(word,ordered=True):
    result=send(locate(word,ordered),clear=False)
    assert not result[0],(word,result)
    return result
def finish_part(word,whole):
    result=send(locate(word,True),clear=False)
    assert result==(whole,'',[]),(word,result)
def check_segments():
    private=b'mortis_ziranma_huishou_private'
    r.RimeSetOption(sid,private,1)
    for keys in ('rgvnLfsigL','`rfgsvingL'):
        send(keys)
        assert {'智能','只能','职能'} <= set(select_part('人工')[2])
        _,pre,page=send('.',clear=False)
        assert pre.startswith('人工  vi4 ng') and page[0]=='智能'
        assert not {'只能','职能'}.intersection(page)
        assert send(' ',clear=False)==('人工智能','',[])
        assert send('n',clear=False)[:2]==('','n')
    send('`')
    filtered=send('yjuLimiLQ')
    select_part('一件')
    assert 'ui4' in send('R',clear=False)[1]
    assert send('\b\b',clear=False)==filtered
    assert send('yjuLQRRimi')==send('yjuLimi699')
    assert '一件事' in send('yjuLimi699')[2]
    assert send('yjuLLQR')[1].strip()=='y1 j4 u 分段 1/3'
    assert send('R',clear=False)[1].strip()=='y1 j4 u4 分段 1/3'
    assert send('yjuLimiQLR')[1].strip()=='yi1 jm4 ui 分段 1/3'
    for keys in ('yjuimi','yjuLimi','yjuimi~','`yijmui','yijmuiL'):
        text,pre,page=send(keys)
        if keys.endswith(('~','L')):assert '一件' in page and all(len(w)==2 for w in page)
        else:assert '一件事' in page and all(len(w)==3 for w in page)
        assert not text
        assert select_part('一件')[1]=='一件  ui 分段 3/3'
        assert '事' in send('.',clear=False)[2]
        assert send('\b\b',clear=False)[1].strip()=='yi jm ui 分段 1/3'
        if not keys.endswith(('~','L')):send('\b',clear=False)
        initial=select_part('一')
        assert initial[1]=='一  jm ui 分段 2/3' and {'件事','监视','见识'}<=set(initial[2])
        first=send('R',clear=False)
        assert 'jm4 ui ' in first[1] and '监视' not in first[2]
        both=send('.',clear=False)
        assert 'jm4 ui4 ' in both[1] and '件事' in both[2] and '见识' not in both[2]
        assert send('9',clear=False)==both
        for expected in (first,initial):assert send('\b',clear=False)==expected
        assert send('99',clear=False)==both
        finish_part('件事','一件事')
    assert send('nihkmaL')[2][0]=='你好'
    assert select_part('你好')[1].startswith('你好  ma')
    assert send('T',clear=False)[1].startswith('你好  ma5')
    assert send('yijmuL')[2][1]=='一件'
    assert select_part('一件')[1].startswith('一件  u ')
    assert 'u4 ' in send('R',clear=False)[1]
    assert send('`')==('','',[])
    r.RimeSetOption(sid,private,0)
    print('Segments and tones PASS',flush=True)
def counts():
    out={}
    for f in test.glob('mortis_ziranma_huishou.count-*.txt'):
        for line in f.read_text('utf8').splitlines():
            if line.startswith('F '):
                _,key,n,_=line.split()
                out[key]=int(n)
    return out
def check_rare_context(context,private):
    # Establish a real frequency preference contrary to the continuation.
    assert send(find_word('huvb','挥手'),clear=False)==('挥手','',[])
    original=send('huvb')[2]
    assert original[:2]==['挥手','回首'],original
    def after_moran():
        assert send(find_word('mroj','蓦然'),clear=False)==('蓦然','',[])
        return send('huvb',clear=False)[2]
    ranked=['回首','挥手']+original[2:]
    assert after_moran()==ranked
    assert send('\x1bhuvb',clear=False)[2]==original
    for opt,off in ((context,0),(private,1)):
        r.RimeClearComposition(sid)
        r.RimeSetOption(sid,opt,off)
        assert after_moran()==original
        r.RimeSetOption(sid,opt,1-off)
    assert send('huvb@')[2][0]=='挥手'
    assert after_moran()[0]=='挥手'
    send('@',clear=False)  # unpin
    assert after_moran()==ranked
    assert send(' ',clear=False)==('回首','',[])
    print('Rare context PASS',flush=True)
def check_learned_segment(words_file,private):
    # 墨然码 was just learned. Its prefix is a segment, not a new word.
    before=counts(),words_file.read_bytes()
    assert '墨然' not in send('mroj')[2]
    r.RimeSetOption(sid,private,1)
    assert '墨然' not in send('mrhuojvb~')[2]
    r.RimeSetOption(sid,private,0)
    _,pre,filtered=send('mrhuojvb~Q')  # mo1 excludes 墨 (mo4)
    assert 'mo1 ' in pre and filtered and '墨然' not in filtered
    for keys in ('`morjhvubL','`mrhuojvb~'):
        menu=send(keys)
        assert menu[2][0]=='墨然' and menu[2].count('墨然')==1,menu
        assert select_part('墨然')[1]=='墨然  hv ub 分段 3/4'
        assert send('\b',clear=False)==menu
    assert (counts(),words_file.read_bytes())==before
    select_part('墨然')
    finish_part('回首','墨然回首')
    rows=words_file.read_text('utf8').splitlines()
    assert 'W morjhvub 4223 墨然回首' in rows,rows
    assert not any(row.endswith(' 墨然') for row in rows)
    assert counts()['morjhvub4223墨然回首']==1 and 'morj42墨然' not in counts()
    assert send('mrhuojvb')[2][0]=='墨然回首'
    switch_layout(True)
    assert send('mrm')[2][0]=='墨然码' and send('mrhuojvb')[2][0]=='墨然回首'
    old=counts()['morjhvub4223墨然回首']
    assert send('mrhuojvb ')[0]=='墨然回首'
    switch_layout(False)
    assert send('mrhuojvb')[2][0]=='墨然回首' and counts()['morjhvub4223墨然回首']==old+1
    assert not list(test.glob('mortis_ziranma_huishou_vertical.*txt'))
    print('F4 shared learning PASS',flush=True)
    print('Learned segment PASS',flush=True)
try:
    schema=c.create_string_buffer(128)
    assert r.RimeGetCurrentSchema(sid,schema,len(schema)) and schema.value==b'mortis_ziranma_huishou'
    if os.getenv('PROBE'):
        for i,key in enumerate(os.environ['PROBE']):send(key,clear=i==0)
        sys.exit(0)
    if len(sys.argv)==1:
        check_layouts()
        check_preedit()
        check_shared_mode()
        check_segments()
        for k,n in zip(('h','hx','hxl','hxly','jsjir','jsjiri'),(1,2,3,2,3,3)):
            text,pre,options=send(k)
            assert not text and pre==k and len(options[0])==n,(k,options)
        for k in ('jsjir','jsjiri','jsjiri996','zrmij','vgrso','jsjkx','vggid','vgrmyh','rgvnfs'):
            text,pre,options=send(k)
            assert not text and pre==('jsjiri441' if k=='jsjiri996' else k) and options,(k,options)
            if k.startswith('jsjir'): assert options[0]=='计算机'
            while options:
                assert all(len(w) not in (5,6) for w in options),(k,options)
                if len(options)<5: break
                next_page=send('=',clear=False,quiet=True)[2]
                if next_page==options: break
                options=next_page
        assert send('rgvnfs')[2][0]=='人工智能'
        assert send('vhrmghg')[2][0]=='中华人民共和国'
        for k,w in [('hx','还行'),('hxl','还行'),('hxly','还行'),('bu','补上'),('buu','补上'),('buuh','补上')]:
            text,pre,options=send(k)
            assert not text and pre==k and w in options,(k,options)
        first=send('hx')[2]
        assert first[0]=='还行' and send('bu')[2][1]=='补上'
        assert send('hx-')==('', 'hx', first)
        text,pre,second=send('hx=')
        assert not text and pre=='hx' and second and first!=second
        assert send('-',clear=False)==('', 'hx', first)
        for k,w in [('hx[','还'),('hx]','行'),('hx_[',first[1][0]),('hx_]',first[1][-1]),('hx=]',second[0][-1]),('jsj[','计'),('jsj]','机')]:
            assert send(k)==(w,'',[]),k
        assert not list(test.glob('*.count-*.txt'))
        for ch in '-=[]':
            assert not r.RimeProcessKey(sid,ord(ch),0),ch
        for k,w in [('hxly','还行'),('buuh','补上'),('hxly77','还行'),('buuh89','补上')]:
            assert send(k)[2][0]==w
        assert send('hxlyn')[:2]==('还行','n')
        assert send('buuhn')[:2]==('补上','n')
        assert send('hxly buuh ')[0]=='还行补上'
        assert send('jsji')[2][0]=='计算机'
        assert send('jsji8')[2][0]=='窘急'
        for k,w in [('hlke','好了'),('hlke80','好了'),('hkle','海客'),('xlye','行了'),
                    ('qlue','去了'),('ulve','睡了'),('wlje','完了'),('ylbe','有了'),
                    ('hdke','好的'),('uiui','数尺'),('rgvnfsig','人工智能')]:
            text,pre,options=send(k)
            assert not text and options[0]==w,(k,options)
        assert send('hlked')[:2]==('好了','d')
        # Even learned direct hits must not outrank R words or R combinations.
        for k,w in [('hlke','海客'),('vsgo','中国')]:
            first=send(k)[2][0]
            assert first!=w
            for _ in range(3):
                assert send(find_word(k,w),clear=False)[0]==w
                assert send(k)[2][0]==first
        assert send('hlke=_@')[2][0]=='海客'
        assert send('hlke@')[2][0]=='好了'
        assert send('jsji/')[1]=='jsji3'
        # A tone locks the shortest reading, even with a longer word highlighted.
        assert send('jsji_/')==send('jsji/')
        original=send('xn')
        assert len(original[2][0])==2
        single=send("xn'")
        assert single[:2]==('','xn1') and '新' in single[2] and '心' in single[2]
        assert send('.',clear=False)==single
        assert send('\b',clear=False)==original
        assert send('xn6')==single
        hk=send('hk')
        third=send('hk/')
        assert third[:2]==('','hk3') and third[2][0]=='好'
        assert send('\b',clear=False)==hk
        assert send('hk\\')[1]!='hk3'
        assert send('hk8')==send('hk//')==third
        assert send('hk/ ')==('好','',[])
        assert send('hlke/,')==send('hlke80')
        # Shift+uppercase, uppercase alone and Shift+lowercase must agree.
        for new,old in [('jsjiriRRQ',"jsjiri..'"),('hxlyW;','hxly77'),('hlkeET','hlke/,'),
                        ('hkEE','hk/'),('hkE\b','hk'),('dbiL','dbi\t'),('dbiL\b','dbi'),
                        ('dbiLauuERQ','dbi\tauu896'),('dbiLauu\t','dbi\tauu\t'),
                        ('dbi\tauuL2L','dbi\tauu\t2\t')]:
            expected=send(old,quiet=True)
            for mode in (None,lambda ch:(ord(ch),0),lambda ch:(ord(ch.lower()),1)):
                actual=send(new,quiet=True,uppercase=mode)
                assert actual==expected,(new,old,actual,expected)
        for ch in 'qwertl':assert send('h'+ch,quiet=True)[:2]==('','h'+ch)
        assert send('hlkeET ')==('好了','',[])
        assert send('nhmika//,')==send('nhmika880')
        assert send('/')[2][0]=='、'
        for k,display,w in [("h'",'h1','花'),('bu/','bu3','补'),("hxl;",'hxl2','还行'),
                            ("vgs'",'vgs1','中国'),('jsjir.','jsjir4','计算机'),
                            ("jsjir..'",'jsjir441','计算机'),("zrmij.;/",'zrmij423','自然码')]:
            text,pre,options=send(k)
            assert not text and pre==display and w in options,(k,pre,options)
            while options:
                assert all(len(x)==len(w) for x in options),(k,options)
                if len(options)<5: break
                page=send('=',clear=False,quiet=True)[2]
                if page==options: break
                options=page
        assert send("jsjir..'/")==send('jsjir996')
        assert send("jsjir..'n")[:2]==('计算机','n')
        for k,display,w in [("hxly;;",'hxly22','还行'),('buuh/.','buuh34','补上'),
                            ("jsjiri..'",'jsjiri441','计算机'),("zrmija.;/",'zrmija423','自然码'),
                            ('wmof/,','wmof35','我们'),('nhmika//,','nhmika335','你好吗'),
                            ("uuii/'",'uuii31','史诗'),("vsgo6;",'vsgo12','中国')]:
            text,pre,options=send(k)
            assert not text and pre==display and options[0]==w,(k,pre,options)
            lengths=list(map(len,options))
            assert lengths==sorted(lengths,reverse=True) and lengths[0]==len(w)
            assert send('.,',clear=False,quiet=True)==(text,pre,options)
        assert send("ma____'")[1]=='ma1'
        r.RimeProcessKey(sid,39,1<<30)  # releasing the first quote is not another tap
        assert send("'",clear=False)[1]=='ma1'
        assert send('\b',clear=False)[1]=='ma'
        assert send(';',clear=False)[1]=='ma2'
        assert send("vgso''")[1]=='vgso11'
        assert send("vgso';")==send('vgso67')
        assert send('hxly;;')==send('hxly77')
        assert send('hxly;;n')[:2]==('还行','n')
        assert send('gl/ ')[0]=='改'
        r.RimeClearComposition(sid)
        assert not r.RimeProcessKey(sid,ord(';'),0)  # no semicolon mapping in the test preset
        assert send(',')[0]=='，'
    for k,w in [('ai','爱'),('an','安'),('ou','欧'),('er','儿'),('vg','中国'),('vgs','中国'),('vgso','中国'),('jsj','计算机'),('jsjiri','计算机'),('zrm','自然码'),('rgvn','人工智能'),('urf','输入法'),('vgn','赵姑娘'),('vgr','中国人'),('nhm','你好吗'),('wmd','我们的'),('bjdx','北京大学'),('urfuua','输入法'),('vgrsof','中国人'),('nhmika','你好吗'),('zrmija','自然码')]:
        text,pre,cands=send(k)
        assert not text and pre==k and w in cands,(k,w)
    assert send('vgN')[:2]==('中国','n')
    assert send('vgson')[:2]==('中国','n')
    assert send('jsjirin')[:2]==('计算机','n')
    # 计算机病毒 and 中国人口学会 should not delay a completed three-character word.
    assert send('jsjirib')[:2]==('计算机','b')
    assert send('vgrsofk')[:2]==('中国人','k')
    assert send('vsg')[0]==''
    assert send('vsgor')[:2]==(send('vsgo')[2][0],'r')
    manual=b'mortis_ziranma_huishou_manual'
    r.RimeSetOption(sid,manual,1)
    for k,w in [('vsgo','中国'),('zirjma','自然码'),('jisrji','计算机'),('jisrjike','计算机课'),('vsgorf','中国人')]:
        find_word(k,w)
    r.RimeSetOption(sid,manual,0)
    assert send('jsjiri996n')[:2]==('计算机','n')
    assert send('zrmija978n')[:2]==('自然码','n')
    assert '奥迪车' in send('adioie')[2]
    text,pre,options=send('vga')
    assert not text and pre=='vga' and any(w.startswith('中国') and len(w)==3 for w in options)
    choice=next(w for w in options if w.startswith('中国') and len(w)==3)
    assert send(str(options.index(choice)+1),clear=False)[0]==choice
    assert choice in send('vga')[2]
    assert choice in (test/'mortis_ziranma_huishou.words.txt').read_text('utf8')
    if os.getenv('CHECK_TRIPLES'):
        triples=set()
        with (test/'mortis_ziranma_huishou.lex').open(encoding='utf8') as src:
            for line in src:
                if line.startswith('!'):continue
                path,kind,d,tone,weight,w=line.split()
                if kind=='R' and len(tone)==3:
                    assert path==d[::2]+d[1::2]
                    triples.add(path[:3])
        for k in sorted(triples):
            text,pre,options=send(k,quiet=True)
            assert not text and pre==k and len(options[0])==3,(k,text,pre,options)
        print('Three-initial codes checked:',len(triples),flush=True)
    if len(sys.argv)==1:
        assert send('uuii')[2][0]=='实施'
        for i in range(2):
            assert send('uuii86 ')[0]=='史诗'
            assert send('uuii')[2][0]=='史诗';send('uu');send('uui')
            assert send('uiui')[2][0]=='数尺'
        assert send('vg nh !')[0]=='中国你好'
        send('nh_@');assert send('nh')[2][0]!='你好';send('nh@');assert send('nh')[2][0]=='你好'
    assert send('vgnh')[2][0]=='中国你好'
    assert send('uuii')[2][0]=='史诗'
    assert send('uuii86n')[:2]==('史诗','n')
    if len(sys.argv)==1:
        # Ordinary Ziranma accepts a missing final only on the last syllable.
        r.RimeGetOption.restype=c.c_bool
        normal=b'mortis_ziranma_huishou_normal'
        r.RimeClearComposition(sid)
        assert not r.RimeGetOption(sid,normal)
        assert send('`')==('','',[])
        assert r.RimeGetOption(sid,normal)
        text,pre,options=send('nh')
        assert not text and pre=='nh' and '你好' not in options and all(len(w)==1 for w in options)
        text,pre,options=send('n')
        assert not text and pre=='n' and options and all(len(w)==1 for w in options)
        partial=send('ih',clear=False)
        assert partial[:2]==('','nih') and partial[2][0]=='你好' and all(len(w)==2 for w in partial[2])
        assert send('k',clear=False)[2][0]=='你好'
        assert send('\b',clear=False)==partial
        assert send('nih8')==partial
        assert send('jisrj')[2][0]=='计算机'
        assert send('rfgsvin')[2][0]=='人工智能'
        assert send('nihkma')[2][0]=='你好吗'
        assert send('jisrji')[2][0]=='计算机'
        assert send('rfgsving')[2][0]=='人工智能'
        assert send('hlke')[2][0]=='海客'
        assert send('hkle')[2][0]=='好了'
        assert send('aaerbaniya')[2][0]=='阿尔巴尼亚'  # 5-character direct words still work
        # Tones narrow a full code, and the old letter-by-letter auto-commit is off.
        assert send('nihk88')[:2]==('','nihk33') and send('nihk88')[2][0]=='你好'
        assert send('nihkE/')==send('nihk88')
        assert send('nihkL')==send('nihk\t')
        assert send('nihkLL')==send('nihk')
        text,pre,options=send('nihk')
        assert not text and options[0]=='你好'
        text,pre,options=send('m',clear=False)
        assert text=='' and pre=='nihkm' and options[0]=='你好吗'
        text,pre,options=send('a',clear=False)
        assert text=='' and pre=='nihkma' and options[0]=='你好吗'
        r.RimeClearComposition(sid)
        # Switching with a live composition re-renders the same input in the other mode.
        assert send('nihk')[2][0]=='你好'
        text,pre,options=send('`',clear=False)
        assert not r.RimeGetOption(sid,normal) and text=='' and pre=='nihk' and '你好' in options
        text,pre,options=send('`',clear=False)
        assert r.RimeGetOption(sid,normal) and not text and pre=='nihk' and options[0]=='你好'
        # Confirming in normal mode still feeds the shared usage counts.
        before=counts()
        assert send('nihk ')[0]=='你好'
        after=counts()
        key='nihk33你好'
        assert after.get(key,0)==before.get(key,0)+1,(before.get(key),after.get(key))
        assert send('nih ')==('你好','',[])
        assert counts()[key]==after[key]+1
        # A composed phrase selected in normal mode is stored as a user word and
        # can then be found through its shouhui shorthand after switching back.
        words_file=test/'mortis_ziranma_huishou.words.txt'
        assert not any(line.startswith('W nihkaa ') for line in words_file.read_text('utf8').splitlines())
        choice=find_word('nihkaa','你好啊')
        assert send(choice,clear=False)[0]=='你好啊'
        rows=words_file.read_text('utf8').splitlines()
        assert any(line.startswith('W nihkaa ') and line.endswith(' 你好啊') for line in rows),rows
        assert '你好啊' in send('nihka')[2]
        assert not any(line.startswith('A ') for line in rows),rows
        assert send('`')==('','',[])
        assert not r.RimeGetOption(sid,normal)
        assert '你好啊' in send('nha')[2]
        assert send('hx')[2][0]=='还行'
        # Test both menu presentation and the actual submitted candidate.
        context=b'mortis_ziranma_huishou_context'
        private=b'mortis_ziranma_huishou_private'
        assert r.RimeGetOption(sid,context)
        original=send('vnig')[2]
        assert original[:3]==['只能','职能','智能']
        second=send('=',clear=False)[2]
        short=send('vn')[2]
        assert send('rgfs vn')==('人工','vn',short)
        ranked=['智能','只能','职能']+original[3:]
        assert send('ig',clear=False)==('','vnig',ranked)
        assert send('=',clear=False)[2]==second
        assert send('-',clear=False)[2]==ranked
        assert send(']',clear=False)[0]=='能'
        assert send('vnig')[2]==original
        for opt,off in ((context,0),(private,1)):
            r.RimeClearComposition(sid)
            assert send('rgfs ')[0]=='人工'
            r.RimeSetOption(sid,opt,off)
            assert send('vnig')[2]==original
            assert send('rgfs vnig')[2]==original
            r.RimeSetOption(sid,opt,1-off)
            assert send('vnig')[2]==original
        for boundary in (',','v\x1b','v\b','``'):
            assert send('rgfs '+boundary+'vnig')[2]==original
        assert send('rgfs vnig2')[0]=='人工只能'
        assert send('vnig@')[2][0]=='只能'
        assert send('rgfs vnig')[2][0]=='只能'
        assert send('@',clear=False)[2][0]=='只能'
        assert send('`rfgs ving')[2][0]=='智能'
        assert send(' ',clear=False)[0]=='智能'
        assert send('`rgfs vnig ')[0]=='人工智能'
        assert send('rgfs vnign')[:2]==('人工智能','n')
        # No prebuilt answers; exercise both beam search and literal selection.
        with (test/'mortis_ziranma_huishou.lex').open(encoding='utf8') as src:
            assert not any(row.endswith((' 打不出\n',' 是这样\n',' 墨然码\n')) for row in src)
        for code,word in [('dbiauu','打不出'),('uvyieh','是这样'),('dbiauu896','打不出'),('uvyieh999','是这样')]:
            text,pre,page=send(code)
            assert not text and page[0]==word,(code,text,pre,page)
        assert send('`dabuiu')[2][0]=='打不出'
        assert send('uiveyh')[2][0]=='是这样'
        assert send('`')==('','',[])
        def history():return counts(),words_file.read_bytes()
        before=history()
        # Locked initials: complete matches, shorter words, then characters.
        locked=send('mrm\t')
        assert all(len(w)==3 for w in locked[2])
        assert '每日' in send('=',clear=False)[2]
        assert send('-',clear=False)==locked
        assert '分段 3/3' in send('= ',clear=False)[1]
        assert '分段 1/3' in send('\b',clear=False)[1]
        assert send('\b',clear=False)==locked
        send('o',clear=False)
        assert '分段 2/3' in select_part('墨')[1]
        assert send('\x1b',clear=False)==('','',[])
        send('mrmLoja');locate('默然码',True)
        send('mrmLojaRWE')
        assert select_part('墨')[1].startswith('墨  rj2 ma3')
        assert select_part('然')[1].startswith('墨然  ma3')
        assert send('\x1b',clear=False)==('','',[])
        assert history()==before
        # Neither canceling nor confirming in private mode teaches a prefix.
        assert '墨然' not in send('mrhuojvb~')[2]
        r.RimeSetOption(sid,private,1)
        send('mrmoja~');select_part('墨');select_part('然');finish_part('码','墨然码')
        r.RimeSetOption(sid,private,0)
        assert history()==before and '墨然' not in send('mrhuojvb~')[2]
        send('mrm\toja');select_part('墨');select_part('然')
        assert send('\b',clear=False)[1].startswith('墨  rj')
        select_part('然')
        assert history()==before
        finish_part('码','墨然码')
        assert 'W morjma 423 墨然码' in words_file.read_text('utf8')
        assert counts()['morjma423墨然码']==1
        assert send('mrm')[2][0]=='墨然码'
        assert send('`morjma')[2][0]=='墨然码'
        assert send('`')==('','',[])
        check_rare_context(context,private)
        check_learned_segment(words_file,private)
        before=history()
        assert '锁3字' in send('dbi\tauu')[1]
        send('\t',clear=False);select_part('打');select_part('不')
        assert send('\b',clear=False)[1].startswith('打  bu')
        assert send('\x1b',clear=False)==('','',[])
        assert history()==before
        send('dbiauu~');select_part('打')
        assert history()==before
        finish_part('不出','打不出')
        assert counts()['dabuiu341打不出']==1
        assert send('dbi')[2][0]=='打不出'
        assert send('uvyieh ')==('是这样','',[])
        assert send('uvy')[2][0]=='是这样'
        assert 'W uiveyh 444 是这样' in words_file.read_text('utf8')
        before=history()
        r.RimeClearComposition(sid);r.RimeSetOption(sid,private,1)
        send('`dabuiu\t');select_part('打');finish_part('不出','打不出')
        assert history()==before
        r.RimeSetOption(sid,private,0)
        # Select a character beyond the first page, then retry the whole word.
        page=send('dabuiu\t==')[2];assert page and '大' not in page
        novel=page[0]+'布初'
        send('1',clear=False);select_part('布')
        assert history()==before
        finish_part('初',novel)
        # The first use ties another learned word. A second confirmation
        # must win by frequency, not by the text tie-breaker.
        page=send('dabuiu')[2]
        assert novel in page and '打不出' in page
        assert send(str(page.index(novel)+1),clear=False)[0]==novel
        assert sum(v for k,v in counts().items() if k.endswith(novel))==2
        assert send('dabuiu')[2][0]==novel
        assert any(line.endswith(' '+novel) for line in words_file.read_text('utf8').splitlines())
        # Normal mode: select a character on a mixed page without pressing Tab.
        before=history()
        full=send('nihk')
        assert full[2][0]=='你好' and full[2][4]=='你'
        assert send('5',clear=False)[1]=='你  hk 分段 2/2'
        assert send('\r',clear=False)==('你好','',[])
        send('morjma');select_part('墨');select_part('然')
        finish_part('码','墨然码')
        before=history()
        # Paging and undo preserve an incomplete last syllable. Only the
        # confirmed word is learned, under the full code of the chosen reading.
        first=send('nih')
        assert first[2][0]=='你好'
        assert send('=',clear=False)[1]=='nih'
        assert send('-',clear=False)==first
        assert select_part('你')[1]=='你  h 分段 2/2'
        assert '分段 1/2' in send('\b',clear=False)[1]
        assert send('\b',clear=False)==first
        text,pre,chars=select_part('泥')
        assert not text and pre=='泥  h 分段 2/2'
        assert history()==before
        assert send(str(chars.index('和')+1),clear=False)==('泥和','',[])
        assert 'W nihe 22 泥和' in words_file.read_text('utf8').splitlines()
        assert counts()['nihe22泥和']==1 and '泥和' in send('nihe')[2]
        before=history()
        send('yijmuiL');select_part('一');send('RR',clear=False)
        assert history()==before
        finish_part('件事','一件事')
        assert counts()['yijmui144一件事']==1
        assert 'W yijmui 144 一件事' in words_file.read_text('utf8').splitlines()
        assert send('`')==('','',[])
        assert send('hxl\tyn')[0]==''  # explicit lock bypasses normal hxly+n top-out
        assert send('\x1b',clear=False)==('','',[])
        assert send('hxlyn')[:2]==('还行','n')
    for suffix in ('count-v.txt','pins.txt','words.txt'):
        assert (test/('mortis_ziranma_huishou.'+suffix)).is_file()
    print('PASS')
finally:r.RimeDestroySession(sid);r.RimeFinalize()
