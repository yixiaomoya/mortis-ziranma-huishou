from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys,re,itertools
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'deps'))
from pypinyin import pinyin,Style
out=here/'package';out.mkdir(exist_ok=True)
# 自然码键位参照 Gong Chen 的 rime/rime-double-pinyin (double_pinyin.schema.yaml)。
# 这里将 pypinyin 读音映射为双拼键位；出处和许可证见 package/SOURCES.md。
fin=dict(zip('iu ia ua uan van ue ve ing uai uo un vn ong iong iang uang en eng ang ian an iao ao ai ei ie ui ou in'.split(),'qwwrrttyyoppssddfghmjcklzxvbn',strict=True))
def zrm(py):
    s=py[:-1]; t=py[-1]
    if not re.fullmatch('[a-z]+[1-5]',py):return []
    if s in ('a','o','e'):return [s*2+t]
    if s[0] in 'aoe':return [(s if len(s)==2 else s[0]+fin.get(s,'?'))+t]
    if s in ('ng','m','n','hm','hng'):return []
    a,b=(dict(zh='v',ch='i',sh='u')[s[:2]],s[2:]) if s[:2] in ('zh','ch','sh') else (s[0],s[1:])
    key=a+fin.get(b,b)+t
    return [key]+([a+'v'+t] if s in ('ju','qu','xu','yu') else [])
assert [zrm(p)[0] for p in 'zhong1 guo2 zi4 ran2 ma3 ji4 suan4 ren2 gong1 zhi4 neng2 an1 ai4 ou1 ang2 ying1'.split()]== 'vs1 go2 zi4 rj2 ma3 ji4 sr4 rf2 gs1 vi4 ng2 an1 ai4 ou1 ah2 yy1'.split()
from collections import Counter
import math
freq={};verbs=set()
# jieba 0.42.1: 词条和频次生成 R/D 及 !B；单字动词的词性、频次生成 !V。
for line in (here/'deps/jieba/dict.txt').read_text('utf8').splitlines():
    w,f,pos=line.split();f=int(f)
    if len(w)==1 and pos.startswith('v') and f>=100:verbs.add(w)
    if re.fullmatch('[\u4e00-\u9fff]{1,10}',w):freq[w]=f
for w in '自然码 双拼 输入法 冰雪 史诗 事实 实施 实时 试试 适时 计算机 人工智能 操作系统 词库 顶功 简拼 拼音 声母 韵母 调频 造词 选词 重码 全拼 码长 零声母 上屏 方案 中国 中国人 你好 我们 知识'.split():freq[w]=max(120,freq.get(w,0))
for w in '中国人 你好吗 我们的 北京人 早上好 晚上好 怎么样 为什么 没关系 不知道 谢谢你 没问题 我爱你 对不起 没有了 打字机 简拼 组词 三字词 两字词 双拼码 自然码 输入法 回首 声调'.split():
    freq[w]=max(2000,freq.get(w,0))
# Jieba assigns these conversational expressions the minimum segmentation
# weight. Use input frequencies, shared by initial, full and direct readings.
for w,weight in {'还行':9000,'补上':24000,'好了':24000}.items():
    freq[w]=max(weight,freq.get(w,0))
for i in range(0xb0,0xf8):
    for j in range(0xa1,0xff):
        w=bytes((i,j)).decode('gb2312','ignore')
        if w:freq.setdefault(w,1)
overrides={'重码':'chong2 ma3','调频':'tiao2 pin2','知识':'zhi1 shi2','码长':'ma3 chang2','我们':'wo3 men5','好了':'hao3 le5','的':'de5','了':'le5','史诗':'shi3 shi1'}
# Add spoken phrases as regular dictionary entries, never as pinned codes.
# Keep the particle neutral, independently of the standalone reading of 了.
spoken={
    '行':'xing2','走':'zou3','吃':'chi1','睡':'shui4','到':'dao4','来':'lai2',
    '去':'qu4','看':'kan4','想':'xiang3','完':'wan2','错':'cuo4','够':'gou4',
    '懂':'dong3','累':'lei4','买':'mai3','说':'shuo1','谢':'xie4','忘':'wang4',
    '怕':'pa4','出':'chu1','过':'guo4','变':'bian4','收':'shou1','等':'deng3',
    '做':'zuo4','给':'gei3','有':'you3','发':'fa1','开':'kai1','关':'guan1',
    '笑':'xiao4','写':'xie3','回':'hui2','用':'yong4','坏':'huai4','听':'ting1',
    '看到':'kan4 dao4','知道':'zhi1 dao4','明白':'ming2 bai5','回来':'hui2 lai2',
    '可以':'ke3 yi3','收到':'shou1 dao4',
}
phrases={w+'了':reading+' le5' for w,reading in spoken.items()}
phrases.update({'好的':'hao3 de5','好吧':'hao3 ba5','好啊':'hao3 a5',
                '对吗':'dui4 ma5','是的':'shi4 de5','是吗':'shi4 ma5',
                '了吗':'le5 ma5','在吗':'zai4 ma5','你呢':'ni3 ne5'})
for w,reading in phrases.items():
    freq[w]=max(2000,freq.get(w,0))
    overrides[w]=reading
overrides.update({'你好吗':'ni3 hao3 ma5','我们的':'wo3 men5 de5','怎么样':'zen3 me5 yang4','为什么':'wei4 shen2 me5','没关系':'mei2 guan1 xi5','不知道':'bu4 zhi1 dao4','谢谢你':'xie4 xie5 ni3','对不起':'dui4 bu5 qi3','没有了':'mei2 you3 le5','声调':'sheng1 diao4'})
rows=set()
# pypinyin 0.55.0 默认字典（pinyin-data、phrase-pinyin-data）及上面的本地校正。
for w,f in freq.items():
    ps=pinyin(w,style=Style.TONE3,neutral_tone_with_five=True,heteronym=len(w)==1)
    if w in overrides:
        if len(w)>1:ps=[[p] for p in overrides[w].split()]
        else:ps=[[overrides[w]]+[p for p in ps[0] if p!=overrides[w]]]
    if len(ps)!=len(w):continue
    for pos,seq in enumerate(itertools.product(*ps)):
        for code in itertools.product(*(zrm(p) for p in seq)):
            if not all(re.fullmatch('[a-z]{2}[1-5]',k) for k in code):continue
            wt=f if not pos or overrides.get(w)==seq[0] else max(1,f//100)
            d=''.join(p[:2] for p in code); tone=''.join(p[2] for p in code)
            r=d[::2]+d[1::2]
            tail=f' {d} {tone} {wt} {w}'
            rows.add(r+' R'+tail)
            if d!=r:rows.add(d+' D'+tail)
# Estimate character transitions from longer compounds, once per spelling.
# Clip high counts and shrink rare prefixes. Unknown transitions back off to
# the existing unigram score. Keep non-candidate metadata outside R/D rows.
counts=Counter(); totals=Counter()
for w,f in freq.items():
    if len(w)<3:continue
    for a,b in zip(w,w[1:]):
        counts[a+b]+=min(100,f);totals[a]+=min(100,f)
model=[]
for pair,n in sorted(counts.items()):
    if n>=20:
        score=math.log1p(1000*n/(totals[pair[0]]+1000))
        model.append(f'!B {pair} {round(100*score)}')
model.extend('!V '+w for w in sorted(verbs) if w in freq)
# Bundle ZRM shape keys as non-candidate metadata (see package/SOURCES.md).
for row in (here/'zrm_aux.txt').read_text('utf8').splitlines():
    if not re.fullmatch(r'.\t[a-z]{2}',row):raise ValueError('Invalid auxiliary row: '+row)
    model.append('!A '+row.replace('\t',' '))
(out/'mortis_ziranma_huishou.lex').write_text('\n'.join(sorted(rows)+model)+'\n','utf8',newline='\n')
print('model rows:',len(model))
print(len(freq),len(rows),fin)
schema=(out/'mortis_ziranma_huishou.schema.yaml').read_text('utf8')
from build_layout import generate
generate(out)
match=re.search(r'''^  version:[ \t]*['"]?(\d+\.\d+\.\d+)['"]?[ \t]*$''',schema,re.M)
if not match: raise ValueError('方案缺少 x.y.z 格式的版本号')
archive=here/f'墨然码-PC-{match[1]}.zip'
# 以仓库根目录的项目许可为准，确保独立安装包和源码中的链接均有效。
(out/'LICENSE').write_bytes((here/'LICENSE').read_bytes())
notices=('LICENSE','SOURCES.md','LICENSE-jieba.txt','LICENSE-pypinyin.txt',
         'LICENSE-pinyin-data.txt','LICENSE-phrase-pinyin-data.txt','LICENSE-Unicode.txt',
         'LICENSE-GPL-3.0.txt','LICENSE-LGPL-3.0.txt')
for name in notices:
    if not (out/name).read_text('utf8').strip():raise ValueError(f'来源或许可文件为空：{name}')
with ZipFile(archive,'w',ZIP_DEFLATED,compresslevel=9) as z:
    for name in ('README.md','墨然配置.html',*notices,
                 'mortis_ziranma_huishou.schema.yaml','mortis_ziranma_huishou.lex',
                 'lua/mortis_ziranma_huishou.lua','icons/mortis_mo.ico',
                 'layouts/README.md','mortis_ziranma_huishou_vertical.schema.yaml'):
        z.write(out/name,name)
print(archive)
