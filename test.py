"""Run actual librime sessions without loading personal data."""
import ctypes as c
from itertools import permutations
import os, sys, tempfile
from pathlib import Path
from zipfile import ZipFile
from build import archive, name, package, files, runtime, version

tmp = tempfile.TemporaryDirectory(prefix='quanfu_pc_')
test = Path(tmp.name)
with ZipFile(archive) as z:
    assert z.testzip() is None and sorted(z.namelist())==sorted(files)
    for f in files:
        assert z.read(f)==(package/f).read_bytes()
    for f in runtime:
        src=Path(sys.argv[1]) if len(sys.argv)>1 else package
        data=(src/f).read_bytes()
        assert data==z.read(f),f
        (test/f).parent.mkdir(exist_ok=True)
        (test/f).write_bytes(data)
(test/'default.yaml').write_text('config_version: "1"\nschema_list:\n  - schema: mortis_quanfu\n  - schema: mortis_quanfu_vertical\nswitcher:\n  hotkeys: [F4]\npunctuator:\n  half_shape:\n    ",": "，"\n    ".": "。"\n',encoding='utf8')
(test/(name+'.learn.txt')).write_text('jsj 军事家\n',encoding='utf8')
old=Path.cwd()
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

def send(keys,clear=True):
    if clear:r.RimeClearComposition(sid)
    text=''
    for ch in keys:
        k,m={'\t':(0xff09,0),'~':(0xff09,1),'\b':(0xff08,0),'\x1b':(0xff1b,0),'`':(92,4),'@':(59,4),'!':(106,4),'_':(0xff54,0)}.get(ch,(ord(ch),int(ch.isupper())))
        if ch=='^':assert r.RimeSelectCandidateOnCurrentPage(sid,0)
        else:r.RimeProcessKey(sid,k,m)
        co=Commit(c.sizeof(Commit)-4)
        if r.RimeGetCommit(sid,c.byref(co)):
            text+=co.text.decode(); r.RimeFreeCommit(c.byref(co))
    ctx=Context(c.sizeof(Context)-4);words=[];pre=''
    if r.RimeGetContext(sid,c.byref(ctx)):
        pre=(ctx.pre or b'').decode()
        words=[ctx.cands[i].text.decode() for i in range(ctx.n)]
        r.RimeFreeContext(c.byref(ctx))
    return text,pre,words

def check():
    assert r.RimeSelectSchema(sid,name.encode())
    private=(name+'_private').encode()
    r.RimeSetOption(sid,private,1)
    assert not r.RimeProcessKey(sid,0xff09,0)
    assert send('.')[0]=='。' and send(',')[0]=='，'
    for code,word in [('qfm','全复码'),('qfm\tuan','全复码'),('qfm\tuan\tu\ta','全复码'),
                      ('jsj','计算机'),('jsj\ti\tuan\ti','计算机'),
                      ('dl\tu\ti','独立'),('dl\tui\ti','对立'),('zg\tong\tuo','中国'),('zg\thong\tuo','中国'),
                      ('xa\ti\tan','西安'),('ne\tv\ter','女儿'),('hx\tai\ting','还行'),('bs\tu\tang','补上'),
                      ('rgzn\ten\tong\ti\teng','人工智能'),('nhm\ti\tao\ta880','你好吗')]:
        v=send(code);print(repr(code),v,flush=True)
        assert not v[0] and word in v[2],(code,v)
        assert send(code+str(v[2].index(word)+1))[0]==word
    assert '对立' not in send('dl\tu\t')[2] and '独立' not in send('dl\tui\t')[2]
    assert send('dl\tu\t\b')==send('dl\tu')
    assert send('dl\t\tu')==send('dl\tu')
    assert send('dl\tu\ti\t')==send('dl\tu\ti')
    assert send('dl|u')!=send('dl\tu') and send('dlLu')!=send('dl\tu')
    for d,sym in zip('67890',"';/.,"):
        v=send('m\ta'+d)
        assert v==send('m\ta'+sym) and v[2] and '〔'+str('67890'.index(d)+1)+'〕' in v[1],(d,v,send('m\ta'+sym))
    key='jsj\ti\tuan\ti'
    assert send(key+'996')==send(key+"..'")==send(key+"9.'")
    assert send(key+"..' ")[0]=='计算机'
    assert send(key+'996\b')==send(key+'99')
    assert send(key+'[')[0]=='计' and send(key+']')[0]=='机'
    assert send('m\ta=-')==send('m\ta') and send('m\ta=')!=send('m\ta')
    assert send('ma\x1b')==('','',[])
    page=send('m\ta')[2];assert len(page)==5
    for i,word in enumerate(page,1):assert send('m\ta'+str(i))[0]==word
    assert send('jsj')[2][0]=='军事家'
    assert (test/(name+'.learn.txt')).read_text('utf8')=='jsj 军事家\n'
    r.RimeSetOption(sid,private,0)
    assert send('m\ta2')[0]==page[1]
    assert send('m\ta')[2][0]==page[1]
    assert (test/(name+'.learn.txt')).read_text('utf8').strip().endswith(' '+page[1])
    print('PASS',version,'Tab only, direct/return, both tone rows, paging, privacy, learning')
def return_finals():
    prefix='adla\tan\te\ti'
    for seq in [prefix+'\tan','adla\tn\te\ti\tn']:
        for end in range(5,len(seq)+1):
            raw=seq[:end]
            text,pre,words=send(raw)
            assert not text and words and '补韵 '+str(raw.count('\t'))+'/4' in pre,(raw,pre,words)
        assert send(seq+' ')==('安德里安','',[])
    assert send('adla')[2][0]=='阿德里安'
    def select(code,word):
        for _ in range(12):
            words=send(code)[2]
            if word in words:return code+str(words.index(word)+1)
            code+='='
        raise AssertionError((code,word))
    first=select('adla~an','安')
    assert send(first)[1].startswith('安dla')
    remaining=first+'e\ti\tan'
    assert send(remaining)[1].startswith('安dla│e│i│〔an〕')
    after_de=select(remaining,'德')
    assert send(select(after_de,'里安'))==('安德里安','',[])
    assert send(first+'e\b')==send(first)
    for seq in [prefix+'1','adla~an\te\ti1','adla~\tn\te\ti1']:
        assert send(seq)[1].startswith('安德里'),send(seq)
        assert send(seq+'an')[1].startswith('安德里a│〔an〕')
        assert send(seq+'an6 ')==('安德里安','',[]),send(seq+'an6')
        assert send(seq+'\tn\' ')==('安德里安','',[])
        assert send(seq+'an6\b')==send(seq+'an')
        assert send(seq+'an\b\b')==send(seq)
        assert send(seq+'an\x1b')==('','',[])
    s='adla~an\te\ti\tan'
    for i in range(6,len(s)+1):
        assert send(s[:i]+'\b')==send(s[:i-1]),s[:i]
    assert send(s+'1\b')==send(s)
    assert send(s+'~')==send('adla')
    assert send('adla~an\t\t')==send('adla~an\t')
    assert send('adla~an\te\ti1n6\b\b\b')==send('adla~an\te\ti')
    assert send('dl~u\ti')!=send('dl~ui\ti')
    assert send('rgzn~en\tong1i\teng91')==('人工智能','',[])
    assert send('rgzn~en\tong1\ti\teng91')==('人工智能','',[])
    print('adla: progress, zero initials, partial selections, tones and undo PASS')

def strict_return():
    for code in ['ma','an','ai','ni','xian','nihao','quanfuma','jisuanji','dabuchu','andelian']:
        text,pre,words=send(code)
        assert not text and '全拼' not in pre and all(0<len(w)<=len(code) for w in words),(code,pre,words)
        if set(code)&set('iuv'):assert not words,(code,words)
        if code=='ma':assert words and '首字母' in pre
    assert '1/2' in send('ma~')[1]
    assert '2/2' in send('ma~a\tan')[1]
    assert '马' in send('m\ta/')[2]
    assert '西安' in send('xa\ti\tan')[2]
    assert send('jisuanji`')[2][0]=='计算机'
    assert send('quanfuma')[2][0]=='全复码'
    assert '你好' in send('nihao')[2]
    assert '计算机' not in send('jisuanji`')[2]
    assert send('jsj\ti\tuan\ti')[2][0]=='计算机'
    print('Strict initials, no syllable fallback, explicit full-pinyin switch PASS')

def long_initials():
    for head in 'abcdefghjklmnopqrstwxyz':
        text,pre,page=send(head)
        assert not text and page and all(page),(head,pre,page)
    assert send('qfmjsj^')==('全复码',*send('jsj')[1:])
    raw=('qfmjsjrgznabcdefg' * 16)[:257]
    send('')
    for i,ch in enumerate(raw,1):
        text,pre,page=send(ch,False)
        assert not text and raw[:i] in pre and page and all(page),(i,pre,page)
        if i in (17,33,257):
            assert '前段' in pre and page[0]=='全复码',(i,pre,page)
            assert send('\b',False)[1].endswith(raw[:i-1])
            assert send(ch,False)==(text,pre,page)
    for pick in ('1',' ','^'):
        text,pre,page=send(raw+pick)
        assert text=='全复码' and pre.endswith(raw[3:]) and page[0]=='计算机',(pick,text,pre,page)
        assert send('b\b',False)==('',pre,page)
        assert send('^',False)[0]=='计算机'
    assert send('rgzn~en\tong^i\teng9^')==('人工智能','',[])
    print('Initials 1..257, backspace, prefix number, space, tap, and staged taps PASS',flush=True)

def advanced():
    a='rgzn\ten\tong\ti\teng'
    k='jsj\ti\tuan\ti'
    def opt(s,on):r.RimeSetOption(sid,(name+'_'+s).encode(),int(on))
    for schema in [name,name+'_vertical']:
        r.RimeClearComposition(sid)
        assert r.RimeSelectSchema(sid,schema.encode())
        opt('private',True)
        strict_return()
        long_initials()
        return_finals()
        assert send(a+'~')[2][0]=='人工'
        assert send(a+'~1')[1].startswith('人工') and send(a+'~19')[2][0]=='智能'
        assert send(a+'~191')==send(a+'~ . ')==('人工智能','',[])
        assert send(a+'~19\b')==send(a+'~1') and send(a+'~1\b')==send(a+'~')
        assert send(a+'~1\x1b')==('','',[]) and send(a+'~~')==send(a)
        assert send(k+'w')[0]=='计算机' and send(k+'w')[1].startswith('〔w〕')
        assert send(k+'RRQ')==send(k+"..'")==send(k+'996')
        assert send('rgzn\t7697en\tong\ti\teng')==send(a+'7697')
        assert send('rgzn\t7697en\b')==send('rgzn\t7697e')
        assert not send('jsj')[0] and not send('dl\tui\tian')[0]
        assert send('jsjB')[0] and '〔b〕' in send('jsjB')[1]
        opt('manual',True);assert not send(k+'w')[0];opt('manual',False)
        assert send('`nih')[2][0]=='你好' and not send('nh')[2]
        assert send('rengongzhineng~191')[0]=='人工智能'
        assert send('`nh')[2]
        assert '打不出' in send('dbc\ta\tu\tu')[2] and '是这样' in send('szy\ti\te\tang')[2]
        assert (test/(name+'.learn.txt')).read_text('utf8').count('\n')==2
        assert not (test/(name+'.words.txt')).exists()
        print(schema,'segment, undo, top-up, modes and private PASS',flush=True)
    opt('private',False)
    initial=send('hx\tai\ting')[2]
    assert send('hx\tai\ting_@')[2][0]==initial[1]
    assert send('hx\tai\ting@')[2]==initial
    assert send('rg\ten\tong1')[0]=='人工'
    assert send('zn\ti\teng')[2][0]=='智能'
    opt('context',False);assert send('zn\ti\teng')[2][0]=='只能'
    assert send('dbc\ta\tu\tu2')[0]=='打不出'
    assert '打不出' in send('dbc')[2] and '打不出' in send('`dabuchu')[2]
    assert send('quanfuma1')[0]=='全复码' and send('jisuanji1!')[0]=='计算机'
    send('`');assert '打不出' not in send('dabuchu')[2]
    assert send('qfmjsj')[2][0]=='全复码计算机'
    assert send('qfmjsj~')[2][0]=='全复码'
    assert send(a+'~191')[0]=='人工智能'
    assert '人工智能' in (test/(name+'.words.txt')).read_text('utf8')
    assert r.RimeSelectSchema(sid,name.encode())
    assert send('qfmjsj')[2][0]=='全复码计算机'
    print('pin, context, custom, merge, layout sharing PASS')
def integrated():
    def opt(k,v):r.RimeSetOption(sid,(name+'_'+k).encode(),int(v))
    def get(k):return bool(r.RimeGetOption(sid,(name+'_'+k).encode()))
    opts=dict(normal=True,private=True,context=False,manual=True,fuzzy=True,second_aux=True)
    for k,v in opts.items():opt(k,v)
    for schema in (name,name+'_vertical'):
        r.RimeClearComposition(sid)
        assert r.RimeSelectSchema(sid,schema.encode())
        assert all(get(k)==v for k,v in opts.items()),schema
        assert send('lihao')[2][:2]==['你好','利好'],send('lihao')
        assert send('zaoyuan')[2][:2]==['枣园','招远']
        assert send('zhaoyuan')[2][:2]==['招远','枣园']
        opt('normal',False)
        assert send('lh\ti\tao')[2][:2]==['你好','利好']
        for auto in (False,True):
            opt('second_aux',auto)
            for order in permutations(('i','YU','R')):
                for start in ('jsj\t','jsj~'):
                    raw=start+''.join(order)
                    text,pre,page=send(raw)
                    assert not text and '1:YU' in pre and '4' in pre and 'i' in pre and page[0]==('计算' if '~' in start else '计算机'),(raw,pre,page)
                    assert send(raw+'\b')==send(raw[:-1]),raw
            assert send('rgzn~PDWen\tQHHong1OVRi\tSBWeng1')==('人工智能','',[])
        print(schema,'Six tone/final/shape orders, undo, fuzzy frequency and exact ties PASS')
        assert send('jsj\tiyu\tuanvc\timj ')[0]=='计算机',send('jsj\tiyu\tuanvc\timj')
        opt('second_aux',False)
        for raw in ('jsj\tYU','jsj\ti:yu:\tuan:VC:\tiMJ','jsj\tiYX\bU'):
            assert '计算机' in send(raw)[2],(raw,send(raw))
        assert '计算机' not in send('jsj\tiYX')[2]
        assert send('lh\ti:re:\tao88 ')[0]=='你好',send('lh\ti:re:\tao88')
        prefix='rgzl~en:pd:\tong:hh:1'
        suffix='i:ov:\teng:sb:9'
        assert send(prefix+suffix+' ')[0]=='人工智能',send(prefix+suffix)
        assert send(prefix+'iOV\b')==send(prefix+'iO')
        opt('fuzzy',False);assert '你好' not in send('lh\ti:re:\tao')[2]
        assert '智能' not in send(prefix+suffix)[2]
        for k,v in opts.items():opt(k,v)
    for k in ('normal','manual','fuzzy','second_aux'):opt(k,False)
    opt('context',True)
    settings=test/(name+'.settings.txt')
    settings.write_text('aux 计 yj\nfuzzy en_eng\n',encoding='utf8')
    assert r.RimeSelectSchema(sid,name.encode()) and not get('fuzzy')
    assert '计算机' in send('jsj\tYJ')[2] and '计算机' not in send('jsj\tYU')[2]
    opt('fuzzy',True)
    assert '人工' in send('rg\teng\tong')[2]
    assert '你好' not in send('lh\ti:re:\tao')[2]
    assert set((test/(name+'.options.txt')).read_text().splitlines())=={name+'_'+k+' '+str(int(get(k))) for k in opts}
    print('Shared switches, fuzzy initials/finals, shape overrides, segments and undo PASS')

try:check();advanced();integrated()
finally:
    r.RimeDestroySession(sid);r.RimeFinalize();os.chdir(old);tmp.cleanup()
