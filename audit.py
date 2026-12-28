"""Check the shipped Lua sorter, without loading personal data."""
import os, sys
from pathlib import Path
base = Path(__file__).resolve().parent
sys.path.insert(0, str(base/'deps'))
from lupa.lua54 import LuaRuntime

os.chdir(base/'package')
name = 'mortis_ziranma_huishou'
lua = LuaRuntime()
lua.execute('rime_api={get_user_data_dir=function() return "." end}')
module = lua.execute((Path('lua')/(name+'.lua')).read_text('utf8'))
module.T.init()
check = lua.eval('''function(lookup, code, exact)
    local list=lookup(code).list
    assert(#list>0,code)
    local direct=false
    for _,x in ipairs(list) do
        assert(not direct or x.direct,code..' direct before '..x.w)
        direct=x.direct
    end
    local x=list[1]
    if exact then assert(not (x.direct or x.combined) and x.full,code..' '..x.w) end
    return not x.direct
end''')
rev, direct, triples = set(), set(), set()
with open(name+'.lex', encoding='utf8') as f:
    for line in f:
        if line.startswith('!'): continue
        k,kind,d,t,weight,w = line.split()
        assert len(w)==len(t) and len(d)==2*len(w)
        assert k==(d[::2]+d[1::2] if kind=='R' else d)
        if len(w) in (5,6): continue
        if len(w)==3 and kind=='R': triples.add(k[:3])
        if len(w)>1: (rev if kind=='R' else direct).add(k)
print('full R, full D, shared:',len(rev),len(direct),len(rev & direct),flush=True)
lookup=module.lookup
for k in sorted(rev): check(lookup,k,True)
print('All full R codes passed', flush=True)
fallback=0
for k in sorted(direct-rev):
    if not check(lookup,k,False): fallback+=1
print('D-only first (no R candidates):',fallback,flush=True)
for k in sorted(triples):
    assert len(lookup(k).list[1].t)==3,k
print('PASS; three initials:',len(triples))
