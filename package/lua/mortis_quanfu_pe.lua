-- 全复码·PE 0.1.3 ｜纯回首，L 分韵，F 分段
local M={P={},T={}}
local id='mortis_quanfu_pe'
local root=rime_api.get_user_data_dir()..'/'..id..'.'
local mode=id..'_normal'
local digits={['6']='1',['7']='2',['8']='3',['9']='4',['0']='5'}
local symbols={["'"]='6',[';']='7',['/']='8',['.']='9',[',']='0'}
local caps={Q='6',W='7',E='8',R='9',T='0'}
local heads,full,short,syllables,tones={},{},{},{},{}
local counts,pins,custom,hints,contexts,pairscores={},{},{},{},{},{}
local function index(map,k,v)
  if not map[k] then map[k]={} end
  table.insert(map[k],v)
end
local function split(py)
  local a={};for s in py:gmatch('%l+') do a[#a+1]=s end;return a
end
local function initials(py) return (py:gsub('(%l)%l*','%1'):gsub("'",'')) end
local function canonical(s) return (s:gsub('([jqxy])v','%1u')) end
local function row(line)
  local py,t,w,f=line:match("^([a-z']+) ([1-5]+) (%S+) (%d+)")
  if py then return {py=py,t=t,w=w,f=tonumber(f)} end
end
local function add(x,line,user)
  local h=initials(x.py)
  if #h~=#x.t or utf8.len(x.w)~=#h or #h>16 then return end
  if user then
    if custom[line] then return end
    custom[line]=true
    if #h>=3 then
      local a=split(x.py)
      for i=2,(#h>=5 and 3 or 2) do
        index(hints,h:sub(1,i),{py=table.concat(a,"'",1,i),w=x.w:sub(1,utf8.offset(x.w,i+1)-1),t=x.t:sub(1,i),f=1,parent=x.py..' '..x.t..' '..x.w})
      end
    end
  end
  index(heads,h,line)
  index(full,x.py:gsub("'",''),line)
  if #h==1 then
    syllables[x.py]=true
    local k=x.w..x.py
    tones[k]=(tones[k] or '')..x.t
  else
    local k=x.py:gsub("'(%l)%l*$",'%1'):gsub("'",'')
    index(short,k,line)
  end
  if not user and #h>=3 then
    local a={};for _,cp in utf8.codes(x.w) do a[#a+1]=utf8.char(cp) end
    for i=2,#a do
      local key=a[i-1]..a[i]
      pairscores[key]=(pairscores[key] or 0)+math.min(100,x.f)
    end
    for i=2,3 do
      if #a-i>=2 and #a-i<=3 then
        local k=table.concat(a,'',1,i)..' '..table.concat(a,'',i+1)
        contexts[k]=math.max(contexts[k] or 0,x.f)
      end
    end
  end
end
local function apply(file,line)
  if file=='words' then
    local x=row(line);if x then add(x,line,true) end
  elseif file=='pins' then
    local k,w=line:match('^(%S+) (%S+)$');if k then pins[k]=w end
  else counts[line]=(counts[line] or 0)+1 end
end
local function save(file,line)
  local f=io.open(root..file..'.txt','a');if not f then return end
  local ok=f:write(line,'\n');f:close()
  if ok then apply(file,line);return true end
end
local shapes,personal,groups,saved={},{},{},{}
local fuzzy,second=id..'_fuzzy',id..'_second_aux'
local defaults={[mode]=false,[id..'_private']=false,[id..'_manual']=false,
  [id..'_context']=true,[fuzzy]=false,[second]=false}
if id:sub(-3)=='_pe' then defaults[id..'_local']=false end
local function add_shape(map,ch,code)
  map[ch]=map[ch] or {};map[ch][code:lower()]=true
end
local function shape_ok(ch,prefix)
  for code in pairs(personal[ch] or shapes[ch] or {}) do
    if code:sub(1,#prefix)==prefix then return true end
  end
  return false
end
local function configure()
  personal={};groups={};defaults[second]=false
  local file=io.open(root..'settings.txt','r')
  if file then
    for line in file:lines() do
      local k,v,rest=line:gsub('^\239\187\191',''):match('^%s*(%S+)%s+(%S+)%s*(.-)%s*$')
      if k=='aux' and utf8.len(v)==1 and rest:match('^%a+$') then add_shape(personal,v,rest)
      elseif k=='second_aux' then defaults[second]=v=='1'
      elseif k=='fuzzy' then for g in (v..' '..rest):gmatch('%S+') do groups[g]=true end end
    end
    file:close()
  end
  defaults[fuzzy]=next(groups)~=nil
  if not defaults[fuzzy] then groups={z_zh=true,c_ch=true,s_sh=true,n_l=true} end
  file=io.open(root..'options.txt','r')
  if file then
    for line in file:lines() do
      local k,v=line:match('^([%w_]+) ([01])%s*$')
      if defaults[k]~=nil then saved[k]=v=='1' end
    end
    file:close()
  end
end
local function load()
  if M.ready then return end
  for line in io.lines(root..'txt') do
    local ch,code=line:match('^!A (%S+) (%l%l)$')
    if ch then add_shape(shapes,ch,code) else local x=row(line);if x then add(x,line,false) end end
  end
  for _,file in ipairs({'learn','words','pins'}) do
    local f=io.open(root..file..'.txt','r')
    if f then for line in f:lines() do apply(file,line) end;f:close() end
  end
  M.ready=true
end
local function private(ctx)
  return ctx:get_option(id..'_private') or ctx:get_option('_cyime_incognito') or ctx:get_option('private_mode') or ctx:get_option('_no_learning')
end
local function remember(x)
  local line=x.py..' '..x.t..' '..x.w..' 1'
  if not custom[line] then save('words',line) end
end
local function join(a,b)
  if not a then return b end
  return {w=a.w..b.w,py=a.py.."'"..b.py,t=a.t..b.t,combined=true,fuzzy=a.fuzzy or b.fuzzy}
end
-- Share frequency by reading across ordinary pinyin and initials.
local function learn(st,x)
  if #x.t>16 then st.before=nil;st.last=nil;st.previous=nil;return end
  if x.combined then remember(x) end
  save('learn',x.py..' '..x.t..' '..x.w)
  st.before,st.last=st.last,x
  st.previous,st.time=x.w,os.time()
end
local function parse(input)
  local body,suffix=input:match('^([a-z|]+)([67890]*)$')
  if not body then return end
  local head=body:match('^%l+');local fields={}
  for f in body:gmatch('|(%l*)') do fields[#fields+1]=f end
  if not head or #fields>#head then return end
  return {h=head,f=fields,t=suffix:gsub('.',digits),body=body,input=input}
end
local function wanted(part,f)
  local a=part:sub(1,1)
  if a:match('[aoe]') and f:sub(1,1)==a then return f end
  if part:match('^[zcs]h') and f:sub(1,1)~='h' then return a..'h'..f end
  return canonical(a..f)
end
-- Compare syllables, not keyboard letters. An omitted h remains legal.
local initial_pairs={{'z','zh'},{'c','ch'},{'s','sh'},{'n','l'},{'f','h'},{'r','l'}}
local final_pairs={{'an','ang'},{'en','eng'},{'in','ing'},{'ian','iang'},{'uan','uang'}}
local function variants(py,visit)
  local a=py:match('^[zcs]h') or py:match('^[^aoe]') or ''
  local b=py:sub(#a+1)
  for j,rules in ipairs({initial_pairs,final_pairs}) do
    local src=j==1 and a or b
    for _,pair in ipairs(rules) do
      local l,r=pair[1],pair[2]
      if groups[l..'_'..r] and (src==l or src==r) then
        local dest=src==l and r or l
        if visit(j==1 and dest..b or a..dest) then return true end
      end
    end
  end
end
local function fits(q,i,part)
  if part:sub(1,1)~=q.h:sub(i,i) then return false end
  if q.parts then return q.parts[i]==part or (q.lastshort and i==#q.h) end
  local f=q.f[i]
  if not f or f=='' then return true,true end
  local spelled=wanted(part,f)
  if spelled==part then return true end
  return i==#q.f and part:sub(1,#spelled)==spelled,true
end
local function match(x,q,offset)
  local filter=q.t:sub(offset+1,offset+#x.t)
  for i=1,#filter do
    local d=filter:sub(i,i)
    if d~='?' and d~=x.t:sub(i,i) then return false end
  end
  if q.aux and next(q.aux) then
    local at=offset
    for _,cp in utf8.codes(x.w) do
      at=at+1
      if q.aux[at] and not shape_ok(utf8.char(cp),q.aux[at]) then return false end
    end
  end
  if q.direct then return true end
  local i=offset
  for part in x.py:gmatch('%l+') do
    i=i+1
    local ok,partial=fits(q,i,part)
    if not ok then
      if not q.fuzzy or x.fuzzy or not variants(part,function(other)
        local yes,open=fits(q,i,other);if yes then partial=open;return true end
      end) then return false end
      x.fuzzy=true
    end
    x.partial=x.partial or partial
  end
  return true
end
local function better(a,b)
  if a.pin~=b.pin then return a.pin end
  if a.rank~=b.rank then return a.rank<b.rank end
  if a.count~=b.count then return a.count>b.count end
  local fa,fb=a.f*(a.fuzzy and 95 or 100),b.f*(b.fuzzy and 95 or 100)
  if fa~=fb then return fa>fb end
  if (not a.fuzzy)~=(not b.fuzzy) then return not a.fuzzy end
  return a.order<b.order
end
local function collect(list,bucket,q,off,rank,pin,limit)
  for _,line in ipairs(bucket or {}) do
    local x=row(line)
    if (off>0 or q.fragment or #q.t<=#x.t) and match(x,q,off) then
      x.pin=pin==x.w
      x.order=#list+1
      x.rank=rank+(x.partial and 1 or 0)
      x.count=counts[x.py..' '..x.t..' '..x.w] or 0
      x.short=q.short
      x.partial=x.partial or q.short
      list[#list+1]=x
      if limit and #list>=limit then break end
    end
  end
end
-- For direct full pinyin prefer the selected dictionary pronunciation. For
-- unknown input find a complete syllabification with the fewest syllables.
local function syllabify(s)
  local dp={[0]={}}
  for i=1,#s do
    for j=math.max(0,i-6),i-1 do
      local part=s:sub(j+1,i)
      if dp[j] and syllables[part] and (not dp[i] or #dp[i]>#dp[j]+1) then
        local a={table.unpack(dp[j])};a[#a+1]=part;dp[i]=a
      end
    end
  end
  return dp[#s]
end
local function reading(q,x,normal)
  local r={input=q.input,t=q.t,body=q.body,f=q.f,h=q.h,fragment=true,aux=q.aux,guide=q.guide,fuzzy=q.fuzzy}
  if normal and #q.f==0 then
    r.parts=x and not x.fuzzy and split(x.py) or syllabify(canonical(q.h))
    if not r.parts then return end
    r.lastshort=x and x.short
    r.h=initials(table.concat(r.parts,"'"))
  end
  if #r.h<2 or #r.t>#r.h or (normal and #r.h>16) then return end
  if not normal and r.h:find('[iuv]') then return end
  return r
end
local function collect_heads(list,k,q,off,pin)
  collect(list,heads[k],q,off,1,pin)
  if not q.fuzzy or #k>16 then return end
  for i=1,#k do
    local h=k:sub(i,i)
    for _,pair in ipairs(initial_pairs) do
      local a,b=pair[1],pair[2]
      if #b==1 and groups[a..'_'..b] and (h==a or h==b) then
        local alt=k:sub(1,i-1)..(h==a and b or a)..k:sub(i+1)
        collect(list,heads[alt],q,off,1,pin)
      end
    end
  end
end
local function fragments(q,off,n,hint)
  local k=q.h:sub(off+1,off+n);local list={}
  collect_heads(list,k,q,off)
  table.sort(list,better)
  if hint and off==0 and hints[k] then
    local best,score=nil,-1
    for _,h in ipairs(hints[k]) do
      local x={w=h.w,py=h.py,t=h.t,f=1,hint=true}
      if match(x,q,0) and not x.partial then
        local duplicate=false
        for _,y in ipairs(list) do if y.w==x.w and y.py==x.py then duplicate=true;break end end
        local weight=counts[h.parent] or 0
        if not duplicate and weight>score then best,score=x,weight end
      end
    end
    if best then table.insert(list,1,best) end
  end
  return list
end
-- Bounded beam search on full syllables only. Per-position adjacency scores
-- come from the frozen compounds, not text from the user's applications.
local function combine(q)
  local n=#q.h
  if n>16 then return {} end
  if not q.parts and (#q.f<n or q.f[n]=='') then return {} end
  if q.lastshort then return {} end
  local dp={[0]={{score=0}}}
  for i=1,n do
    local options={}
    for j=math.max(0,i-4),i-1 do
      if not (j==0 and i==n) and #dp[j]>0 then
        local a=fragments(q,j,i-j,false)
        for k=1,math.min(#a,6) do
          local x=a[k]
          if not x.partial then
            for _,p in ipairs(dp[j]) do
              local score=p.score+math.log((x.fuzzy and 0.95 or 1)*x.f+1)-13+math.min(4,x.count)
              if p.x then
                local key=p.x.w:sub(utf8.offset(p.x.w,-1))..x.w:sub(1,(utf8.offset(x.w,2) or #x.w+1)-1)
                score=score+0.65*math.log(1+(pairscores[key] or 0))
              end
              options[#options+1]={x=join(p.x,x),score=score}
            end
          end
        end
      end
    end
    table.sort(options,function(a,b) if a.score==b.score then return a.x.w<b.x.w end;return a.score>b.score end)
    dp[i]={};local seen={}
    for _,p in ipairs(options) do
      if not seen[p.x.w] then dp[i][#dp[i]+1]=p;seen[p.x.w]=true end
      if #dp[i]>=8 then break end
    end
  end
  return dp[n]
end
local function lookup(q,normal,st,ctx)
  q.fuzzy=ctx:get_option(fuzzy)
  q.aux=st.aux;q.guide=st.guide
  local list={};local pin=not normal and pins[q.input]
  -- Never re-parse a return-mode abbreviation as ordinary full pinyin, not
  -- even on a miss. Each head key fixes exactly one character position.
  if normal and #q.f==0 then
    local s=canonical(q.h)
    q.direct=true
    collect(list,full[s],q,0,0,pin)
    if q.t=='' then q.short=true;collect(list,short[s],q,0,2,pin);q.short=nil end
    if q.fuzzy and #s<=96 then
      local parts=syllabify(s)
      if parts and #parts<=16 then
        for i,py in ipairs(parts) do
          variants(py,function(other)
            local spell={table.unpack(parts)};spell[i]=other
            local alt=table.concat(spell,"'");local start=#list
            collect(list,full[table.concat(spell)],q,0,0,pin)
            for j=#list,start+1,-1 do
              if list[j].py==alt then list[j].fuzzy=true else table.remove(list,j) end
            end
          end)
        end
      end
    end
    q.direct=nil
  else
    collect_heads(list,q.h,q,0,pin)
  end
  table.sort(list,better)
  local r=reading(q,list[1],normal)
  if r and (#list==0 or list[1].partial) then
    for _,item in ipairs(combine(r)) do
      local x=item.x;x.pin=pin==x.w
      if x.pin then table.insert(list,1,x) else list[#list+1]=x end
    end
  end
  local result,seen={},{}
  for _,x in ipairs(list) do
    if not seen[x.w] then seen[x.w]=true;result[#result+1]=x end
  end
  local top=result[1]
  if top and not top.fuzzy and not top.pin and not top.partial and not top.combined and st.previous and
     os.time()-st.time<=15 and ctx:get_option(id..'_context') and not private(ctx) then
    local score,pos=0,1
    for i=1,math.min(5,#result) do
      local x=result[i]
      local v=contexts[st.previous..' '..x.w] or 0
      if not x.fuzzy and #x.t==#top.t and not x.partial and not x.combined and v>score then score,pos=v,i end
    end
    if pos>1 then table.insert(result,1,table.remove(result,pos)) end
  end
  return result,r
end

-- Ask the host for whole matches only. Never send a return-order string
-- (or internal | delimiters) directly to the full-pinyin translator.
local function query(tr,raw,seg,limit,accept)
  if not tr then return end
  local span=Segment(0,#raw);span.tags=seg.tags
  local result=tr:query(raw,span)
  if not result then return end
  for c in result:iter() do
    if c._end==#raw then accept(c) end
    limit=limit-1;if limit==0 then break end
  end
end
local function native_row(c,q,keys)
  local a=split(c.comment);local n=utf8.len(c.text)
  if not n or n>16 or n<#q.t or (keys and n~=#keys) then return end
  if #a~=n then a=keys or syllabify(canonical(q.h)) end
  if not a or #a~=n then return end
  if not keys and table.concat(a)~=canonical(q.h) then return end
  local i,t=0,''
  for _,cp in utf8.codes(c.text) do
    i=i+1
    local py=a[i]
    if not syllables[py] or (keys and py:sub(1,1)~=q.h:sub(i,i)) then return end
    local choices=tones[utf8.char(cp)..py] or ''
    local d=q.t:sub(i,i)
    if d~='' and not choices:find(d,1,true) then return end
    t=t..(d~='' and d or choices~='' and choices:sub(1,1) or '?')
  end
  local x={py=table.concat(a,"'"),w=c.text,t=t,host=true,sentence=c.type=='sentence'}
  -- A known compound has a stronger reading than its individual characters.
  for _,line in ipairs(full[table.concat(a)] or {}) do
    local known=row(line)
    if known.w==x.w and known.py==x.py then x.t=known.t;break end
  end
  if x.t:sub(1,#q.t)~=q.t or (keys and not match(x,q,0)) then return end
  x.pin=pins[q.input]==x.w
  return x
end
local function extend(env,seg,q,normal,base)
  if env.engine.context:get_option(id..'_local') or #q.body>112 then return base end
  local list,seen,extra={},{},{}
  local function put(x)
    if x and not seen[x.w] then seen[x.w]=true;list[#list+1]=x end
  end
  if base[1] and (base[1].pin or (base[1].count or 0)>0) then put(base[1]) end
  if normal and #q.f==0 and q.t=='' then
    query(env.ph,q.h,seg,8,function(c) put({w=c.text,custom=true}) end)
  end
  local function fetch(raw,keys)
    query(env.tr,raw,seg,48,function(c)
      if not seen[c.text] then
        local x=native_row(c,q,keys)
        -- A host sentence is not a dictionary hit. On bare initials let the
        -- user select a real prefix rather than consuming guesses as a word.
        if x and not (x.sentence and keys and #q.f==0) then
          if x.pin and not normal then put(x) else extra[#extra+1]=x end
        end
      end
    end)
  end
  if normal and #q.f==0 and syllabify(canonical(q.h)) then fetch(canonical(q.h)) end
  if not normal and #q.h<=16 and (#q.h>1 or #q.f>0) then
    -- Query a broad initial for a retroflex or unfinished syllable; match()
    -- checks the exact closed fields and the open final against the reading.
    local keys={}
    for i=1,#q.h do
      local h=q.h:sub(i,i);local f=q.f[i] or ''
      local py=wanted(h,f)
      if h:match('[zcs]') and not f:match('^h') or not syllables[py] then py=h end
      keys[i]=py
    end
    fetch(table.concat(keys,"'"),keys)
  end
  -- Leave room for local whole-word combinations when the host supplies
  -- several competing sentence guesses for an out-of-dictionary reading.
  for i=1,math.min(5,#base) do if not base[i].combined then put(base[i]) end end
  for _,x in ipairs(extra) do if not x.sentence then put(x) end end
  if #q.f==#q.h and base[1] and base[1].combined then put(base[1]);put(base[2]) end
  for _,x in ipairs(extra) do put(x) end
  for _,x in ipairs(base) do put(x) end
  return list
end

-- A processor and translator get different Lua environments. Bind editor
-- state to the Rime session, never to a global current composition.
local sessions,states,serial={}, {},0
local function sync(c,k)
  local on=c:get_option(k)
  if saved[k]==on then return end
  saved[k]=on
  local out={}
  for name,v in pairs(saved) do out[#out+1]=name..(v and ' 1' or ' 0') end
  table.sort(out)
  local file=io.open(root..'options.txt','w')
  if file then file:write(table.concat(out,'\n'),'\n');file:close()
  else log.error(id..': cannot save options.txt') end
  for other in pairs(sessions) do
    local target=other.engine.context
    if target:get_option(k)~=on then target:set_option(k,on) end
  end
end
local function state(ctx) return states[ctx:get_property(id..'_session')] end
local function reset(st) st.pick=nil;st.aux={};st.guide=false;st.undo={} end
local function shape_hint(q,off)
  local hint=''
  for i=off+1,#q.h do
    if q.aux and q.aux[i] then hint=hint..' '..i..':'..q.aux[i]:upper() end
  end
  return hint..(q.guide and ' ·辅' or '')
end
local function mark(q,normal)
  local s=q.body:gsub('|','│')
  if q.t~='' then return s..'〔'..q.t..'〕 · 补调'..(#q.f>0 and ' · 补韵 '..#q.f..'/'..#q.h or '') end
  if #q.f>0 then
    return s:sub(1,#s-#q.f[#q.f])..'〔'..q.f[#q.f]..'〕 · 补韵 '..#q.f..'/'..#q.h
  end
  return '〔'..s..'〕 · '..(normal and '全拼' or '首字母')
end
local function comment(x)
  if x.custom then return '短语' end
  local tag=x.pin and '★ ' or x.host and 'CJ ' or x.combined and '组 ' or x.hint and '词头 ' or ''
  return (x.fuzzy and '模糊 ' or '')..tag..x.py:gsub("'",' ')..' '..x.t
end
local function decode(c)
  if not c or (c.type~=id and c.type~=id..'_part' and c.type~=id..'_prefix') then return end
  local py,t=c.comment:match('([a-z][a-z ]*) ([1-5]+)$')
  if not py or #t~=utf8.len(c.text) then return end
  return {w=c.text,t=t,py=py:gsub(' ',"'"),combined=c.comment:find('组',1,true)~=nil or c.comment:find('CJ ',1,true)~=nil}
end
local function part_preedit(p,x,off,n)
  local q=p.q
  -- The tap-safe candidate spans all but the final raw byte; librime appends
  -- that byte to preedit. Keep it with the original input, not the live field.
  local raw=q.input:sub(1,-2):gsub('|','│')
  if p.prefix then return '首字母 · 前段 '..n..' · '..raw end
  if not p.history then
    -- Prefix alternatives alone do not activate the picker. In particular,
    -- continue showing the actual open final for an unknown whole word.
    local phase=#q.f>0 and ('补韵 '..#q.f..'/'..#q.h..'〔'..q.f[#q.f]..'〕') or '全拼'
    if q.t~='' then phase=phase..' · 补调 '..q.t end
    return phase..shape_hint(q,off)..' · '..raw
  end
  local i=math.max(off+1,#q.f)
  local hint=(p.x and p.x.w or '')..'〔'..x.py:gsub("'",' ')..'〕 '..q.h:sub(off+n+1)..' · 分段 '..(off+1)..'/'..#q.h
  if not q.parts then
    local rest=#q.f>off and ('│'..table.concat(q.f,'│',off+1,#q.f)) or ''
    hint=hint..' · 补韵 '..i..'/'..#q.h..'〔'..rest..'〕'
  end
  if q.t~='' then hint=hint..' · 调 '..q.t:gsub('%?','-') end
  return hint..shape_hint(q,off)..' · '..raw
end
local function emit_parts(p,seg,ctx)
  local off=p.x and #p.x.t or 0
  local q=p.q
  if off==#q.h then yield(Candidate(id..'_word',seg.start,seg._end,p.x.w,''));return end
  local longest=math.min(16,#q.h-math.max(1,off))
  local emitted=false
  for n=longest,1,-1 do
    local seen={}
    for _,x in ipairs(fragments(q,off,n,not private(ctx))) do
      local key=x.w..x.t..x.py
      if not seen[key] then
        seen[key]=true;emitted=true
        -- Leave a byte for Rime to prevent a tap from committing a prefix.
        local c=Candidate(id..(p.prefix and '_prefix' or '_part'),seg.start,seg._end-1,x.w,comment(x))
        c.preedit=part_preedit(p,x,off,n)
        yield(c)
      end
    end
  end
  if not emitted and (p.history or p.empty) then
    local c=Candidate(id..'_empty',seg.start,seg._end,'','无匹配 · 退格修改')
    c.preedit=p.empty or ((p.x and p.x.w or '')..q.h:sub(off+1)..shape_hint(q,off));yield(c)
  end
end
function M.T.init(env)
  load()
  env.tr=Component.ScriptTranslator(env.engine,'translator','script_translator')
  if env.tr then env.tr:set_memorize_callback(function() return true end) end
  env.ph=Component.Translator(env.engine,'custom_phrase','table_translator@custom_phrase')
end
function M.T.func(input,seg,env)
  if not seg:has_tag('abc') then return end
  local ctx=env.engine.context;local st=state(ctx)
  if not st then return end
  if st.pick and st.pick.q.input==input then emit_parts(st.pick,seg,ctx);return end
  local q=parse(input);if not q then return end
  local normal=ctx:get_option(mode)
  local list,r=lookup(q,normal,st,ctx)
  list=extend(env,seg,q,normal,list)
  local pre=ctx.caret_pos==#ctx.input and (mark(q,normal)..shape_hint(q,0)) or input
  if #list==0 and (st.guide or next(st.aux)) and not r then
    local c=Candidate(id..'_empty',seg.start,seg._end,'','无匹配 · 退格修改')
    c.preedit=pre;yield(c)
  end
  for _,x in ipairs(list) do
    local c=Candidate(x.custom and id..'_custom' or id,seg.start,seg._end,x.w,comment(x));c.preedit=pre;yield(c)
  end
  if r and (normal or #q.f>0 or #list==0) then
    emit_parts({q=r,prefix=not normal and #q.f==0 and q.t=='',empty=#list==0 and (st.guide or next(st.aux)) and pre},seg,ctx)
  end
end

local tapped
function M.P.init(env)
  load();serial=serial+1
  local ctx=env.engine.context
  local st={key=tostring(serial)};reset(st);env.st=st
  states[st.key]=st;sessions[env]=true
  ctx:set_property(id..'_session',st.key);configure()
  for k,v in pairs(defaults) do
    if saved[k]~=nil then v=saved[k] end
    ctx:set_option(k,v)
  end
  env.sel=ctx.select_notifier:connect(function(c) tapped(c,st,env.engine) end)
  env.edit=ctx.update_notifier:connect(function(c)
    if c.input=='' then reset(st) end
  end)
  env.opts=ctx.option_update_notifier:connect(function(c,k)
    if defaults[k]~=nil then sync(c,k) end
    if st.pick and k==fuzzy then st.pick.q.fuzzy=c:get_option(k) end
    if defaults[k]~=nil or k=='ascii_mode' or k=='_cyime_incognito' or k=='private_mode' or k=='_no_learning' then
      st.previous=nil;st.before=nil;st.last=nil
      if k==mode or k=='ascii_mode' then reset(st) end
      if c.input~='' then c:refresh_non_confirmed_composition() end
    end
  end)
  env.conn=ctx.commit_notifier:connect(function(c)
    st.previous=nil
    if private(c) then st.last=nil;st.before=nil;return end
    local cand=c:get_selected_candidate()
    local x=st.pick and st.pick.x or (cand and cand.type==id and decode(cand))
    if x and x.w==c:get_commit_text() and (not st.pick or #x.t==#st.pick.q.h) then
      if st.pick then x.combined=true end
      learn(st,x)
    else st.before=nil;st.last=nil end
  end)
end
function M.P.fini(env)
  sessions[env]=nil;states[env.st.key]=nil
  for _,k in ipairs({'sel','edit','opts','conn'}) do if env[k] then env[k]:disconnect() end end
end

local function begin_pick(ctx,st,q,normal)
  local list,r=lookup(q,normal,st,ctx)
  if not r then r=reading(q,list[1],normal) end
  if not r then return end
  for i=1,math.max(#r.f,#r.t,r.parts and #r.h or 0) do if not fragments(r,i-1,1,false)[1] then return end end
  return {q=r,history={}}
end
-- Final arrays are copy-on-write. Keep the original Rime input stable so
-- candidate taps and F-to-exit still operate on the same composition.
local function snapshot(p) p.history[#p.history+1]={x=p.x,t=p.q.t,f=p.q.f,aux=p.q.aux,guide=p.q.guide} end
local function edit_final(p,ch)
  local q=p.q
  if q.parts then return end -- ordinary pinyin already has fixed syllables
  local off=p.x and #p.x.t or 0
  local fields={table.unpack(q.f)}
  -- A selected prefix can cover more characters than the user typed finals
  -- for. Those gaps must never consume new finals or change the selection.
  for i=#fields+1,off do fields[i]='' end
  local i=math.max(off+1,#fields)
  if ch=='' then
    if #fields>off and fields[i]=='' and not q.aux[i] then return end
    if #fields==off and q.aux[i] then fields[i]='' end
    i=#fields+1
  end
  if i>#q.h then return end
  fields[i]=(fields[i] or '')..ch
  local trial={h=q.h,f=fields,t=q.t,fragment=true,aux=q.aux,fuzzy=q.fuzzy}
  -- A boundary closes the previous field exactly. Reject impossible input
  -- without hiding the only menu or adding a spurious undo step.
  local check=ch=='' and i>off+1 and i-1 or i
  if not fragments(trial,check-1,1,false)[1] then return end
  snapshot(p);q.f=fields
end
local function append_part(ctx,st,c,q,normal)
  local x=decode(c)
  local p=st.pick or (q and begin_pick(ctx,st,q,normal))
  if not p or not x or (p.x and #p.x.t or 0)+#x.t>#p.q.h then return end
  snapshot(p);p.q.guide=false;p.x=join(p.x,x)
  return p
end
local function accept_prefix(ctx,st,engine,c,raw)
  local x=decode(c);if not x or #x.t>=#raw then return end
  local tail=raw:sub(#x.t+1)
  ctx:clear();engine:commit_text(x.w)
  if not private(ctx) then learn(st,x) end
  ctx:push_input(tail)
end
tapped=function(ctx,st,engine)
  local raw=ctx.input
  if raw=='' then return end
  local segments=ctx.composition:toSegmentation()
  if segments.size<2 then return end
  local c=segments:get_at(0):get_selected_candidate()
  if c and c.type==id..'_prefix' then accept_prefix(ctx,st,engine,c,raw);return end
  if not c or c.type~=id..'_part' then return end
  local p=append_part(ctx,st,c,parse(raw),ctx:get_option(mode))
  if not p then return end
  local undo,aux,guide=st.undo,st.aux,st.guide
  ctx:clear();st.pick=p;st.undo=undo;st.aux=aux;st.guide=guide;ctx:push_input(raw)
  if #p.x.t==#p.q.h then ctx:commit() end
end
local function choose(ctx,st,engine,code,q,normal)
  local number=code>=49 and code<=53
  if code~=32 and code~=65293 and not number then return false end
  if not ctx:has_menu() then return number end
  local seg=ctx.composition:back();local pos=seg.selected_index
  if number then pos=pos-pos%5+code-49 end
  local c=seg:get_candidate_at(pos)
  if not c then return number end
  if c.type==id..'_prefix' then accept_prefix(ctx,st,engine,c,q.input);return true end
  if c.type~=id..'_part' then
    if number then seg.selected_index=pos;ctx:commit() end
    return number
  end
  local p=append_part(ctx,st,c,q,normal)
  if not p then return true end
  st.pick=p
  ctx:refresh_non_confirmed_composition()
  if #p.x.t==#p.q.h then ctx:commit() end
  return true
end
local function edit(ctx,st,input)
  st.undo[#st.undo+1]={old=ctx.input,new=input,aux=st.aux,guide=st.guide}
  ctx.input=input;ctx.caret_pos=#input
end
local function allow_tone(ctx,st,q,normal,digit)
  local nextq=parse(q.input..digit)
  if not nextq or #nextq.t>#q.h then return false end
  local list,r=lookup(nextq,normal,st,ctx)
  if #list>0 then return true end
  if r and #q.f>0 then
    for i=1,math.max(#r.f,#r.t) do if not fragments(r,i-1,1,false)[1] then return false end end
    return true
  end
  return false
end
local function topup(q,x,ch)
  if #q.t>0 and #q.f==0 then return true end
  if #q.f~=#q.h or #q.h~=#x.t or #q.h<2 then return false end
  local parts=split(x.py)
  for i,f in ipairs(q.f) do if f=='' or wanted(parts[i],f)~=parts[i] then return false end end
  local f=q.f[#q.f]..ch
  for part in pairs(syllables) do
    if part:sub(1,1)==q.h:sub(-1) then
      local s=wanted(part,f)
      if part:sub(1,#s)==s then return false end
    end
  end
  return true
end
-- Full-pinyin finals vary in length. Do not intercept valid extensions.
local function finished(q,i,ch)
  local field=q.f[i]
  if not field or field=='' then return false end
  local complete=false
  for py in pairs(syllables) do
    if py:sub(1,1)==q.h:sub(i,i) then
      local extended=wanted(py,field..ch)
      if py:sub(1,#extended)==extended then return false end
      if wanted(py,field)==py then complete=true end
    end
  end
  return complete
end
local function auxiliary(ctx,st,p,q,ch,shift)
  if not p and #q.f==0 then return false end
  local owner=p and p.q or st
  local off=p and p.x and #p.x.t or 0
  if p then q=p.q end
  local i=math.max(off+1,#q.f)
  if i>#q.h then return false end
  local toggle=ch==':' or (shift and ch==';')
  local code=ch:lower()
  if not toggle and not code:match('^%l$') then return false end
  if not toggle and not shift and not owner.guide then
    local auto=ctx:get_option(second)
    local prefix=owner.aux[i]
    if prefix then
      -- A single phone Shift can start a shape (Yu). Continue only while
      -- the next letter still matches an actual shape at this position.
      local trial={input=q.input,fragment=true,h=q.h,t=q.t,f=q.f,parts=q.parts,lastshort=q.lastshort,fuzzy=ctx:get_option(fuzzy),aux={[i]=prefix..code}}
      if not fragments(trial,i-1,1,false)[1] then return false end
    elseif not auto or not finished(q,i,code) then return false end
  end
  if p then snapshot(p) else
    st.undo[#st.undo+1]={old=ctx.input,new=ctx.input,aux=st.aux,guide=st.guide}
  end
  if toggle then owner.guide=not owner.guide else
    local copy={};for j,v in pairs(owner.aux) do copy[j]=v end
    copy[i]=(copy[i] or '')..code;owner.aux=copy
  end
  ctx:refresh_non_confirmed_composition();return true
end
function M.P.func(key,env)
  if key:release() then return 2 end
  local ctx=env.engine.context;local st=env.st
  local s,code=ctx.input,key.keycode
  local ch=code>0 and code<128 and string.char(code) or ''
  local normal=ctx:get_option(mode)
  if key:alt() or key:super() or ctx:get_option('ascii_mode') then return 2 end
  if key:ctrl() then
    if code==92 and not key:shift() then ctx:set_option(mode,not normal);return 1 end
    if code==106 and s=='' and not private(ctx) then
      if st.before and st.last and #st.before.t+#st.last.t<=16 then
        local x=join(st.before,st.last);learn(st,x);st.before=nil
      end
      return 1
    end
    if code==59 and not normal and s~='' and not st.pick and not private(ctx) then
      local c=ctx:get_selected_candidate()
      if c and c.type==id then
        local x=decode(c)
        if x and x.combined then remember(x) end
        save('pins',s..' '..(pins[s]==c.text and '-' or c.text));ctx:refresh_non_confirmed_composition()
      end
      return 1
    end
    return 2
  end
  if code==65307 or (s=='' and not ch:match('%l')) then st.previous=nil end
  if ch=='|' then return 1 end
  if s=='' then return 2 end
  local q=parse(s);if not q then return 2 end
  local shift=key:shift() or ch:match('%u')~=nil
  local cap=shift and ch:upper()
  local digit=shift and caps[ch:upper()] or (not shift and (symbols[ch] or (digits[ch] and ch)))
  local p=st.pick
  if code==65307 then ctx:clear();return 1 end
  if cap=='F' or (code==0xff09 and shift) then
    if p then st.pick=nil else st.pick=begin_pick(ctx,st,q,normal) end
    ctx:refresh_non_confirmed_composition();return 1
  end
  if not digit and cap~='L' and auxiliary(ctx,st,p,q,ch,shift) then return 1 end
  if code==32 or code==65293 or (code>=49 and code<=53) then
    local c=ctx:get_selected_candidate();if c and c.type==id..'_empty' then return 1 end
  end
  if choose(ctx,st,env.engine,code,q,normal) then return 1 end
  if p then
    if code==65288 then
      local old=table.remove(p.history)
      if old then p.x=old.x;p.q.t=old.t;p.q.f=old.f;p.q.aux=old.aux;p.q.guide=old.guide else st.pick=nil end
    elseif digit then
      local off=math.max(p.x and #p.x.t or 0,#p.q.t)
      if off<#p.q.h then
        snapshot(p);p.q.t=p.q.t..string.rep('?',off-#p.q.t)..digits[digit]
        if not fragments(p.q,off,1,false)[1] then p.q.t=table.remove(p.history).t end
      end
    elseif cap=='L' or code==0xff09 then edit_final(p,'');p.q.guide=false
    elseif not shift and ch:match('%l') then edit_final(p,ch)
    elseif code==45 or code==61 or (code>=65361 and code<=65366) then return 2
    else return 1 end
    ctx:refresh_non_confirmed_composition();return 1
  end
  if ctx.caret_pos~=#s then return 2 end
  if code==65288 then
    local last=st.undo[#st.undo]
    if last and last.new==s then table.remove(st.undo);st.aux=last.aux;st.guide=last.guide;ctx.input=last.old;ctx.caret_pos=#last.old;ctx:refresh_non_confirmed_composition();return 1 end
    return 2
  end
  local suffix=s:sub(#q.body+1)
  if code==0xff09 or cap=='L' then
    if not normal and #q.f<#q.h and (q.body:sub(-1)~='|' or st.aux[#q.f]) then edit(ctx,st,q.body..'|'..suffix);st.guide=false;ctx:refresh_non_confirmed_composition() end
    return 1
  end
  if digit then
    if allow_tone(ctx,st,q,normal,digit) then edit(ctx,st,s..digit) end
    return 1
  end
  local c=ctx:get_selected_candidate()
  if not shift and (ch=='[' or ch==']') and c and c.type==id then
    local pos=ch=='[' and 1 or utf8.offset(c.text,-1)
    local text=utf8.char(utf8.codepoint(c.text,pos))
    st.previous=nil;st.before=nil;st.last=nil;ctx:clear();env.engine:commit_text(text);return 1
  end
  if ch:match('%a') then
    ch=ch:lower()
    local x=c and c.type==id and decode(c)
    if not normal and x and (shift or (not ctx:get_option(id..'_manual') and topup(q,x,ch))) then
      ctx:commit();ctx:push_input(ch);return 1
    end
    if suffix~='' or #q.f>0 then
      if #q.f>0 then edit(ctx,st,q.body..ch..suffix) end
      return 1
    end
    if shift then ctx:push_input(ch);return 1 end
  end
  return 2
end
return M
