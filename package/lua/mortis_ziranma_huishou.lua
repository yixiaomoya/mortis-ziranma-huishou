-- 墨然回首 0.1.20 | 墨提斯·自然码·回首（Mortis·自然码·回首）
-- Rows in each length bucket stay sorted by path.
local M={P={},T={}}
-- Both F4 entries intentionally use the original dictionary and history keys.
local id='mortis_ziranma_huishou'
local mode_key=id..'_normal'
local root=rime_api.get_user_data_dir()..'/'..id..'.'
local index={R={},D={}}
local bigram,verbs,syllables={},{},{}
local extra,used,pins,cache,parts={},{},{},{},{}
local words,split_hints={},{}
local defaults={vg='中国',nh='你好',wm='我们',jsj='计算机',rgvn='人工智能',zrm='自然码',urf='输入法',vgso='中国'}
local function lines(s,fn)
  local f=io.open(root..s,'r'); if not f then return end
  for l in f:lines() do fn(l) end; f:close()
end
-- An odd-length double-pinyin code lacks only the last final: nih -> nh + i.
local function split_direct(d)
  local s,r='','';for i=1,#d,2 do s=s..d:sub(i,i);r=r..d:sub(i+1,i+1) end
  return s,r
end
local function add_rows(d,t,w)
  local n=#t
  if n<1 or n>16 or #d~=2*n then return end
  local s,r=split_direct(d)
  local rev=s..r;local tail=' '..d..' '..t..' 300 '..w
  extra[rev..' R'..tail]=n
  if rev~=d then extra[d..' D'..tail]=n end
  -- Rebuild picker-only hints from confirmed user words, never from raw input.
  -- Allow 2+1 for triples; otherwise leave at least two syllables to the right.
  if n<3 then return end
  local longest=n>=5 and 3 or 2
  for i=2,longest do
    local key=s:sub(1,i)..r:sub(1,i)
    local hints=split_hints[key] or {}
    hints[#hints+1]={d=d:sub(1,2*i),t=t:sub(1,i),w=w:sub(1,utf8.offset(w,i+1)-1),parent=d..t..w}
    split_hints[key]=hints
  end
end
local function add_word(line)
  local d,t,w=line:match('^W (%a+) (%d+) (%S+)$')
  if d and utf8.len(w)==#t then add_rows(d,t,w) end
end
local function rebuild_extra()
  extra,split_hints={},{}
  for row in pairs(words) do add_word(row) end
end
local function apply(line)
  local k=line:sub(1,1)
  if k=='P' then
    local a,b=line:match('^P (%S+) (%S+)')
    if a then pins[a]=b~='-' and b or nil end
  elseif k=='L' or k=='F' then
    local _,a,b,c=line:match('^(%S+) (%S+) (%S+) (%S+)$')
    if k=='L' and a then local id=a..b..c;used[id]=(used[id] or 0)+1
    elseif k=='F' and a and tonumber(b) then used[a]=tonumber(b) end
  elseif k=='W' then
    words[line]=true
  end
end
local function save(s)
  local k=s:sub(1,1)
  apply(s)
  if k=='W' then rebuild_extra() end
  cache={};parts={}
  local rows={};local file
  if k=='L' then
    local head=s:sub(3,3);file='count-'..head..'.txt'
    for id,n in pairs(used) do if id:sub(1,1)==head then rows[#rows+1]='F '..id..' '..n..' -' end end
  elseif k=='P' then
    file='pins.txt';for code,w in pairs(pins) do rows[#rows+1]='P '..code..' '..w..' -' end
  else
    file='words.txt';for row in pairs(words) do rows[#rows+1]=row end
  end
  table.sort(rows)
  local f=io.open(root..file,'w');if not f then log.error(id..': cannot save '..file);return false end
  local ok=f:write(table.concat(rows,'\n'),'\n');local done=f:close();return ok and done
end
-- Static evidence only: split common dictionary compounds into 2/3 + 2/3.
-- Context properties carry a dictionary index, never a user's text.
local prefix_id,continuations={},{}
local function index_pair(w,n,f)
  if f<3 or #w~=3*n then return end
  for i=math.max(2,n-3),math.min(3,n-2) do
    local prefix,tail=w:sub(1,3*i),w:sub(3*i+1)
    local slot=prefix_id[prefix] or (#continuations+1)
    prefix_id[prefix]=slot
    local row=continuations[slot] or {}
    row[tail]=math.max(row[tail] or 0,f)
    continuations[slot]=row
  end
end
local function load()
  if M.ready then return end
  lines('lex',function(l)
    if l:sub(1,1)=='!' then
      local pair,weight=l:match('^!B (%S+) (%d+)$')
      if pair then bigram[pair]=tonumber(weight)/100
      elseif l:sub(1,3)=='!V ' then verbs[l:sub(4)]=true end
      return
    end
    local path,kind=l:match('^([a-z]+) ([RD]) ')
    if not path then return end
    local n=#path/2;local group=index[kind]
    group[n]=group[n] or {};local bucket=group[n];bucket[#bucket+1]=l
    if n==1 then
      local tone=l:match('^%a+ R %a+ (%d) ')
      if tone then
        local initial=path:sub(1,1)
        syllables[path],syllables[initial]=true,true
        syllables[path..tone],syllables[initial..tone]=true,true
      end
    end
    if kind=='R' and n>=4 and n<=6 then
      local f,w=l:match(' (%d+) (%S+)$')
      if f then index_pair(w,n,tonumber(f)) end
    end
  end)
  assert(index.R[1],id..'.lex not found');lines('pins.txt',apply);lines('words.txt',apply)
  for i=97,122 do lines('count-'..string.char(i)..'.txt',apply) end
  rebuild_extra()
  M.ready=true
end
local tr={['6']='1',['7']='2',['8']='3',['9']='4',['0']='5'}
-- Keep canonical suffixes for existing pins and the speller. Weasel sends
-- the physical ASCII keys, before Chinese punctuation conversion.
local tone_keys={[39]='6',[59]='7',[47]='8',[46]='9',[44]='0'}
for digit in pairs(tr) do tone_keys[string.byte(digit)]=digit end
-- Virtual keyboards may send uppercase alone or Shift with either case.
local aliases={Q=string.byte('6'),W=string.byte('7'),E=string.byte('8'),
               R=string.byte('9'),T=string.byte('0'),L=65289} -- plain Tab
local function lower(bucket,key)
  local lo,hi=1,#bucket+1
  while lo<hi do
    local m=math.floor((lo+hi)/2)
    if bucket[m]<key then lo=m+1 else hi=m end
  end
  return lo
end
local function better(a,b)
  if a.score~=b.score then return a.score>b.score end
  if a.w~=b.w then return a.w<b.w end
  return a.d..a.t<b.d..b.t
end
-- A prefix only matches words of the requested length. In particular, the
-- third key is tried BOTH as a third initial and as the first of two finals.
local function matches(kind,n,key,tone,visit)
  if #tone>n then return end
  local function scan(l)
    local _,k,d,t,f,w=l:match('^(%a+) (%a) (%a+) (%d+) (%d+) (%S+)$')
    if k~=kind or #t~=n or t:sub(1,#tone)~=tone then return end
    local h=used[d..t..w] or 0
    local score=math.log(tonumber(f)+1)+(h>0 and math.min(12,3.5+3*math.log(1+h)) or 0)
    visit({w=w,d=d,t=t,score=score,direct=kind=='D',freq=tonumber(f),learned=h>0})
  end
  local bucket=index[kind][n]
  if bucket then
    for i=lower(bucket,key),#bucket do
      local l=bucket[i];if l:sub(1,#key)~=key then break end
      scan(l)
    end
  end
  for l in pairs(extra) do if l:sub(1,#key)==key then scan(l) end end
end

-- Keep a small set of readings per substring, not a Cartesian product of
-- all the homophones. Slice initials, finals and tones at the same positions.
local function fragments(s,r,tone,width,plain)
  local key=(plain and 'N:' or 'R:')..s..':'..r..':'..tone..':'..width
  if parts[key] then return parts[key] end
  local best={}
  matches('R',#s,s..r,tone,function(x)
    if not plain and x.w==(pins[s] or defaults[s]) then x.score=x.score+4 end
    if #best<width or better(x,best[width]) then
      best[#best+1]=x;table.sort(best,better);best[width+1]=nil
    end
  end)
  parts[key]=best;return best
end
-- Cross a fragment boundary with a bounded log transition bonus. A verb
-- with a potential complement is a productive pattern, not a phrase list.
local function transition(a,b)
  if a=='' then return 0 end
  local left,right=a:sub(-3),b:sub(1,3)
  local bonus=math.min(2.4,0.55*(bigram[left..right] or 0))
  if (left=='不' or left=='得') and verbs[a:sub(-6,-4)]
    and ('出入上下到完开清懂住见过动起好来去透了着成'):find(right,1,true) then
    bonus=bonus+3.5
  end
  if verbs[left] and (right=='不' or right=='得') and #b>=6 then bonus=bonus+2 end
  return bonus
end
local function combine(s,r,tone,offer,plain)
  local complete=#s==#r
  local width=complete and (#tone>0 and 24 or 16) or (#r>0 and 8 or 4)
  if #s==2 then width=4 end
  if #s>6 then width=math.min(width,8) end
  local dp={[0]={{w='',d='',t='',score=0}}}
  for j=1,#s do
    local pool={}
    for i=1,j do
      if (i>1 or j<#s) and #dp[i-1]>0 then
        local tail=fragments(s:sub(i,j),r:sub(i,j),tone:sub(i,j),math.min(width,10),plain)
        for _,b in ipairs(tail) do
          for _,a in ipairs(dp[i-1]) do
            local w=a.w..b.w;local score=a.score+b.score-17+(#s>=3 and transition(a.w,b.w) or 0)
            if not pool[w] or pool[w].score<score then
              pool[w]={w=w,d=a.d..b.d,t=a.t..b.t,score=score,combined=true}
            end
          end
        end
      end
    end
    local top={};for _,x in pairs(pool) do top[#top+1]=x end
    table.sort(top,better);for k=#top,width+1,-1 do top[k]=nil end
    if #top==0 then return end
    dp[j]=top
  end
  for _,x in ipairs(dp[#s]) do offer(x) end
end

-- Number of letters, excluding any tone keys.
local preferred={1,2,3,2,3,3}
-- Count syllables, not keys. Keep these words available as internal fragments.
local function candidate_length(n) return n~=5 and n~=6 end
local cached=0
local function lookup(input,normal,locked)
  local ckey=locked and (locked..':'..input) or (normal and ('N:'..input) or input)
  if cache[ckey] then return cache[ckey] end
  local code,digits=input:match('^([a-z]+)([67890]*)$')
  local out={list={},valid=false}
  if not code or #code>32 then return out end
  if cached>=64 then cache={};parts={};cached=0 end
  local tone=digits:gsub('.',tr);local len=#code;local byword={}
  if normal then
    local s,r=split_direct(code)
    local n=#s
    if #digits>n or (#digits>0 and #r<n) then
      cache[ckey]=out;cached=cached+1;return out
    end
    local function plain_first(a,b)
      if a.direct and not b.direct then return true end
      if b.direct and not a.direct then return false end
      return better(a,b)
    end
    local function plain_offer(x)
      local count=#x.t
      x.full=#r==n
      if count==1 then x.score=x.score+2 end
      if count>1 then x.score=x.score+1 end
      local prev=byword[x.w]
      if not prev or plain_first(x,prev) then byword[x.w]=x end
    end
    -- Every reading has an R row. Fix the syllable count and all supplied
    -- finals so only completions of the typed double-pinyin code match.
    matches('R',n,s..r,tone,function(x)
      x.direct=true;plain_offer(x)
    end)
    if n>1 then combine(s,r,tone,plain_offer,true) end
    for _,v in pairs(byword) do out.list[#out.list+1]=v end
    table.sort(out.list,plain_first)
    out.valid=#out.list>0
    cache[ckey]=out;cached=cached+1
    return out
  end
  local pin=pins[input] or defaults[input]
  -- Beyond the short-code table a complete reading still takes precedence
  -- over an unrelated longer prefix, including user-created words.
  local target=preferred[len] or (len%2==0 and candidate_length(len/2) and len/2)
  -- Rank by input path before frequency, including when deduplicating.
  local function tier(x)
    if x.direct then return 5 end
    if x.combined then return x.full and 2 or 4 end
    if not target or #x.t==target then return 1 end
    return 3
  end
  local function precedes(a,b)
    if a.tier~=b.tier then return a.tier<b.tier end
    return better(a,b)
  end
  local full=false
  local function offer(x)
    local n=#x.t
    x.full=len==2*n; x.pinned=x.w==pin
    if x.full and not x.direct then full=true end
    x.tier=tier(x)
    if n==1 then x.score=x.score+2 end
    if n>=3 and not x.direct then x.score=x.score+2.5 end
    if x.full and n>1 then x.score=x.score+1 end
    if x.pinned then x.score=x.score+100 end
    local prev=byword[x.w]
    if not prev or precedes(x,prev) then byword[x.w]=x end
  end
  -- The first tone locks the shortest reading, independent of menu focus.
  -- An odd letter count leaves just the last final unspecified.
  local min_n=locked or math.ceil(len/2)
  local max_n=locked or (#tone>0 and min_n or math.min(16,len))
  if #tone<=max_n then
    for n=min_n,max_n do
      if locked or candidate_length(n) then
        matches('R',n,code,tone,offer)
        if not locked and len==2*n and n>1 then matches('D',n,code,tone,offer) end
      end
    end
    -- Don't invent a longer phrase for every full reading. Keep real longer
    -- entries, and prefer composing at the shortest compatible length.
    for n=math.max(2,min_n),max_n do
      if full and n>min_n then break end
      if (locked or candidate_length(n)) and (not full or len>2) then
        combine(code:sub(1,n),code:sub(n+1),tone,offer)
      end
    end
  end
  for _,v in pairs(byword) do
    if v.w==pins[input] then v.tier=0 end
    out.list[#out.list+1]=v
  end
  table.sort(out.list,precedes)
  -- Keep alternatives on page one without displacing the preferred first
  -- candidate. Zero-initial syllables (an, ou, er) often need several slots.
  local first=out.list[1]
  if first and target then
    local slots=(len==2 and code:match('^[aoe]')) and 3 or (len==3 and 2 or 1)
    local count=0
    for i=2,#out.list do
      local x=out.list[i]
      if not x.direct and #x.t~=#first.t and (not x.combined or not full) then
        count=count+1
        local pos=5-slots+count
        if i>pos then table.insert(out.list,pos,table.remove(out.list,i)) end
        if count==slots then break end
      end
    end
  end
  out.valid=#out.list>0;cache[ckey]=out;cached=cached+1
  return out
end
local function candidate_comment(x)
  return (x.pinned and '★ ' or '')..(x.combined and '组 ' or '')..x.d..' '..x.t
end
local context_key=id..'_context'
local previous_key=id..'_pair'
local function can_learn(ctx)
  return not ctx:get_option(id..'_private') and not ctx:get_option('private_mode') and not ctx:get_option('_no_learning')
end
local function enabled(ctx)
  return ctx:get_option(context_key) and not ctx:get_option('ascii_mode') and can_learn(ctx)
end
local function forget(ctx)
  if (ctx:get_property(previous_key) or '')~='' then ctx:set_property(previous_key,'') end
end
-- Only permute the visible head. Never mutate the shared lookup cache, move
-- a fixed item or let a direct fallback/combination jump a reading tier.
local function ranked_head(ctx,list)
  local first=list[1]
  if not first or not first.full or first.pinned or first.combined
    or #first.t<2 or #first.t>3 or not enabled(ctx) then return end
  local stamp,slot=(ctx:get_property(previous_key) or ''):match('^(%d+):(%d+)$')
  if not stamp then return end
  local age=os.time()-tonumber(stamp)
  if age<0 or age>15 then return end
  local row=continuations[tonumber(slot)]
  if not row then return end
  local function eligible(x)
    return x.full and not x.pinned and not x.combined and x.tier==first.tier
      and x.direct==first.direct and #x.t==#first.t
  end
  local best,weight=1,row[first.w] or 0
  for i=2,math.min(5,#list) do
    local x=list[i]
    if eligible(x) and (row[x.w] or 0)>weight then
      best,weight=i,row[x.w]
    end
  end
  if best==1 then return end
  local head={[1]=list[best]};local carry=first
  for i=2,best do
    local x=list[i]
    if eligible(x) then
      head[i],carry=carry,x
    end
  end
  return head
end
-- The processor and translator share only the current Rime context. A lock
-- stores initials, while a picker is bound to an exact code and mode.
local lock_key,pick_key=id..'_initials',id..'_pick'
local final_key=id..'_last_final'
local function reset_edit(ctx)
  if (ctx:get_property(lock_key) or '')~='' then ctx:set_property(lock_key,'') end
  if (ctx:get_property(pick_key) or '')~='' then ctx:set_property(pick_key,'') end
  if (ctx:get_property(final_key) or '')~='' then ctx:set_property(final_key,'') end
end
local function lock_size(ctx,input)
  local stem=ctx:get_property(lock_key) or ''
  if #stem>0 and input:sub(1,#stem)==stem then return #stem end
end
-- Each locked position has an initial and possibly a final. Only the chosen
-- characters supply the complete double-pinyin code used for learning.
local function reading(input,normal,locked)
  local code,digits=input:match('^([a-z]+)([67890]*)$')
  if not code or (not locked and #code%2~=0 and (not normal or digits~='')) then return end
  local n=locked or math.ceil(#code/2)
  if n<2 or n>16 or #code<n or #code>2*n or #digits>n then return end
  local p={codes={},filter=digits:gsub('.',tr),key=(normal and 'N' or 'R')..input,
           normal=normal,locked=locked,d='',t='',w='',cuts=''}
  for i=1,n do
    local part=normal and code:sub(2*i-1,2*i) or code:sub(i,i)..code:sub(n+i,n+i)
    if not syllables[part..p.filter:sub(i,i)] then return end
    p.codes[i]=part
  end
  return p
end
local function picker(ctx,input,normal)
  local raw=ctx:get_property(pick_key) or ''
  if raw=='' then return end
  local key,d,tones,cuts,text=raw:match('^([^:]+):(%a*):(%d*):([A-P1-5]*):(.*)$')
  if key~=(normal and 'N' or 'R')..input then return end
  local p=reading(input,normal,lock_size(ctx,input))
  if not p or #tones>#p.codes or #d~=#tones*2 or utf8.len(text)~=#tones then return end
  p.d,p.t,p.w,p.cuts=d,tones,text,cuts
  -- Replay tone keys in order, filling skipped positions with the readings
  -- actually chosen. A backspace can then undo either kind of action.
  local done=0
  for action in cuts:gmatch('.') do
    if action:match('%d') then
      if #p.filter<done then p.filter=p.t:sub(1,done) end
      p.filter=p.filter..action
    else done=action:byte()-64 end
  end
  if done~=#tones or #p.filter>#p.codes then return end
  return p
end
local function show_pick(ctx,p)
  ctx:set_property(pick_key,p and table.concat({p.key,p.d,p.t,p.cuts,p.w},':') or '')
  ctx:refresh_non_confirmed_composition()
end
-- Slice by syllable, not by raw key position: in 回首 the finals are
-- separated from their initials. Missing finals always form a suffix.
local function segment_list(p,n,allow_hints)
  local first=#p.t+1
  local s,r='',''
  for i=first,first+n-1 do
    s=s..p.codes[i]:sub(1,1);r=r..p.codes[i]:sub(2)
  end
  local tone=p.filter:sub(first,first+n-1)
  local result,seen={},{}
  local function append(x)
    local key=x.w..x.d..x.t
    if not seen[key] then result[#result+1]=x;seen[key]=true end
  end
  local remainder=n>1 and #p.t+n==#p.codes
  if remainder then
    -- A matching full phrase can supply a continuation that has no row of
    -- its own (e.g. 一 + 件事). Keep room for independent dictionary hits.
    for _,x in ipairs(lookup(p.key:sub(2),p.normal,p.locked).list) do
      if #x.t==#p.codes and (p.normal or not x.direct) and x.w:sub(1,#p.w)==p.w
        and x.d:sub(1,#p.d)==p.d and x.t:sub(1,#p.t)==p.t and x.t:sub(1,#p.filter)==p.filter then
        append({w=x.w:sub(#p.w+1),d=x.d:sub(#p.d+1),t=x.t:sub(#p.t+1)})
        if #result==3 then break end
      end
    end
  end
  local words={}
  matches('R',n,s..r,tone,function(x) words[#words+1]=x end)
  table.sort(words,better)
  for _,x in ipairs(words) do append(x) end
  -- Only fill a missing first segment on exact finals. Keep all existing
  -- readings in order and offer at most one new hint per prefix length.
  local hints=allow_hints and first==1 and #r==n and split_hints[s..r]
  if hints then
    local best
    for _,x in ipairs(hints) do
      if x.t:sub(1,#tone)==tone and not seen[x.w..x.d..x.t] then
        local hint={w=x.w,d=x.d,t=x.t,score=used[x.parent] or 0}
        if not best or better(hint,best) then best=hint end
      end
    end
    if best then table.insert(result,1,best) end
  end
  if remainder then combine(s,r,tone,append,p.normal) end
  return result
end
-- The Rime preedit selection always starts at the beginning of a segment.
-- Mark the active run in its display string only. Never change raw input,
-- candidate text or the comment parsed by choose_part.
local function marked(s,first,last)
  return s:sub(1,first-1)..'〔'..s:sub(first,last)..'〕'..s:sub(last+1)
end
local function phase_display(input,normal,locked,final_last)
  local code,digits=input:match('^(%a+)(%d*)$')
  local tones=digits:gsub('.',tr)
  local suffix=locked and (' 锁'..locked..'字') or ''
  local cache={}
  return function(x)
    -- An ambiguous abbreviation can change reading as the highlight moves.
    local n=#x.t
    local key=(normal or x.direct) and 0 or n
    if cache[key] then return cache[key] end
    local text,phase
    if tones~='' and not final_last then
      text,phase=code..'〔'..tones..'〕','补调'
    elseif key==0 then
      text,phase=marked(code,2*n-1,#code),'双拼'
    elseif #code>n then
      text,phase=marked(code,n+1,#code)..tones,'补韵'
    else
      text,phase='〔'..code..'〕','声母'
    end
    cache[key]=text..suffix..' · '..phase
    return cache[key]
  end
end
local function segment_display(p,width,raw)
  local first,total=#p.t+1,#p.codes
  local suffix=' 分段 '..first..'/'..total
  if raw then
    -- Implicit segmentation (paging past whole words) retains raw key order.
    -- In 回首 the first segment's finals are not adjacent to its initials.
    local len=p.normal and math.min(#raw,width*2) or width
    return marked(raw,1,len)..suffix
  end
  local display={}
  for j=first,total do display[#display+1]=p.codes[j]..p.filter:sub(j,j) end
  display[1]='〔'..display[1];display[width]=display[width]..'〕'
  return p.w..'  '..table.concat(display,' ')..suffix
end
local function emit_segments(p,seg,raw,ctx)
  -- Tab skips the original whole-word list. After a selection try the
  -- entire remainder again, then all shorter prefixes in descending order.
  local longest=#p.codes-math.max(1,#p.t)
  local allow_hints=can_learn(ctx)
  for n=longest,1,-1 do
    if p.normal or p.locked or candidate_length(n) then
      local list=segment_list(p,n,allow_hints)
      local preedit=#list>0 and segment_display(p,n,raw)
      for _,x in ipairs(list) do
        local c=Candidate(id..'_part',seg.start,seg._end,x.w,x.d..' '..x.t)
        c.preedit=preedit;yield(c)
      end
    end
  end
end
local function pick_menu(p,seg,ctx)
  local i=#p.t+1;local n=#p.codes
  if i>n then
    -- Supply the assembled word to Rime's commit notifier on the same key.
    yield(Candidate(id..'_word',seg.start,seg._end,p.w,''));return
  end
  emit_segments(p,seg,nil,ctx)
end
local page_size=5 -- schema menu and 1–5 selection keys
function M.T.init(env) load() end
function M.T.func(input,seg,env)
  if not seg:has_tag('abc') then return end
  local ctx=env.engine.context
  local normal=ctx:get_option(mode_key)
  local p=picker(ctx,input,normal)
  if p then pick_menu(p,seg,ctx);return end
  local locked=lock_size(ctx,input)
  local v=lookup(input,normal,locked)
  local head=ranked_head(ctx,v.list)
  -- GetPreedit appends the unprocessed suffix after the caret. Leave it
  -- contiguous while editing in the middle; restore hints at the end.
  local display=v.valid and ctx.caret_pos==#ctx.input and
      phase_display(input,normal,locked,locked and ctx:get_property(final_key)==input)
  for k,item in ipairs(v.list) do
    local x=(head and head[k]) or item
    local c=Candidate(id,seg.start,seg._end,x.w,candidate_comment(x))
    c.preedit=display and display(x) or input:gsub('%d',tr);yield(c)
  end
  -- An unlocked abbreviation can still denote several lengths. Only split
  -- it automatically once the preferred 回首 reading is complete.
  local first=v.list[1]
  if normal or locked or (first and first.full and not first.direct) then
    local start=reading(input,normal,locked)
    if start then
      local raw=input:gsub('%d',tr)..(locked and (' 锁'..locked..'字') or '')
      emit_segments(start,seg,raw,ctx)
    end
  end
end
local function learn(ctx,env,x)
  local slot=prefix_id[x.w]
  if slot and enabled(ctx) then ctx:set_property(previous_key,os.time()..':'..slot) end
  if x.combined then save('W '..x.d..' '..x.t..' '..x.w) end
  save('L '..x.d..' '..x.t..' '..x.w)
  env.recent={env.recent[2] or false,x}
end
-- Weasel shares this Lua module across sessions. Keep only live processors
-- registered; the mode survives even when the last window closes.
local sessions=setmetatable({}, {__mode='k'})
local shared_normal=false
local function update_mode(ctx)
  local normal=ctx:get_option(mode_key)
  -- Mirrored option notifications still reset local editing state, but must
  -- not rebroadcast the change to all sessions.
  if shared_normal~=normal then
    shared_normal=normal
    for other in pairs(sessions) do
      local target=other.engine.context
      if target:get_option(mode_key)~=normal then target:set_option(mode_key,normal) end
    end
  end
  if ctx.input~='' then ctx:refresh_non_confirmed_composition() end
end
function M.P.init(env)
  load();env.recent={}
  sessions[env]=true
  env.engine.context:set_option(mode_key,shared_normal)
  env.edit=env.engine.context.update_notifier:connect(function(ctx)
    if ctx.input=='' then reset_edit(ctx);return end
    local last=ctx:get_property(final_key) or ''
    if last~='' and last~=ctx.input then ctx:set_property(final_key,'') end
  end)
  env.options=env.engine.context.option_update_notifier:connect(function(ctx,name)
    if name==context_key or name==mode_key or name==id..'_private'
      or name=='ascii_mode' or name=='private_mode' or name=='_no_learning' then
      forget(ctx)
      if name==mode_key or name=='ascii_mode' then reset_edit(ctx) end
      if name==mode_key then update_mode(ctx) end
      if not can_learn(ctx) then env.recent={} end
    end
  end)
  env.conn=env.engine.context.commit_notifier:connect(function(ctx)
    forget(ctx)
    if not can_learn(ctx) then env.recent={};return end
    local text=ctx:get_commit_text();local input=ctx.input
    local normal=ctx:get_option(mode_key)
    local p=picker(ctx,input,normal)
    if p then
      if p.w==text and #p.t==#p.codes then p.combined=true;learn(ctx,env,p) end
      return
    end
    for _,x in ipairs(lookup(input,normal,lock_size(ctx,input)).list) do
      if x.w==text then
        learn(ctx,env,x);return
      end
    end
    env.recent={}
  end)
end
function M.P.fini(env)
  sessions[env]=nil
  if env.edit then env.edit:disconnect() end
  if env.conn then env.conn:disconnect() end
  if env.options then env.options:disconnect() end
end
local function should_commit(s,ch,text)
  if s:find('%d') then return true end
  -- A single full syllable can also be two initials. Never commit on key 3.
  if #s<4 or #s%2~=0 then return false end
  for _,x in ipairs(lookup(s).list) do
    if x.w==text then
      if not x.full then return false end
      -- A direct-only continuation must not block a completed R reading.
      local key=s..ch
      for kind,group in pairs(index) do
        if kind=='R' or x.direct then
          for n,bucket in pairs(group) do
            if n>#x.t and candidate_length(n) then
              local row=bucket[lower(bucket,key)]
              if row and row:sub(1,#key)==key then return false end
            end
          end
        end
      end
      for row,n in pairs(extra) do
        if n>#x.t and candidate_length(n) and row:sub(1,#key)==key and (x.direct or row:match('^%a+ R ')) then return false end
      end
      -- Defer an ambiguous low-frequency word only if the next longer
      -- reading has legal syllables. No speculative text leaves the IME.
      local n=#x.t+1
      if n<=16 and candidate_length(n) and not x.pinned and not x.learned
        and not x.direct and x.freq and x.freq<1500 then
        for _,alt in ipairs(lookup(s).list) do
          if alt.direct and alt.freq and alt.freq>=1500 then return true end
        end
        for i=1,#key-n do
          if not syllables[key:sub(i,i)..key:sub(n+i,n+i)] then return true end
        end
        return false
      end
      return true
    end
  end
  return false
end
local function add_tone(ctx,s,digit,normal,locked)
  if ctx.caret_pos==#s and lookup(s..digit,normal,locked).valid then ctx:push_input(digit) end
end
-- A page can straddle two lengths. Only intercept partial selections.
local function choose_part(ctx,code,p,locked)
  if code~=32 and code~=65293 and not (code>=49 and code<=53) then return false end
  local seg=ctx.composition:back()
  if not seg then return false end
  local pos=seg.selected_index
  if code>=49 and code<=53 then pos=pos-pos%page_size+code-49 end
  local c=seg:get_candidate_at(pos)
  if not c or c.type~=id..'_part' then return false end
  p=p or reading(ctx.input,ctx:get_option(mode_key),locked)
  local d,t=c.comment:match('^(%a+) (%d+)$')
  if not p or not d or #d~=2*#t or utf8.len(c.text)~=#t or #p.t+#t>#p.codes then return false end
  p.w,p.d,p.t=p.w..c.text,p.d..d,p.t..t
  p.cuts=p.cuts..string.char(64+#p.t) -- A..P = end of selected segment
  show_pick(ctx,p)
  if #p.t==#p.codes then ctx:commit() end
  return true
end
local function pick_keypress(ctx,p,code,shift)
  if code==65307 then ctx:clear();return 1 end
  if code==65289 then show_pick(ctx,nil);return 1 end
  if code==65288 then
    if p.cuts=='' then show_pick(ctx,nil) else
      p.cuts=p.cuts:sub(1,-2)
      local last=p.cuts:match('([A-P])%d*$')
      local keep=last and last:byte()-64 or 0
      if keep<#p.t then
        p.w=p.w:sub(1,utf8.offset(p.w,keep+1)-1);p.t=p.t:sub(1,keep);p.d=p.d:sub(1,2*keep)
      end
      show_pick(ctx,p)
    end
    return 1
  end
  if tone_keys[code] and not shift then
    local tone=tr[tone_keys[code]]
    local part=p.codes[math.max(#p.t,#p.filter)+1]
    if part and syllables[part..tone] then p.cuts=p.cuts..tone;show_pick(ctx,p) end
    return 1
  end
  if choose_part(ctx,code,p) then return 1 end
  if code==45 or code==61 or (code>=65361 and code<=65366) then return 2 end
  return 1
end
function M.P.func(key,env)
  local ctx=env.engine.context;local s=ctx.input
  if key:release() then return 2 end
  local code=key.keycode
  if key:alt() or key:super() or key:ctrl() or code==65307 or (code==65288 and #s==1)
    or (s=='' and not (code>=97 and code<=122)) then forget(ctx) end
  if ctx:get_option('ascii_mode') or key:alt() or key:super() then return 2 end
  if key:ctrl() then
    if code==92 and not key:shift() then -- Ctrl + backslash
      ctx:set_option(mode_key,not ctx:get_option(mode_key))
      return 1
    elseif code==106 and s=='' and can_learn(ctx) then
      local a,b=env.recent[1],env.recent[2]
      if a and b and #(a.t..b.t)<=16 then
        local args=a.d..b.d..' '..a.t..b.t..' '..a.w..b.w
        if save('W '..args) then save('L '..args);env.recent={false,{w=a.w..b.w,d=a.d..b.d,t=a.t..b.t}} end
        return 1
      end
    elseif code==59 and s~='' and can_learn(ctx) and not ctx:get_option(mode_key) then
      local c=ctx:get_selected_candidate()
      if c and c.type==id then
        save('P '..s..' '..(pins[s]==c.text and '-' or c.text)..' -');ctx:refresh_non_confirmed_composition();return 1
      end
    end
    return 2
  end
  local normal=ctx:get_option(mode_key)
  if not s:match('^[a-z]+[67890]*$') then return 2 end
  local shift=key:shift()
  if (code>=65 and code<=90) or (shift and code>=97 and code<=122) then
    local alias=aliases[string.char(code):upper()]
    if alias then code,shift=alias,false end
  end
  local p=picker(ctx,s,normal)
  if p then return pick_keypress(ctx,p,code,shift) end
  local locked=lock_size(ctx,s)
  if choose_part(ctx,code,nil,locked) then return 1 end
  if code==65289 and ctx.caret_pos==#s then
    if not normal and not locked and not shift and #s>=2 and #s<=16 and not s:find('%d') then
      ctx:set_property(lock_key,s);ctx:refresh_non_confirmed_composition()
    else
      local start=reading(s,normal,locked)
      if start then show_pick(ctx,start)
      elseif locked then reset_edit(ctx);ctx:refresh_non_confirmed_composition() end
    end
    return 1
  end
  if locked and code==65288 and #s==locked then
    reset_edit(ctx);ctx:refresh_non_confirmed_composition();return 1
  end
  if code>=65 and code<=90 then code=code+32 end
  local cand=ctx:get_selected_candidate()
  if (code==91 or code==93) and not shift and cand and cand.type==id then
    local text=cand.text
    local pos=code==91 and 1 or utf8.offset(text,-1)
    local stop=utf8.offset(text,2,pos) or (#text+1)
    -- Commit only the extracted character; don't learn the unselected word.
    forget(ctx);ctx:clear();env.recent={}
    env.engine:commit_text(text:sub(pos,stop-1));return 1
  end
  if code>=97 and code<=122 then
    local ch=string.char(code)
    if locked and not shift then
      local letters,digits=s:match('^(%a+)(%d*)$')
      if #letters>=2*locked then return 1 end
      if digits~='' then
        local updated=letters..ch..digits
        if reading(updated,false,locked) then
          -- A locked final is inserted *before* the existing tone suffix.
          -- Keep this display hint local to this exact composition only.
          ctx:set_property(final_key,updated)
          ctx.input=updated;ctx.caret_pos=#updated
        end
        return 1
      end
      return 2
    end
    if not normal and cand and cand.type==id and (shift or (not ctx:get_option(id..'_manual') and should_commit(s,ch,cand.text))) then
      ctx:commit();ctx:push_input(ch);return 1
    end
  elseif tone_keys[code] and not shift then
    add_tone(ctx,s,tone_keys[code],normal,locked)
    return 1
  end
  return 2
end
M.lookup=lookup
return M
