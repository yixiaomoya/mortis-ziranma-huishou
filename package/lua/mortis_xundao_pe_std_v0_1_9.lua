-- 循道码 0.1.9 | 首道双拼 · 回首模式
-- Rows in each length bucket stay sorted by path.
local M={P={},T={}}
-- Separate history from the desktop scheme.
local id='mortis_xundao_pe'
local mobile=id:sub(-3)=='_pe'
-- Editing limits must not depend on the short-word search window.
local EDIT_LIMIT, WINDOW, NATIVE_LIMIT=2048,16,64
local SPEECH_WINDOW=64
local mode_key=id..'_normal'
local root=rime_api.get_user_data_dir()..'/'..id..'.'
local readings,word_tones={},{}
local shapes,aux={},{}
local function add_shape(tab,ch,code)
  tab[ch]=tab[ch] or {};tab[ch][code:lower()]=true
end
local function shape_matches(ch,prefix,native)
  for code in pairs(aux[ch] or shapes[ch] or {}) do
    if code:sub(1,#prefix)==prefix then return true end
  end
  return not aux[ch] and native and native:sub(1,#prefix)==prefix
end
local index={R={},D={}}
local bigram,verbs,syllables={},{},{}
local extra,used,pins,cache,parts={},{},{},{},{}
local fragment_count=0
local words,split_hints,personal_lengths={},{},{}
local defaults={vg='中国',nh='你好',wm='我们',jsj='计算机',rgvn='人工智能',zrm='自然码',erf='输入法',vgho='中国',xdm='循道码',edsd='首道'}
local function lines(s,fn)
  local f=io.open(root..s,'r'); if not f then return end
  for l in f:lines() do fn(l) end; f:close()
end
-- An odd-length double-pinyin code lacks only the last final: nih -> nh + i.
local function split_direct(d)
  return (d:gsub('(.).','%1')), (d:sub(1,#d-#d%2):gsub('.(.)','%1'))
end
local function add_rows(d,t,w)
  local n=#t
  if n<1 or #d~=2*n then return end
  personal_lengths[n]=true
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
  extra,split_hints,personal_lengths={},{},{}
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
  lines('std.txt',function(l)
    if l:sub(1,1)=='!' then
      if l:sub(2,2)=='A' then
        local ch,code=l:match('^!A (%S+) (%l%l)$')
        if ch then add_shape(shapes,ch,code) end
        return
      end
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
        local f,w=l:match(' (%d+) (%S+)$')
        local key=w..path;local old=readings[key] or ''
        if not old:find(tone,1,true) then readings[key]=tonumber(f)>1 and tone..old or old..tone end
        local initial=path:sub(1,1)
        syllables[path],syllables[initial]=true,true
        syllables[path..tone],syllables[initial..tone]=true,true
      end
    end
    if mobile and kind=='R' and n>1 then
      local d,t,w=l:match(' R (%l+) (%d+) %d+ (%S+)$')
      if d then word_tones[w..d]=t end
    end
    if kind=='R' and n>=4 and n<=6 then
      local f,w=l:match(' (%d+) (%S+)$')
      if f then index_pair(w,n,tonumber(f)) end
    end
  end)
  assert(index.R[1],id..': core dictionary not found');lines('pins.txt',apply);lines('words.txt',apply)
  for i=97,122 do lines('count-'..string.char(i)..'.txt',apply) end
  rebuild_extra()
  M.ready=true
end
local tr={['6']='1',['7']='2',['8']='3',['9']='4',['0']='5'}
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
    visit({w=w,d=d,t=t,score=score,direct=kind=='D',freq=tonumber(f),learned=h>0 or extra[l]~=nil,personal=extra[l]~=nil})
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
local register={}
local function fragments(s,r,tone,width,plain,accept,offset,spoken,ending)
  local key=(ending and 'E:' or spoken and 'S:' or plain and 'N:' or 'R:')..s..':'..r..':'..tone..':'..width
  if not accept and parts[key] then return parts[key] end
  local best={}
  matches('R',#s,s..r,tone,function(x)
    if accept and not accept(x,offset) then return end
    if not plain and x.w==(pins[s] or not spoken and defaults[s]) then x.score=x.score+4 end
    if spoken then
      -- An accepted sentence should be retrievable as a whole, but repeated
      -- learning must not swamp every unrelated initials-only completion.
      if x.learned and #x.t>1 then x.score=math.min(x.score,12) end
      x.score=x.score+(register[x.w] or 0)*1.5
      -- Admit sentence particles before pruning frequent homophones. This is
      -- a separate cache entry, never shared with the middle of a sentence.
      if ending and ('吗呢吧呀啊啦了'):find(x.w,1,true) then x.score=x.score+3 end
    end
    if #best<width or better(x,best[width]) then
      best[#best+1]=x;table.sort(best,better);best[width+1]=nil
    end
  end)
  if not accept then
    if fragment_count>=4096 then parts={};fragment_count=0 end
    parts[key]=best;fragment_count=fragment_count+1
  end
  return best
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
local function combine(s,r,tone,offer,plain,accept)
  local complete=#s==#r
  local width=complete and (#tone>0 and 24 or 16) or (#r>0 and 8 or 4)
  if #s==2 then width=4 end
  if #s>6 then width=math.min(width,8) end
  local dp={[0]={{w='',d='',t='',score=0}}}
  for j=1,#s do
    local pool={}
    for i=1,j do
      if (i>1 or j<#s) and #dp[i-1]>0 then
        local tail=fragments(s:sub(i,j),r:sub(i,j),tone:sub(i,j),math.min(width,10),plain,accept,i)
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
local function candidate_length(n,letters) return n==letters or (n~=5 and n~=6) or (letters~=nil and letters==2*n) end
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
    if x.personal and #x.t==len and #tone==0 then return 0.5 end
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
      if locked or candidate_length(n,len) then
        matches('R',n,code,tone,offer)
        if not locked and len==2*n and n>1 then matches('D',n,code,tone,offer) end
      end
    end
    -- Don't invent a longer phrase for every full reading. Keep real longer
    -- entries, and prefer composing at the shortest compatible length.
    for n=math.max(2,min_n),max_n do
      if full and n>min_n then break end
      if (locked or candidate_length(n,len)) and (not full or len>2) then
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
    local slots=(len==2 and code:match('^[aoeu]')) and 3 or (len==3 and 2 or 1)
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
-- Only ask Rime for complete spans of a specific syllable count. Never
-- feed the raw 回首 string into a conventional double-pinyin translator.
local finals={iu='q',ua='w',ia='k',uan='t',van='t',ue='l',ve='b',uai='g',ing='g',
  uo='o',un='z',vn='z',iong='h',ong='h',uang='x',iang='x',en='k',eng='f',ang='y',ian='n',
  an='j',ao='d',ai='l',ei='m',ie='r',iao='p',ui='v',ou='s',['in']='c',v='v'}
local initials={zh='v',ch='i',sh='e'}
local zero={a='aa',ai='ai',an='an',ang='ay',ao='ao',e='ue',ei='ui',en='en',eng='uf',er='er',o='oo',ou='ou'}
local function encode_syllable(py)
  if zero[py] then return zero[py] end
  local a=initials[py:sub(1,2)] or py:sub(1,1)
  local b=py:sub(initials[py:sub(1,2)] and 3 or 2)
  if b=='ve' or b=='ue' then b=a:match('[nl]') and 've' or 'ue' end
  return a..(finals[b] or b)
end
-- Accept plain, numbered and diacritic pinyin comments, including
-- Wanxiang's optional semicolon-separated shape suffixes.
local accents={}
for _,pair in ipairs({'aāáǎà','eēéěè','iīíǐì','oōóǒò','uūúǔù','vǖǘǚǜü'}) do
  local i=0
  for _,cp in utf8.codes(pair:sub(2)) do
    i=i+1;accents[utf8.char(cp)]={pair:sub(1,1),i<=4 and tostring(i) or nil}
  end
end
local function pronunciation(comment)
  local py,tones,codes={},{},{}
  for token in comment:gmatch("[^%s']+") do
    local tone
    local str=token:match('^[^;]*'):lower():gsub(utf8.charpattern,function(ch)
      local a=accents[ch]
      if a then tone=a[2] or tone;return a[1] end
      if ch:match('[1-5]') then tone=ch end
      return ch:match('[a-z]') or ''
    end)
    if str~='' then
      py[#py+1]=str;tones[#py]=tone
      codes[#py]=token:lower():match('^[^;]*;(%l+)')
    end
  end
  return py,tones,codes
end
local function native_row(c,keys,filter,rank)
  local word=c.text
  if utf8.len(word)~=#keys then return end
  local py,native_tones,codes=pronunciation(c.comment)
  local i,d,t=0,'',''
  for _,cp in utf8.codes(word) do
    i=i+1;local k=keys[i];local ch=utf8.char(cp)
    local full=#k==2 and k or (#py==#keys and encode_syllable(py[i]) or k)
    if #full~=2 or not full:match('^%l%l$') then return end
    if #k==2 and full:match('^[jqxy]u$') and k:sub(2)=='v' then full=k end
    if full:sub(1,#k)~=k then return end
    local tones=(#py==#keys and native_tones[i]) or readings[ch..full] or ''
    local ask=filter:sub(i,i)
    if ask~='' and not tones:find(ask,1,true) then return end
    d=d..full;t=t..(ask~='' and ask or tones:sub(1,1)~='' and tones:sub(1,1) or '?')
  end
  -- Prefer the word's actual pronunciation over independent heteronyms.
  if not next(native_tones) then t=word_tones[word..d] or t end
  if t:sub(1,#filter)~=filter then return end
  return {w=word,d=d,t=t,host=true,codes=#py==#keys and codes or nil,combined=c.type=='sentence',rank=rank,full=#table.concat(keys)==2*#keys}
end
local function query(component,raw,seg,limit,accept)
  if not component then return end
  local span=Segment(0,#raw);span.tags=seg.tags
  local ok,result=pcall(function() return component:query(raw,span) end)
  if not ok or not result then return end
  local i=0
  for c in result:iter() do
    i=i+1
    if c._end==#raw and accept(c,i) then break end
    if i>=limit then break end
  end
end
local function extend(env,seg,input,normal,locked,base)
  local code,digits=input:match('^([a-z]+)([67890]*)$')
  if not env.tr or not code or #code>32 or env.engine.context:get_option(id..'_local') then return base end
  local len=#code;local filter=digits:gsub('.',tr)
  local main=locked or (normal and math.ceil(len/2)) or preferred[len] or math.ceil(len/2)
  local seen,all,phrases={},{},{}
  if not locked and digits=='' then
    query(env.ph,input,seg,8,function(c)
      if not seen[c.text] then
        seen[c.text]=true;phrases[#phrases+1]={w=c.text,custom=true,d=code,t='',full=false}
      end
    end)
  end
  local tried={}
  local function lookup_n(n)
    if not n or tried[n] or n>16 or n<1 or len<n or len>2*n or #filter>n then return end
    if not normal and not locked and not candidate_length(n,len) then return end
    if normal and #filter>0 and len~=2*n then return end
    tried[n]=true
    local keys={}
    for j=1,n do
      local k=normal and code:sub(j*2-1,j*2) or code:sub(j,j)..code:sub(j+n,j+n)
      if #k==2 and not syllables[k] then return end
      keys[j]=k
    end
    local raw=table.concat(keys,"'")
    query(env.tr,raw,seg,48,function(c,rank)
      if not seen[c.text] then
        local x=native_row(c,keys,filter,rank)
        if x then
          x.direct=normal
          if not normal then x.tier=n==main and 1 or 3 end
          seen[x.w]=true;all[#all+1]=x
        end
      end
      return #all>=48
    end)
  end
  if normal or locked then lookup_n(main)
  elseif digits~='' then lookup_n(math.ceil(len/2))
  else lookup_n(main);lookup_n(math.ceil(len/2));if len<=6 then lookup_n(len) end end
  if #all==0 and #phrases==0 then return base end
  local list,added={},{}
  local function put(x)
    if not added[x.w] then list[#list+1]=x;added[x.w]=true end
  end
  -- Preserve explicit pins and the familiar short-code head; native words
  -- and sentence results precede speculative local combinations.
  local head=base.list[1];local fixed=head and (head.pinned or head.learned)
  if fixed then put(head) end
  for _,x in ipairs(all) do if x.w==pins[input] then x.pinned=true;put(x) end end
  for _,x in ipairs(phrases) do put(x) end
  local start=1
  for i=1,math.min(2,#base.list) do
    local x=base.list[i]
    if x.combined or (x.direct and not normal) or (#x.t~=main and digits=='') then break end
    put(x);start=i+1
  end
  for _,x in ipairs(all) do if #x.t==main or digits~='' then put(x) end end
  for i=start,math.min(5,#base.list) do put(base.list[i]) end
  for _,x in ipairs(all) do put(x) end
  for i=math.max(start,6),#base.list do put(base.list[i]) end
  return {valid=#list>0,list=list}
end

-- Complete backfill is ambiguous: a speculative longer initials reading can
-- eclipse the exact n-syllable query. Ask the same host translator with n
-- fixed, without changing the input, the journal or the user's mode.
local function prefer_complete_backfill(env,seg,input,normal,v)
  local len=#input
  if normal or not env.tr or len<8 or len>32 or len%2~=0 or
      not input:match('^[a-z]+$') or env.engine.context:get_option(id..'_local') then return v end
  local n=math.floor(len/2)
  local head=v.list[1]
  if head and (head.pinned or head.learned or head.custom or head.host and head.full
      or (not head.combined and not head.host and not head.direct)) then return v end
  local pairs2={}
  for i=1,n do
    local pair=input:sub(i,i)..input:sub(n+i,n+i)
    if not syllables[pair] then return v end
    pairs2[i]=pair
  end
  local expected=table.concat(pairs2)
  local exact=extend(env,seg,input,false,n,{valid=false,list={}})
  local list,seen={},{}
  for _,x in ipairs(exact.list) do
    if x.host and x.full and x.d==expected and not seen[x.w] then
      list[#list+1]=x;seen[x.w]=true
      if #list>=2 then break end
    end
  end
  if #list==0 then return v end
  for _,x in ipairs(v.list) do
    if not seen[x.w] then list[#list+1]=x;seen[x.w]=true end
  end
  return {valid=true,list=list}
end
local function candidate_comment(x)
  if x.fuzzy then return '模糊 '..(x.host and '宿主 ' or x.combined and '组 ' or '')..x.d..' '..x.t end
  if x.custom then return '短语' end
  if x.host then return (x.pinned and '★ ' or '')..'宿主 '..x.d..' '..x.t end
  return (x.pinned and '★ ' or '')..(x.combined and '组 ' or '')..x.d..' '..x.t
end
local context_key=id..'_context'
local previous_key=id..'_pair'
local function can_learn(ctx)
  return not ctx:get_option(id..'_private') and not ctx:get_option('_cyime_incognito') and not ctx:get_option('private_mode') and not ctx:get_option('_no_learning')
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
local function learn(ctx,env,x)
  local slot=prefix_id[x.w]
  if slot and enabled(ctx) then ctx:set_property(previous_key,os.time()..':'..slot) end
  if x.combined then save('W '..x.d..' '..x.t..' '..x.w) end
  save('L '..x.d..' '..x.t..' '..x.w)
  env.recent={env.recent[2] or false,x}
end
-- Persist explicit choices only. Host privacy flags and ASCII mode belong to
-- the frontend. Never rewrite the imported settings or store compositions.
local sessions=setmetatable({}, {__mode='k'})
local fuzzy_key,second_key=id..'_fuzzy',id..'_second_aux'
local pure_key=id..'_pure_first'
local options={[mode_key]=false,[context_key]=true,[id..'_private']=false,
  [id..'_manual']=false,[id..'_local']=false,[fuzzy_key]=false,[second_key]=false}
local saved,source={},nil
local function persist_options()
  local rows={}
  for k,v in pairs(saved) do rows[#rows+1]=k..(v and ' 1' or ' 0') end
  if saved[fuzzy_key]~=nil and source then rows[#rows+1]='cy_fuzzy_source '..source end
  table.sort(rows)
  local f=io.open(root..'options.txt','w')
  local ok=f and f:write(table.concat(rows,'\n'),'\n')
  if f then ok=f:close() and ok end
  if not ok then log.error(id..': cannot save options.txt') end
end
local function remember(ctx,name)
  local value=ctx:get_option(name)
  if saved[name]==value then return end
  saved[name]=value;persist_options()
  for other in pairs(sessions) do
    local target=other.engine.context
    if target:get_option(name)~=value then target:set_option(name,value) end
  end
end
-- A context owns its edit journal. Only the initial spelling is kept in
-- ctx.input; never encode cursor movements or partial choices as fake keys.
local journal=id..'_journal'
local actions={
  lock='! Tab',segment='@ Shift+Tab',extend='+',prev='( [',next=') ]',first='{',last='}',
  tone1="'",tone2=';',tone3='/',tone4='.',tone5=',',
  width1='6',width2='7',width3='8',shrink='9',grow='0',
  mode='Ctrl+\\',join='Ctrl+j',pin='Ctrl+;',pagePrev='- PageUp',pageNext='= PageDown',
  pick1='1',pick2='2',pick3='3',pick4='4',pick5='5',confirm='Space',raw='Enter ~',
  undo='BackSpace',cancel='Escape',up='Up',down='Down'
}
local keys={}
local named={[32]='Space',[65289]='Tab',[65056]='Shift+Tab',[65288]='BackSpace',[65293]='Enter',
 [65307]='Escape',[65362]='Up',[65364]='Down',[65365]='PageUp',[65366]='PageDown'}
for n=1,12 do named[65469+n]='F'..n end
local special={};for _,s in pairs(named) do special[s]=true end
local function half(k)
  if k>=0xff01 and k<=0xff5e then return string.char(k-0xfee0) end
  if k==0x3002 then return '.' end
end
local function normalize(s)
  return (s:gsub(utf8.charpattern,function(ch) return half(utf8.codepoint(ch)) or ch end))
end
local function allowed(k)
  local key=k:gsub('^Ctrl%+',''):gsub('^Alt%+',''):gsub('^Shift%+','')
  return special[key] or key:match('^%p$') or key:match('^%d$') or
    (key:match('^%l$') and (k:match('^Ctrl%+') or k:match('^Alt%+')))
end
local fuzzy,correction={},{}
-- Read only complete managed sections. Never execute YAML, mutate the host,
-- or infer enabled correction from an unrelated customization.
local spell_rules={
  {'z_zh','^zh/z/'},{'c_ch','^ch/c/'},{'s_sh','^sh/s/'},
  {'n_l','^n/l/'},{'f_h','^f/h/'},{'r_l','^r/l/'},
  {'an_ang','(^|[^iu])ang$/$1an/'},{'en_eng','eng$/en/'},{'in_ing','ing$/in/'},
  {'ian_iang','iang$/ian/'},{'uan_uang','uang$/uan/'}
}
local function managed(schema)
  local file=io.open(rime_api.get_user_data_dir()..'/'..schema..'.custom.yaml','r')
  if not file then return end
  local block,complete
  for line in file:lines() do
    line=line:gsub('^\239\187\191',''):match('^%s*(.-)%s*$')
    if line=='# BEGIN CYIME SPELLING' then block={}
    elseif block and line=='# END CYIME SPELLING' then complete=block;break
    elseif block and #block<4096 and line:sub(1,1)~='#' then block[#block+1]=line end
  end
  file:close()
  if not complete then return end
  local groups,off={},{}
  local correction_on,marked,in_algebra
  for _,line in ipairs(complete) do
    if line:match('^%-') then
      if in_algebra then
        local item=line:sub(2):match('^%s*(.-)%s*$'):gsub('["\']','')
        for _,rule in ipairs(spell_rules) do
          if item=='fuzz/'..rule[2] or item=='derive/'..rule[2] then groups[rule[1]]=true end
        end
      end
    else
      local key,value=line:gsub('["\']',''):match('^(%S-):%s*(.-)%s*$')
      in_algebra=key=='speller/algebra'
      if key=='translator/cyime_user_fuzzy' then marked=value=='true'
      elseif key=='translator/enable_correction' then correction_on=value=='true'
      elseif key=='translator/cyime_transposition_correction' and value=='false' or key=='cyime_edit_schema' and value=='' then off.transpose=true
      elseif key=='translator/cyime_extra_letter_correction' and value=='false' then off.extra=true
      elseif key=='translator/cyime_doubled_letter_correction' and value=='false' or key=='cyime_omission_schema' and value=='' then off.missing=true end
    end
  end
  if marked==false then groups={} end
  return {groups=groups,off=off,correction=correction_on,marked=marked}
end
local backspace_undo=false
local phone={}
local schemeTitle='循道码'
do
local actionNames={"lock","segment","extend","prev","next","first","last","tone1","tone2","tone3","tone4","tone5","width1","width2","width3","shrink","grow","mode","join","pin","pagePrev","pageNext","pick1","pick2","pick3","pick4","pick5","confirm","raw","undo","cancel","up","down"}
local titles={"锁定声母","分段","追加声母","前一位","后一位","取首字","取尾字","一声","二声","三声","四声","轻声","一字","两字","三字","缩小范围","扩大范围","切换模式","合词","固定候选","上页","下页","选一","选二","选三","选四","选五","确认","原码","退格","取消","上候选","下候选"}
local symbols={"1","2","3","4","5","6","7","8","9","0","!","@","+","'",";","/",".",",","[","]","(",")","-","=","{","}","~","%","#","$","&","*","?","^","<",">",":","|","_","\"","\\","`"}
-- Wire v1: a single edit, three base-26 letters plus a check letter.
-- Operation 0 restores the user's imported bindings. Index 0 clears one override.
local function letter(n) return string.char(97+n%26) end
local function encode(a,b)
  local v=a*64+b
  local x,y,z=math.floor(v/676),math.floor(v/26)%26,v%26
  return 'mpe'..letter(x)..letter(y)..letter(z)..letter(11+3*x+5*y+7*z)
end

  local base,edits,suspended,digital={},{},{},{}
  -- v1 numeric rows remain shared. D rows shadow one action only in digit mode.
  -- A string is an explicit list, including the empty list (not a reset).
  local function copy(t)
    local out={};for k,v in pairs(t) do out[k]=v end;return out
  end
  local function effective(change,force,overlay)
    local work=copy(change)
    if force then for i,v in pairs(overlay) do work[i]=v end end
    return work
  end
  local file=rime_api.get_user_data_dir()..'/'..id..'.pe-bindings.txt'
  -- Keep both the imported settings and the user's overrides intact.
  local toneFile=root..'digit-mode.txt'
  local forceDigits=false
  local function tonePair(a) return a:match('^tone%d$') or a:match('^pick%d$') end
  local function merge(change,force)
    local map,owners={},{}
    for i,a in ipairs(actionNames) do
      local value=type(change[i])=='string' and change[i] or symbols[change[i]] or base[a] or actions[a]
      if force and tonePair(a) then
        local digit=a:sub(-1);value=a:match('^tone') and digit or 'Ctrl+'..digit
      end
      for k in value:gmatch('%S+') do
        if map[k] then return nil,k..' 冲突：'..owners[k]..' / '..titles[i],map[k],a end
        map[k]=a;owners[k]=titles[i]
      end
    end
    return map
  end
  -- Keep stale overrides on disk. Suspend only the entries implicated in
  -- a collision, then check again in case a restored default has an owner.
  local function resolve(change,force,skip)
    local work,held={},{}
    for i,k in pairs(change) do
      if skip and skip[i] then held[i]=true else work[i]=k end
    end
    for pass=1,#actionNames+1 do
      local map,err,left,right=merge(work,force)
      if map then return map,nil,held,work end
      local changed=false
      for i,a in ipairs(actionNames) do
        if work[i] and (a==left or a==right) and not (force and tonePair(a)) then
          work[i]=nil;held[i]=true;changed=true
        end
      end
      if not changed then return nil,err end
    end
    return nil,'绑定未收敛'
  end
  local function loadMap(change,force,overlay)
    local map,err,held=resolve(change,false)
    if not map or not force then return map,err,held end
    local skip=copy(held)
    for i in pairs(overlay) do skip[i]=nil end
    return resolve(effective(change,true,overlay),true,skip)
  end
  local function warning(held)
    local labels={}
    for i,name in ipairs(titles) do if held[i] then labels[#labels+1]=name end end
    return #labels>0 and (' · 暂停冲突项：'..table.concat(labels,'、')) or ''
  end
  function phone.load(initial)
    base=initial; edits={};digital={};suspended={};phone.blocked=nil
    local f=io.open(file,'rb')
    if f then
      for line in f:lines() do
        local i,k=line:match('^(%d+) (%d+)%s*$')
        if i then
          i,k=tonumber(i),tonumber(k)
          if not actionNames[i] or not symbols[k] or edits[i] then phone.blocked='配置损坏';break end
          edits[i]=k
        else
          local scope,num,list=line:match('^([SD]) (%d+):(.*)$')
          local dest=scope=='D' and digital or edits
          i=tonumber(num)
          if not actionNames[i] or dest[i] or (scope=='D' and tonePair(actionNames[i])) then phone.blocked='配置损坏';break end
          local seen,values={},{}
          for key in list:gmatch('%S+') do
            if not allowed(key) or seen[key] or (actionNames[i]:match('^tone') and key:match('^[67890]$')) then phone.blocked='配置损坏';break end
            seen[key]=true;values[#values+1]=key
          end
          if phone.blocked then break end
          dest[i]=table.concat(values,' ')
        end
      end
      f:close()
    end
    local mode=io.open(toneFile,'rb')
    forceDigits=mode and mode:read(1)=='1' or false
    if mode then mode:close() end
    local map,err,held=loadMap(edits,forceDigits,digital)
    if not map and forceDigits then forceDigits=false;map,err,held=loadMap(edits,false,digital) end
    phone.blocked=phone.blocked or err
    if not phone.blocked then keys=map;suspended=held end
  end
  local function saveVerified(file,body)
    local tmp=file..'.new'
    local f=io.open(tmp,'wb');if not f then return false end
    local written=f:write(body);if not f:close() or not written then return false end
    f=io.open(tmp,'rb');if not f then return false end
    local verify=f:read('*a');f:close();if verify~=body then return false end
    if os.rename(tmp,file) then return true end
    if package.config:sub(1,1)~='\\' then return false end
    local old=file..'.previous';os.remove(old)
    if not os.rename(file,old) then return false end
    if os.rename(tmp,file) then return true end
    os.rename(old,file);return false
  end
  local function saveEdits(change,overlay)
    local rows={}
    for i=1,#actionNames do
      local v=change[i]
      if type(v)=='number' then rows[#rows+1]=i..' '..v..'\n'
      elseif v then rows[#rows+1]='S '..i..':'..v..'\n' end
      if overlay[i] then rows[#rows+1]='D '..i..':'..overlay[i]..'\n' end
    end
    return saveVerified(file,table.concat(rows))
  end
  local loadedVersion='0.1.9' -- actual Lua build, independent of host metadata
  local function decode(s)
    if s=='mpeinfo' then return -4,0 end
    if s=='mpepure' then return -3,0 end
    if s=='mpetone' then return -1,0 end
    if s=='mpeview' then return -2,1 end
    local a,b=s:match('^mpek([ab])([a-z])u$')
    if a then local n=(a:byte()-97)*26+b:byte()-96;if titles[n] then return -2,n end end
    if #s~=7 or s:sub(1,3)~='mpe' or not s:match('^%l+$') then return end
    local v=(s:byte(4)-97)*676+(s:byte(5)-97)*26+s:byte(6)-97
    local i,k=math.floor(v/64),v%64
    if encode(i,k)==s and (v==0 or (actionNames[i] and (symbols[k] or k==0))) then return i,k end
  end
  local state=id..'_status'
  local cursor=state..'_cursor'
  local function listFor(i)
    local list={}
    for key,a in pairs(keys) do if a==actionNames[i] then list[#list+1]=key end end
    table.sort(list);return list
  end
  local function label(k) return k==',' and '，(,)' or k=='.' and '。(.)' or k end
  local function selection(ctx,start)
    local a,b,c=(ctx:get_property(cursor) or ''):match('^(%d+):(%d+):(.*)$')
    local i,j=tonumber(a) or start,tonumber(b) or 1
    local list=listFor(i)
    return i,j,list,c or ''
  end
  local function view(ctx,start)
    local i,j,list,pending=selection(ctx,start)
    local key=list[j];local title=titles[i]
    if pending~='' then return '解绑 '..title..' '..label(pending)..'？y是 n否' end
    local page={}
    for n,v in ipairs(list) do page[n]=n==j and '〔'..label(v)..'〕' or label(v) end
    local text=table.concat(page,' ')
    if #text>23 and key then text=j..'/'..#list..' 〔'..label(key)..'〕' end
    local fixed=forceDigits and tonePair(actionNames[i])
    return title..' '..(key and text or '未绑定')..(fixed and ' · 数字预设' or key and ' x解绑' or '')..' · ad换项 ws选键 n退出'
  end
  function phone.render(ctx,input,seg)
    if input~=ctx.input then return false end
    local i,k=decode(input);if not i then return false end
    local msg=ctx:get_property(state) or ''
    if i==-4 then msg=schemeTitle..' '..loadedVersion..' 正式版 · Lua · n退出' end
    if msg=='' and i==-3 then
      msg=(ctx:get_option(pure_key) and '临时切至声韵优先' or '临时切至纯简拼优先')..' · y 确认 n 取消'
    end
    if msg=='' and i==-2 then msg=view(ctx,k) end
    if msg=='' then
      local action=i==-1 and (forceDigits and '恢复原键位' or '启用 1–5 补调') or
        (i==0 and '撤销全部改键' or titles[i]..' → '..(symbols[k] and label(symbols[k]) or '还原'))
      local owner=keys[symbols[k]]
      if i>0 and owner and owner~=actionNames[i] then
        for n,name in ipairs(actionNames) do if name==owner then action=label(symbols[k])..' 已属'..titles[n]..' · 先解绑';break end end
      end
      msg=action..' · '..schemeTitle..warning(suspended)..' · y 确认 n 取消'
    end
    -- Present the instruction in a non-committing partial candidate. Do not
    -- rely on optional comments. Mirror the notice in preedit as well.
    local notice=Candidate(id..'_notice',seg.start,seg._end-1,msg,'')
    -- The last key is appended by Rime for this non-committing partial candidate.
    notice.preedit=msg..' · '..input:sub(1,-2)
    yield(notice);return true
  end
  function phone.process(ctx,s,key)
    local i,k=decode(s);if not i then return false end
    if (ctx:get_property(state) or '')~='' then ctx:clear();return true end
    local function finish(msg) ctx:set_property(state,msg..' · 退格退出');ctx:refresh_non_confirmed_composition();return true end
    if key=='n' or key=='Escape' or key=='BackSpace' or key=='Space' or key=='Enter' then ctx:clear();return true end
    if i==-4 then return true end -- read-only; never confirm a change
    if i==-3 then
      if key~='y' then return true end
      local value=not ctx:get_option(pure_key)
      ctx:set_option(pure_key,value)
      return finish((value and '纯简拼优先' or '声韵优先')..' · 临时，常用请在方案菜单设置')
    end
    local removal
    if i==-2 then
      local n,j,list,pending=selection(ctx,k)
      local function show(a,b,c)
        ctx:set_property(cursor,a..':'..b..':'..(c or ''));ctx:refresh_non_confirmed_composition();return true
      end
      if pending~='' then
        if key~='y' then return true end
        if list[j]~=pending then return finish('键位已变化，请重查') end
        table.remove(list,j);removal=table.concat(list,' ');i=n;k=0
      elseif key=='a' or key=='d' then return show((n-1+(key=='a' and -1 or 1))%#titles+1,1)
      elseif #list>0 and (key=='w' or key=='s') then return show(n,(j-1+(key=='w' and -1 or 1))%#list+1)
      elseif key=='x' and list[j] then
        if forceDigits and tonePair(actionNames[n]) then return finish('数字预设，先切回普通模式') end
        return show(n,j,list[j])
      else return true end
    elseif key~='y' then return false end
    if phone.blocked then return finish(phone.blocked..'，未写入') end
    if i==-1 then
      local map,err,held=loadMap(edits,not forceDigits,digital);if not map then return finish(err) end
      for n in pairs(held) do
        if not suspended[n] then return finish('数字补调与'..titles[n]..'冲突，请先还原该项') end
      end
      local ok,done=pcall(saveVerified,toneFile,forceDigits and '0' or '1')
      if not ok or not done then return finish('未保存，检查写入权限') end
      forceDigits=not forceDigits;keys=map;suspended=held
      return finish((forceDigits and '已启用 1–5 补调' or '已恢复原键位')..warning(held))
    end
    local nextEdit,overlay={},{}
    if i~=0 then
      nextEdit,overlay=copy(edits),copy(digital)
      local name=actionNames[i]
      if forceDigits and tonePair(name) and k~=0 then return finish('先用 mpetone 恢复原键位') end
      if k>0 and k<=10 and (name=='mode' or name=='join' or (k>=6 and name:match('^tone'))) then return finish('不支持该数字') end
      -- An ordinary v1 edit remains shared unless the requested key is
      -- released only in digit mode, or this action already has a D layer.
      local normal,_,normalHeld=loadMap(edits,false,digital)
      local owner=normal and normal[symbols[k]]
      local scoped=forceDigits and (digital[i] or (owner and owner~=name and tonePair(owner)) or normalHeld and normalHeld[i] and not suspended[i])
      local dest=scoped and overlay or nextEdit
      if removal then dest[i]=removal
      elseif k==0 then dest[i]=nil
      elseif scoped then dest[i]=symbols[k]
      else dest[i]=k end
    end
    local map,err,held=loadMap(nextEdit,forceDigits,overlay)
    if not map then return finish(err) end
    for n in pairs(held) do
      if not suspended[n] or n==i then
        local _,why=merge(effective(nextEdit,forceDigits,overlay),forceDigits)
        return finish(why or ('按键冲突：'..titles[n]))
      end
    end
    if i>0 and k>0 and map[symbols[k]]~=actionNames[i] then return finish('按键冲突，未保存') end
    if forceDigits then
      local _,why,before=loadMap(edits,false,digital)
      local normal,err,after=loadMap(nextEdit,false,overlay)
      if not normal then return finish(err) end
      for n in pairs(after) do if not before[n] then return finish('普通模式冲突：'..titles[n]) end end
    end
    local ok,done=pcall(saveEdits,nextEdit,overlay);if not ok or not done then return finish('未保存，检查写入权限') end
    edits=nextEdit;digital=overlay;keys=map;suspended=held;phone.blocked=nil
    return finish((removal and '已解绑' or '已应用')..(overlay[i] and ' · 仅数字模式' or '')..warning(held))
  end
  function phone.clear(ctx)
    for _,k in ipairs({state,cursor}) do if (ctx:get_property(k) or '')~='' then ctx:set_property(k,'') end end
  end
end

local function configure()
  backspace_undo=false
  local custom,table_aux,second={},{},false
  fuzzy,correction={},{}
  local follow,manual=true,{}
  local function change_rules(a,values)
    local group={}
    for key in values:gmatch('%S+') do group[key]=true end
    if a=='fuzzy' then fuzzy=group else correction=group end
  end
  lines('settings.txt',function(line)
    line=line:gsub('^\239\187\191','')
    local a,b,c=line:match('^%s*(%S+)%s+(%S+)%s*(.-)%s*$')
    if a=='cy_follow' then follow=b~='0'
    elseif a=='fuzzy' or a=='correction' then manual[a]=true;change_rules(a,b..' '..c)
    elseif a=='key' and actions[b] then custom[b]=normalize(c)
    elseif a=='backspace_undo' then backspace_undo=b=='1'
    elseif a=='second_aux' then second=b=='1'
    elseif a=='aux' and utf8.len(b)==1 and c:match('^[a-zA-Z]+$') then
      add_shape(table_aux,b,c)
    end
  end)
  local previous_source=source
  source=nil
  if mobile and follow then
    -- CyIME keeps separate double-pinyin and full-pinyin rules. Full pinyin may
    -- still have fuzzy groups when the separate double-pinyin switch is off.
    local specific,fly,ice=managed('double_pinyin_shoudao'),managed('double_pinyin_flypy'),managed('rime_ice')
    local dp=specific or fly
    if not manual.fuzzy then
      local own=managed(id..'_std')
      local rules=own or dp
      if rules then fuzzy=rules.groups end
      source='cy:'
    end
    if not manual.correction then
      local enabled=dp and dp.correction
      if enabled==nil and fly then enabled=fly.correction end
      if enabled==nil and ice then enabled=ice.correction end
      if enabled then
        correction.neighbor=true
        for _,kind in ipairs({'transpose','missing','extra'}) do
          if not ((ice and ice.off[kind]) or (dp and dp.off[kind])) then correction[kind]=true end
        end
      end
    end
    lines('host.txt',function(line)
      local a,v=line:match('^%s*(%S+)%s*(.*)$')
      if (a=='fuzzy' or a=='correction') and not manual[a] then
        change_rules(a,v);if a=='fuzzy' then source=nil end
      end
    end)
  end
  -- Migrate the old default without disabling unrelated custom bindings.
  if not custom.raw then
    if custom.confirm=='Space Enter' then custom.confirm='Space' end
    local assigned={}
    for _,list in pairs(custom) do for key in list:gmatch('%S+') do assigned[key]=true end end
    custom.raw=(assigned.Enter and '' or 'Enter ')..(assigned['~'] and '' or '~')
  end
  local function bind(overrides)
    local out={}
    for action,defaults in pairs(actions) do
      for k in (overrides[action] or defaults):gmatch('%S+') do
        if out[k] or not allowed(k) then return end
        if action:match('^tone') and k:match('^[67890]$') then return end
        out[k]=action
      end
    end
    return out
  end
  if not bind(custom) then custom={} end
  keys=bind(custom);aux=table_aux;phone.load(custom)
  options[second_key]=second;options[fuzzy_key]=next(fuzzy)~=nil
  -- A local toggle survives switching schemes and restarting under the
  -- same host rules. A changed host group set supersedes that override.
  if source then
    for _,rule in ipairs(spell_rules) do
      if fuzzy[rule[1]] then source=source..rule[1]..',' end
    end
  end
  local last_source
  lines('options.txt',function(line)
    last_source=line:match('^cy_fuzzy_source (%S+)%s*$') or last_source
    local name,value=line:match('^(%w[%w_]*) ([01])%s*$')
    if options[name]~=nil then saved[name]=value=='1' end
  end)
  if source and saved[fuzzy_key]~=nil and last_source~=source and (last_source or next(fuzzy)) then
    saved[fuzzy_key]=nil;persist_options()
  end
  if not next(fuzzy) then fuzzy={z_zh=true,c_ch=true,s_sh=true} end
  if previous_source~=source then
    local active=saved[fuzzy_key];if active==nil then active=options[fuzzy_key] end
    for other in pairs(sessions) do
      local ctx=other.engine.context
      if ctx:get_option(fuzzy_key)~=active then
        other.following=true;ctx:set_option(fuzzy_key,active);other.following=nil
      elseif ctx.input~='' then ctx:refresh_non_confirmed_composition() end
    end
  end
end
local shifted={}
for i=1,21 do shifted[("`1234567890-=[]\\;',./"):sub(i,i)]=('~!@#$%^&*()_+{}|:"<>?'):sub(i,i) end
local function symbol(key)
  local k=key.keycode;local s=named[k]
  -- Bare X11 keysyms overlap fullwidth ASCII. Keep Compose (FF20),
  -- Hangul candidate keys (FF3B/FF3D), arrows and editing keys native.
  -- Explicit Unicode keysyms and configuration text are unambiguous.
  if k>=0x1000000 then s=half(k-0x1000000)
  elseif k>=33 and k<=126 then s=string.char(k)
  elseif k==0x3002 or (k>=0xff01 and k<=0xff07) or k==0xff0c or k==0xff0e or k==0xff0f
    or k==0xff1a or (k>=0xff1c and k<=0xff1f) or (k>=0xff5b and k<=0xff5e) then s=half(k) end
  if not s then return end
  local modifier=(key:ctrl() and 'Ctrl+' or '')..(key:alt() and 'Alt+' or '')
  local shift=key:shift()
  if s=='Shift+Tab' then shift=true;s='Tab' end
  if #s==1 then
    if s:match('^%a$') then
      if modifier=='' then return shift and s:upper() or s end
      s=s:lower()
    else
      if shift then s=shifted[s] or s end
      shift=false
    end
  end
  return modifier..(shift and 'Shift+' or '')..s
end
-- Preserve the spelling that generated each canonical tone suffix. This
-- is display-independent and belongs to this context, not the Lua module.
local raw_tones=id..'_literal_tones'
local function literal(ctx,s)
  -- After a tone the user may keep typing without locking. Preserve the
  -- original tone punctuation even when the digits are no longer a suffix.
  local typed=ctx:get_property(raw_tones) or ''
  local i=0
  return (s:gsub('[67890]',function(digit)
    i=i+1
    local actual=typed:sub(i,i)
    local n=tonumber(tr[digit])
    return actual~='' and actual or ("';/.,"):sub(n,n)
  end))
end
local function reset(ctx) if (ctx:get_property(journal) or '')~='' then ctx:set_property(journal,'') end end
local function base_edit(s,normal,locked)
  local raw,digits=s:match('^(%l+)([67890]*)$')
  if not raw then return end
  local n=locked and #raw or math.ceil(#raw/2)
  if n>EDIT_LIMIT or #digits>n then return end
  local p={s=s,i=1,r={},t={},a={},w='',d='',tones='',normal=normal and not locked}
  p.initial=p.normal and split_direct(raw) or raw:sub(1,n)
  for j=1,n do
    local pos=p.normal and j*2-1 or j
    local r=p.normal and raw:sub(pos+1,pos+1) or raw:sub(n+j,n+j)
    p.r[j],p.t[j],p.a[j]=r,tr[digits:sub(j,j)] or '',''
  end
  return p
end
-- One origin per typed byte lets edits remove a tone or an auxiliary
-- out of order, without rebuilding the spelling from the displayed slots.
local function origins(p)
  local map={};local n=#p.initial;local len=#p.s:match('^%l+')
  for i=1,n do
    map[p.normal and i*2-1 or i]='i'..i
    if p.r[i]~='' then map[p.normal and i*2 or n+i]='r'..i end
    if p.t[i]~='' then map[len+i]='t'..i end
  end
  return map
end
-- Mutable initials are journal events. Other slots keep all their annotations.
local function initial_event(p,v)
  local first=#p.tones+1
  local i=p.i; local n=#p.initial
  if i<first or i>n then return end
  local op=v:sub(1,1);local ch=v:sub(2,2)
  p.pending=nil;p.aux_input=false;p.extending=false
  if op=='T' then
    if p.edit_initial and p.initial_changed then
      -- Resume backfill from the first remaining gap, not the last replacement.
      for index=first,n do if p.r[index]=='' then p.i=index;break end end
    end
    p.initial_changed=false;p.edit_initial=not p.edit_initial;p.insert_initial=false;return
  end
  if op=='I' then p.insert_initial=not p.insert_initial;return end
  if not p.edit_initial then return end
  if op=='D' and first==n then return end
  if op~='D' and not ch:match('^%l$') then return end
  if op=='A' then i=i+1 end
  local add=op=='A' or op=='P'
  if add and n>=2048 then return end
  local raw,marks={},{};local inserted=false
  local function emit(letter,mark) raw[#raw+1]=letter;marks[#marks+1]=mark end
  for j,mark in ipairs(p.map) do
    local field,index=mark:match('^([irat])(%d+)$');index=tonumber(index)
    local letter=p.raw:sub(j,j)
    if add and field=='i' and index==i then emit(ch,'i'..i);inserted=true end
    if op=='D' and index==i then
      -- Remove annotations of this slot only.
    else
      if op=='R' and field=='i' and index==i then letter=letter:match('%u') and ch:upper() or ch end
      if index and index>=i then
        if add then mark=field..(index+1) elseif op=='D' then mark=field..(index-1) end
      end
      emit(letter,mark)
      if add and i==n+1 and field=='i' and index==n then emit(ch,'i'..i);inserted=true end
    end
  end
  if add and not inserted then return end
  if add then
    p.initial=p.initial:sub(1,i-1)..ch..p.initial:sub(i)
    for _,slots in ipairs({p.r,p.t,p.a}) do table.insert(slots,i,'') end
  elseif op=='D' then
    p.initial=p.initial:sub(1,i-1)..p.initial:sub(i+1)
    for _,slots in ipairs({p.r,p.t,p.a}) do table.remove(slots,i) end
  else p.initial=p.initial:sub(1,i-1)..ch..p.initial:sub(i+1) end
  p.initial_changed=true
  p.i=math.min(i,#p.initial);p.insert_initial=false;p.raw=table.concat(raw);p.map=marks
  if p.width then p.width=math.min(p.width,#p.initial-first+1) end
end
local function replay(s,normal,history,original)
  if not history or history=='' then return end
  local saved,kind,events=history:match('^(%l+[67890]*):([LBP]):(.*)$')
  if saved~=s then return end
  local p=base_edit(s,normal,kind~='P');if not p then return end
  p.kind,p.history,p.raw=kind,history,original or s
  p.map=origins(p)
  if kind=='B' then p.raw=s:sub(1,-2)..s:sub(-1):upper() end
  p.pending=kind=='B' and s or nil
  for e in events:gmatch('[^|]+') do
    local v=e:sub(2);local a=e:sub(1,1)
    if a=='D' then
      local field,idx=v:match('^([art])(%d+)$');local i=tonumber(idx)
      if not i or not p[field][i] then return end
      for j=#p.map,1,-1 do
        if p.map[j]==v then
          p.raw=p.raw:sub(1,j-1)..p.raw:sub(j+1)
          table.remove(p.map,j);break
        end
      end
      p[field][i]=p[field][i]:sub(1,-2);p.i=i
    elseif a=='B' then p.raw=p.raw..v:upper()
    elseif a=='I' then p.raw=p.raw..v;v=v:lower()
    elseif a=='X' then p.raw=p.raw..v
    elseif a=='a' or a=='r' or a=='t' then
      p.map[#p.map+1]=a..v:match('^(%d+):')
      local token=v:match(':(.+)$')
      local actual=token:match('~(%d+)$')
      if actual then v=v:gsub('~%d+$','');p.raw=p.raw..string.char(tonumber(actual))
      else p.raw=p.raw..(a=='t' and ("';/.,"):sub(tonumber(token),tonumber(token)) or token) end
    end
    if p.pending then
      if a=='r' or a=='X' then p.pending=p.pending..v:sub(-1)
      elseif a=='B' then
        local letters=p.pending..v
        local typed=p.raw
        p=base_edit(letters,false,true);p.raw=typed;p.map=origins(p)
        p.kind,p.history,p.s,p.pending=kind,history,s,letters
      else p.pending=nil end
    end
    if a=='M' or a=='C' or a=='E' or a=='S' then p.aux_input=false end
    if a=='R' then p.raw=v:gsub('%d%d%d',function(n) return string.char(tonumber(n)) end)
    elseif a=='J' then initial_event(p,v)
    elseif a=='O' then p.map={};for tag in v:gmatch('[iratx]%d+') do p.map[#p.map+1]=tag end
    elseif a=='X' then p.map[#p.map+1]='x0'
    elseif a=='E' then p.extending=not p.extending;p.append_start=#p.initial+1
    elseif a=='I' then
      p.initial=p.initial..v;p.map[#p.map+1]='i'..#p.initial
      local j=#p.initial;p.r[j],p.t[j],p.a[j]='','','';p.i=p.append_start
    elseif a=='S' then p.segment=not p.segment;p.width=nil;p.i=#p.tones+1;p.edit_initial=false;p.insert_initial=false
    elseif a=='A' then p.aux_input=not p.aux_input
    elseif a=='M' then p.i=tonumber(v)
    elseif a=='W' then p.width=tonumber(v)
    elseif a=='C' then
      local d,t,w=v:match('^(%l+) ([1-5?]+) (.+)$')
      if not d then return end
      p.w,p.d,p.tones=p.w..w,p.d..d,p.tones..t
      p.i=#p.tones+1;p.width=nil;p.extending=false
    elseif a=='r' or a=='t' or a=='a' then
      local i,b=v:match('^(%d+):(.+)$');p.i=tonumber(i)
      p[a][p.i]=b
    end
  end
  return p
end
local function current(ctx)
  local s=ctx.input
  return replay(s,ctx:get_option(mode_key),ctx:get_property(journal),s:find('%d') and literal(ctx,s) or nil)
end
local function show(ctx,h)
  ctx:set_property(journal,h or '');ctx:refresh_non_confirmed_composition()
end
local function apply_event(ctx,p,event)
  if #p.history<131072 then show(ctx,p.history..'|'..event) end
end
local function span_display(p,width)
  local out={};local begin=#p.tones+1
  local lo,hi=begin,#p.initial
  if #p.initial-begin>12 then lo=math.max(begin,p.i-3);hi=math.min(#p.initial,lo+8) end
  if lo>begin then out[1]='…' end
  for j=lo,hi do
    local part=p.initial:sub(j,j)..p.r[j]..p.t[j]..p.a[j]:upper()
    if j==p.i then part='〔'..part..(p.aux_input and '·辅' or '')..'〕' end
    if p.segment and j==begin then part='〈'..part end
    if p.segment and j==begin+width-1 then part=part..'〉' end
    out[#out+1]=part
  end
  if hi<#p.initial then out[#out+1]='…' end
  local done=utf8.len(p.w)>8 and ('…'..p.w:sub(utf8.offset(p.w,-4))) or p.w
  return (p.edit_initial and (p.insert_initial and '插入声母 ' or '编辑声母 ') or '')..done..table.concat(out,' ')..(p.extending and ' 追加声母' or '')..(p.segment and (' 分段 '..begin..'–'..(begin+width-1)) or (' 锁'..#p.initial..'字'))
end
-- Match each sparse slot before pruning the beam, not just the first page.
local function collect(p,width,env,seg,s,r,offer_word,variant,host,compose)
  local first=#p.tones+1
  local raw,finals,tones={},'',''
  for j=1,width do
    local i=first+j-1;raw[j]=s:sub(j,j)..r:sub(j,j):gsub('_','')
    if #finals==j-1 and r:sub(j,j)~='_' then finals=finals..r:sub(j,j) end
    if #tones==j-1 then tones=tones..p.t[i] end
  end
  local function accept(x,offset)
    local i=first+(offset or 1)-1;local k=0
    for _,cp in utf8.codes(x.w) do
      k=k+1
      local final=r:sub(i-first+1,i-first+1)
      if not p.r[i] or (final~='_' and final~=x.d:sub(k*2,k*2)) or (p.t[i]~='' and p.t[i]~=x.t:sub(k,k)) then return false end
      if p.a[i]~='' and not shape_matches(utf8.char(cp),p.a[i],x.codes and x.codes[k]) then return false end
      i=i+1
    end
    return true
  end
  local function offer(x)
    if #x.t~=width or not accept(x) then return end
    x.score=x.score or 0
    if not variant and x.w==(pins[s..finals] or defaults[s..finals]) then x.score=x.score+100;x.pinned=true end
    x.fuzzy=variant;offer_word(x)
  end
  matches('R',width,s..finals,tones,offer)
  if first==1 and p.segment and #finals==width and can_learn(env.engine.context) then
    for _,h in ipairs(split_hints[s..finals] or {}) do
      offer({w=h.w,d=h.d,t=h.t,score=18+math.log(1+(used[h.parent] or 0))})
    end
  end
  if first>1 and first+width-1==#p.initial and width>1 then
    local chosen=split_direct(p.d)
    matches('R',#p.initial,chosen..s,'',function(x)
      if x.w:sub(1,#p.w)==p.w and x.d:sub(1,#p.d)==p.d and x.t:sub(1,#p.tones)==p.tones then
        offer({w=x.w:sub(#p.w+1),d=x.d:sub(#p.d+1),t=x.t:sub(#p.tones+1),score=15+x.score})
      end
    end)
  end
  if host and env.tr and not env.engine.context:get_option(id..'_local') then
    query(env.tr,table.concat(raw,"'"),seg,64,function(c,rank)
      local x=native_row(c,raw,tones,rank)
      if x then x.score=6-math.log(rank);offer(x) end
    end)
  end
  if compose and width>1 and (not p.segment or p.width or first>1) then combine(s,finals,tones,offer,p.normal,accept) end
end
local constrained
-- Conversational priors apply only to ambiguous initials, not to spellings,
-- saved words or shape/tone constraints. Keep alternative paths in the beam.
for level,group in ipairs({
  '请 想 要 能 还 这 那 也 又 在 好 有 到 不 没 怎么 什么时候 为什么 已经 可以 需要 一下 这个 那个 一点 一会 工作 时候 现在 这里 那里 什么 哪个 解决 帮忙 联系 通知 过来 回去 准备 参加 出发 休息 学习 开会 吃饭 附近 周末 朋友 见面 方便 回来 知道 旅游 地方',
  '我 你 他 她 是 了 的 吗 呢 吧 就 都 去 来 给 把 再 先 和 看 吃 让 说 今天 昨天 明天 后天 早上 晚上 上午 下午 中午 一起 大家 你们 他们 我们 哪里 谁 几点 找',
}) do for w in group:gmatch('%S+') do register[w]=level end end
local classes={}
for kind,group in pairs({
  day='周一 周二 周三 周四 周五 周六 周日 周天 昨晚 今晚 今早 昨天 今天 明天 后天 前天 每天 周末 星期天',
  time='现在 早饭 午饭 晚饭 晚上 中午 下午 上午 早上 早晨 凌晨 傍晚 半夜',
  place='公寓 门口 楼下 楼上 路口 电影院 地铁站 火车站 书店 银行 教室 办公室 体育馆 学校 公司 商场 超市 医院 机场 车站 饭店 餐馆 公园 附近 这里 那里 家 北京 上海 广州 深圳 大学 图书馆',
  action='见 见面 回来 等 等待 喝 谈 讨论 见到 逛 集合 接 接到 带 打 发 帮 买菜 做饭 出去 看看 听 到家 下雨 吃饭 休息 学习 开会 旅游 上班 下班 工作 回家 参观 走 看 买 找 吃 玩 说 去 来 出发 帮忙',
  modal='马上 正在 已经 正好 刚刚 还 就 先 再 也 刚 都 可能 要 想 可以 能 应该 需要 一起 打算 准备',
  person='她们 同学 老师 孩子 爸爸 妈妈 朋友 我 你 他 她 我们 你们 他们 大家',
}) do for w in group:gmatch('%S+') do classes[w]=kind end end
for w in ('刚 才 等 您 他 她 你 见 找 有点 一会儿 有空 见面 马上 可能 稍等 下雨 出去 刚刚 下班 上班 到家 时间 电影 车票 照片 快递 手机 电话 老师 朋友 小时 小区 路上 出门 记得 忘记 带 伞 忙 有事 然后 以后 之前 接 收到 发 打 先 需要 买菜 回家 回去 回来 回头 下次 怎么办 没有 不用 确认 好的 行 好吧 能否 麻烦 麻烦你 真的 还是 但是 如果 不要'):gmatch('%S+') do
  register[w]=register[w] or 1
end
local links={day={time=7,person=2,action=3},time={person=3,action=3,modal=3},place={action=3},modal={action=4},person={modal=3,day=2,person=-6}}
local objects={}
for verb,group in pairs({['看']='电影 电视 比赛 新闻 书 病',['打']='车 电话 球 开 水 字',['坐']='车 地铁 飞机 公交 火车',['发']='给 消息 邮件 照片 文件',['吃']='饭 早饭 午饭 晚饭 什么 东西',['喝']='茶 水 咖啡',['带']='伞 手机 钱 钥匙',['等']='一下 一会 一会儿',['有']='时间 空 事 问题',['说']='话 什么 一下'}) do
  objects[verb]={};for w in group:gmatch('%S+') do objects[verb][w]=true end
end
local function speech(a,b,first,last)
  local w=b.w;local score=#b.t>1 and 2.5 or 0
  local prev=classes[a:sub(-9)] or classes[a:sub(-6)] or classes[a:sub(-3)];local kind=classes[w]
  if links[prev] then score=score+(links[prev][kind] or 0) end
  local tail=a:sub(-3)
  if (tail=='去' or tail=='在' or tail=='到') and (kind=='place' or w=='哪里' or kind=='action') then score=score+5 end
  if tail=='是' and (w=='谁' or kind=='person') then score=score+3 end
  if tail=='的' and kind=='place' then score=score+4 end
  if prev=='place' and w=='的' then score=score+3 end
  if prev=='time' and w=='几点' then score=score+6 end
  if objects[tail] and objects[tail][w] then score=score+5 end
  if kind=='person' and (tail=='给' or tail=='接' or tail=='等' or tail=='让' or tail=='帮' or tail=='问') then score=score+5 end
  if kind=='person' and a:sub(-6)=='如果' then score=score+3 end
  if tail=='请' and (kind=='action' or w=='把' or w=='稍等' or w=='问') then score=score+5 end
  if w=='了' and prev=='action' then score=score+3 end
  if last and tail=='了' and (w=='吗' or w=='吧') then score=score+5 end
  if last and w=='见' and (prev=='time' or prev=='day' or prev=='place') then score=score+5 end
  if last and w=='了' and (prev=='time' or a:sub(-6)=='几点') then score=score+3 end
  if prev=='action' and kind=='action' then score=score+1 end
  if prev=='place' and kind=='place' and tail~='近' then score=score-3 end
  if (tail=='馆' or tail=='店' or tail=='厅') and w=='吃饭' then score=score+3 end
  if tail=='个' and (kind=='place' or #b.t>1) then score=score+3 end
  if w=='个' and (tail=='找' or tail=='一' or tail=='这' or tail=='那') then score=score+4 end
  if last and (w=='不' or w=='把' or w=='给' or w=='的' or w=='是' or w=='想') then score=score-5 end
  if first and (' 我 你 他 她 请 这 那 如果 今天 明天 现在 我们 '):find(' '..w..' ',1,true) then score=score+3 end
  if #b.t==1 and ('了吧呢吗啊'):find(w,1,true) then score=score+(last and 5 or -4) end
  if #b.t==1 and ('我你他她'):find(a:sub(-3),1,true) and a~='' then
    if ('想要在能有不去会是还没就也把给'):find(w,1,true) then score=score+4 end
    if ('我你他她'):find(w,1,true) then score=score-6 end
  end
  -- A repeated monosyllable should not earn both directional and modal
  -- transition bonuses. Genuine reduplications still have dictionary edges.
  if w==tail and (kind=='action' or kind=='modal' or w=='是') then score=-12 end
  return score
end
local function sentence_block(env,seg,s,r,tone,p,offset,normal,host)
  local n=#s;local keys={};local sparse=false;local all=true
  for j=1,n do
    local v=r:sub(j,j);local i=offset+j-1
    if v=='_' then all=false;v='' elseif not all then sparse=true end
    keys[j]=s:sub(j,j)..v
    if p and (p.a[i]~='' or p.t[i]~='') then sparse=true end
  end
  local pure=not normal and not r:find('%l') and not sparse and tone==''
  local function accept(x,start)
    local j=start or 1
    for _,cp in utf8.codes(x.w) do
      local i=offset+j-1;local k=j-(start or 1)+1
      if #keys[j]==2 and keys[j]~=x.d:sub(k*2-1,k*2) then return false end
      if p and (p.t[i]~='' and p.t[i]~=x.t:sub(k,k) or p.a[i]~='' and not shape_matches(utf8.char(cp),p.a[i],x.codes and x.codes[k])) then return false end
      j=j+1
    end
    return true
  end
  local list,seen={},{}
  local function put(x)
    if not seen[x.w] and #x.t==n and (not sparse or accept(x)) then
      list[#list+1]=x;seen[x.w]=true
    end
  end
  local finals=r:match('^%l*');local fixed=pins[s..finals]
  matches('R',n,s..finals,tone,function(x)
    if x.w==fixed then x.pinned=true;x.score=x.score+100 end
    if x.learned or x.pinned or pure and n>=3 then put(x) end
  end)
  table.sort(list,better)
  if host and all then
    query(env.tr,table.concat(keys,"'"),seg,8,function(c,rank)
      local x=native_row(c,keys,tone,rank)
      if x and x.full then x.score=6-math.log(rank);put(x) end
      return #list>=3
    end)
  end
  if n>(pure and SPEECH_WINDOW or WINDOW) or #list>=3 then return list end
  local dp={[0]={{w='',d='',t='',score=0}}}
  for j=1,n do
    local pool={}
    for i=math.max(1,j-9),j do
      local tail=fragments(s:sub(i,j),r:sub(i,j):match('^%l*'),tone:sub(i,j),pure and 6 or 4,normal,sparse and accept or nil,i,pure,pure and i==n and n>2)
      for _,b in ipairs(tail) do
        for _,a in ipairs(dp[i-1]) do
          local w=a.w..b.w;local score=a.score+b.score-(pure and 23 or 17)+transition(a.w,b.w)
          if pure then score=score+speech(a.w,b,i==1,j==n)
          elseif all then
            if a.w:sub(-3)=='的' and classes[b.w]=='place' then score=score+3 end
            if j==n and #b.t==1 and ('吧吗呢了'):find(b.w,1,true) then score=score+2 end
          end
          if not pool[w] or pool[w].score<score then pool[w]={w=w,d=a.d..b.d,t=a.t..b.t,score=score,combined=true} end
        end
      end
    end
    local best={};for _,x in pairs(pool) do best[#best+1]=x end
    table.sort(best,better);for i=#best,5,-1 do best[i]=nil end;dp[j]=best
  end
  for _,x in ipairs(dp[n]) do put(x) end
  return list
end

-- Only complete spans are yieldable. Fixed-size local beams, short native
-- queries, and a session-local block cache bound work during continuous typing.
local function sentence(env,seg,s,r,tone,p,first,normal)
  local n=#s;local host=env.tr and not env.engine.context:get_option(id..'_local')
  if n==0 or n>EDIT_LIMIT or #tone>n then return {} end
  local complete=#r==n and not r:find('_')
  if #r>0 then
    for i=1,#r do local v=r:sub(i,i);if v~='_' and not syllables[s:sub(i,i)..v] then return {} end end
  end
  if env.fragment_set~=parts or (env.blocks_used or 0)>256 then env.fragment_set=parts;env.blocks={};env.blocks_used=0 end
  local function block(i,j,use_host)
    local a,b,t=s:sub(i,j),r:sub(i,j),tone:sub(i,j);local off=first+i-1;local edit=nil
    if p then
      for k=off,off+j-i do if p.t[k]~='' or p.a[k]~='' then edit=p;break end end
    end
    local key=(normal and 'N' or 'R')..(use_host and 'H' or 'L')..a..':'..b..':'..t
    if not edit and env.blocks[key] then return env.blocks[key] end
    b=b..string.rep('_',#a-#b)
    local list=sentence_block(env,seg,a,b,t,edit,off,normal,use_host)
    if not edit then env.blocks[key]=list;env.blocks_used=env.blocks_used+1 end
    return list
  end
  local list,seen={},{};local pin=pins[s..r:gsub('_','')]
  local function put(x)
    if not seen[x.w] and #x.t==n and #x.d==2*n then
      local row={};for k,v in pairs(x) do row[k]=v end
      row.full=complete;row.direct=normal;row.pinned=x.w==pin;row.score=row.score or 0
      if row.pinned then table.insert(list,1,row) else list[#list+1]=row end;seen[x.w]=true
    end
  end
  local window=not normal and not r:find('%l') and tone=='' and not p and SPEECH_WINDOW or WINDOW
  if n<=window or complete and n<=NATIVE_LIMIT or personal_lengths[n] then
    for _,x in ipairs(block(1,n,host and complete and n<=NATIVE_LIMIT)) do put(x) end
  end
  if n<=window or #list>=3 or complete and #list>0 and n<=NATIVE_LIMIT and host and list[1].host then return list end
  local chunks={};local size=complete and host and 32 or window
  local i=1
  while i<=n do
    local j=math.min(n,i+size-1)
    if j<n and (not host or not complete) then
      -- Avoid cutting a frequent multi-character word at a fixed boundary.
      local function strength(k)
        local a=s:sub(k,k+1);local b=r:sub(k,k+1):match('^%l*')
        local x=fragments(a,b,'',1,normal,nil,nil,b=='')[1]
        return x and x.score or 0
      end
      local best=strength(j)
      for k=j-1,j-3,-1 do local q=strength(k);if q<best then j,best=k,q end end
    end
    local choices=block(i,j,host and complete)
    if #choices==0 and j-i+1>WINDOW then j=i+WINDOW-1;choices=block(i,j,host and complete) end
    if #choices==0 then return list end
    chunks[#chunks+1]=choices;i=j+1
  end
  for rank=1,3 do
    local w,d,t,any_host={},{},{},false
    for j,choices in ipairs(chunks) do
      local x=choices[j==#chunks and rank or 1] or choices[1]
      w[j],d[j],t[j]=x.w,x.d,x.t;any_host=any_host or x.host
    end
    put({w=table.concat(w),d=table.concat(d),t=table.concat(t),combined=true,host=any_host})
  end
  return list
end
local function empty(seg,display)
  local c=Candidate(id..'_empty',seg.start,seg._end,'','无匹配 · 退格修改')
  c.preedit=display;yield(c)
end
local function segments(p,seg,env,implicit)
  local left=#p.initial-#p.tones
  if left==0 then yield(Candidate(id..'_word',seg.start,seg._end,p.w,''));return end
  local longest=p.width or math.min(WINDOW,left-(p.tones=='' and 1 or 0))
  local found=false
  for n=longest,p.width or 1,-1 do
    local list=constrained(p,n,env,seg)
    if #list>0 then found=true end
    local display=span_display(p,n)..' · '..(#p.s>12 and ('共'..#p.initial..'字 · …') or p.s:sub(1,-2))
    if #p.initial>12 then
      local begin=#p.tones+1;local i=math.max(begin,math.min(#p.initial,p.i))
      local focus=p.initial:sub(i,i)..p.r[i]..p.t[i]..p.a[i]:upper():sub(-3)
      local done=utf8.len(p.w)>2 and p.w:sub(utf8.offset(p.w,-2)) or p.w
      display=done..'〔'..focus..'〕 '..(p.edit_initial and (p.insert_initial and '插入' or '编辑') or '分段')..' '..begin..'–'..(begin+n-1)..'/'..#p.initial..' · '
    end
    for _,x in ipairs(list) do
      -- A native tap triggers select_notifier instead of the key processor.
      local c=Candidate(id..'_part',seg.start,seg._end-1,x.w,(x.fuzzy and '模糊 ' or '')..x.d..' '..x.t)
      c.preedit=display;yield(c)
    end
  end
  if not found and not implicit then empty(seg,span_display(p,longest)) end
end
local function phase_display(input,normal,x)
  local code,digits=input:match('^(%l+)(%d*)$');local n=#x.t
  if x.custom then return '〔'..code..'〕 · 短语' end
  if digits~='' then return code..'〔'..digits:gsub('.',tr)..'〕 · 补调' end
  if normal or x.direct then return code:sub(1,2*n-2)..'〔'..code:sub(2*n-1)..'〕 · 双拼' end
  if #code>n then return code:sub(1,n)..'〔'..code:sub(n+1)..'〕 · 补韵' end
  return '〔'..code..'〕 · 声母'
end
-- A bounded fallback: a single dialect substitution OR a single typo.
-- Do not recurse through lookup or run speculative sentence generation.
local dialects={
  {'z_zh','z',initials.zh}, {'c_ch','c',initials.ch}, {'s_sh','s',initials.sh},
  {'n_l','n','l'}, {'f_h','f','h'}, {'r_l','r','l'},
  {'an_ang',finals.an,finals.ang}, {'en_eng',finals.en,finals.eng},
  {'in_ing',finals['in'],finals.ing}, {'ian_iang',finals.ian,finals.iang}, {'uan_uang',finals.uan,finals.uang}
}
local near={q='wa',w='qase',e='wsdr',r='edft',t='rfgy',y='tghu',u='yhji',i='ujko',o='iklp',p='ol',
 a='qwsz',s='awedxz',d='serfcx',f='drtgvc',g='ftyhbv',h='gyujnb',j='huikmn',k='jiolm',l='kop',
 z='asx',x='zsdc',c='xdfv',v='cfgb',b='vghn',n='bhjm',m='njk'}
local function change(s,i,c) return s:sub(1,i-1)..c..s:sub(i+1) end
local function substitutions(s,r,search)
  for pos,rule in ipairs(dialects) do
    if fuzzy[rule[1]] then
      local src=pos<=6 and s or r
      for i=1,#src do
        local a,b=rule[2],rule[3];local first=s:sub(i,i)
        local valid=true
        if pos==3 and first=='e' and (r:sub(i,i)=='n' or r:sub(i,i)=='r') then valid=false
        elseif pos>6 then
          if first=='a' then valid=pos==7;a='n'
          elseif first=='o' or first=='u' or (first=='e' and src:sub(i,i)=='n') then
            -- Zero-initial en / eng differ in BOTH keys; e is also sh.
            if pos==8 then
              local pair=first..src:sub(i,i)
              local other=pair==zero.en and zero.eng or pair==zero.eng and zero.en
              if other then search(change(s,i,other:sub(1,1)),change(r,i,other:sub(2)),'模糊') end
            end
            valid=false
          elseif pos==9 then valid=not first:match('[gkhvie]')
          elseif pos==10 then valid=first:match('[jqxln]')
          elseif pos==11 then valid=first:match('[gkhvie]') end
        end
        local ch=src:sub(i,i);local dest=ch==a and b or ch==b and a
        if valid and dest then
          if pos<=6 then search(change(s,i,dest),r,'模糊') else search(s,change(r,i,dest),'模糊') end
        end
      end
    end
  end
end

-- Enumerate one change first, then pairs at distinct key positions. Never
-- feed one group's output through another group at the same position.
local function dialect(s,r,visit)
  local paths,seen={},{}
  local function add(a,b,cost)
    local key=a..':'..b
    if not seen[key] and #paths<48 then
      seen[key]=true;paths[#paths+1]={a,b};visit(a,b,cost)
    end
  end
  substitutions(s,r,function(a,b) add(a,b,1) end)
  local count=#paths
  for j=1,count do
    if #paths>=48 then break end
    local a,b=table.unpack(paths[j])
    substitutions(a,b,function(c,d)
      local same=false
      for i=1,#a do
        if (a:sub(i,i)~=s:sub(i,i) and a:sub(i,i)~=c:sub(i,i)) or
           (b:sub(i,i)~=r:sub(i,i) and b:sub(i,i)~=d:sub(i,i)) then same=true;break end
      end
      if not same then add(c,d,2) end
    end)
  end
end
-- Use the same log-frequency scale as exact core words. Merge without
-- disturbing their existing context order or mutating cached candidates.
local function priority(x)
  if not x.fuzzy and (x.custom or x.pinned or x.learned) then return math.huge end
  local score=x.score or (6-math.log(x.rank or 1))
  if x.freq and not x.combined then score=math.log(x.freq+1) end
  if x.fuzzy and x.full==false then score=score-0.5 end
  if x.combined then score=math.min(score,3) end
  if x.fuzzy and x.combined then score=math.min(score,1) end
  return score-(x.fuzzy or 0)*0.35
end
local function blend(exact,nearby)
  if #nearby==0 then return exact end
  table.sort(nearby,function(a,b)
    local sa,sb=priority(a),priority(b)
    if sa~=sb then return sa>sb end
    return better(a,b)
  end)
  local out,j={},1
  local limit=math.min(20,#nearby)
  for _,x in ipairs(exact) do
    while j<=limit and priority(nearby[j])>priority(x) do
      out[#out+1]=nearby[j];j=j+1
    end
    out[#out+1]=x
  end
  for i=j,limit do out[#out+1]=nearby[i] end
  return out
end
-- Underscores retain gaps when only a later slot has a final. Never change
-- confirmed syllables or feed guessed letters back into the edit journal.
constrained=function(p,width,env,seg)
  local first=#p.tones+1
  local s=p.initial:sub(first,first+width-1)
  if width>WINDOW then
    local r={};for j=first,first+width-1 do r[#r+1]=p.r[j]=='' and '_' or p.r[j] end
    return sentence(env,seg,s,table.concat(r),'',p,first,p.normal)
  end
  local r=''
  for i=first,first+width-1 do r=r..(p.r[i]=='' and '_' or p.r[i]) end
  local exact,variants,seen={},{},{}
  local function store(x)
    local key=x.w..(p.segment and (x.d..x.t) or '')
    local prev=seen[key]
    if not prev or (prev.fuzzy==x.fuzzy and better(x,prev)) or
      (prev.fuzzy and x.fuzzy and priority(x)>priority(prev)) then seen[key]=x end
  end
  collect(p,width,env,seg,s,r,store,false,true,true)
  if env.engine.context:get_option(fuzzy_key) then
    local attempts=0
    dialect(s,r,function(si,ri,cost)
      attempts=attempts+1
      collect(p,width,env,seg,si,ri,store,cost,attempts<=5,width<=5 and attempts<=4)
    end)
  end
  for _,x in pairs(seen) do
    local pool=x.fuzzy and variants or exact;pool[#pool+1]=x
  end
  table.sort(exact,better)
  return blend(exact,variants)
end
local function mix_fuzzy(env,seg,input,normal,base)
  if not env.engine.context:get_option(fuzzy_key) then return base end
  local raw,digits=input:match('^(%l+)([67890]*)$')
  if not raw or #raw>32 then return base end
  local tone=digits:gsub('.',tr)
  local exact,pool={},{}
  for _,x in ipairs(base) do exact[x.w]=true end
  local calls=0
  local function search(s,r,cost)
    local n=#s
    if #tone>n or n>16 then return end
    local function offer(x)
      if exact[x.w] then return end
      x.fuzzy=cost;x.full=#r==n;x.direct=normal
      local prev=pool[x.w]
      if not prev or priority(x)>priority(prev) then pool[x.w]=x end
    end
    matches('R',n,s..r,tone,offer)
    if env.tr and #r==n and calls<5 and not env.engine.context:get_option(id..'_local') then
      local keys={}
      for i=1,n do keys[i]=s:sub(i,i)..r:sub(i,i) end
      calls=calls+1
      query(env.tr,table.concat(keys,"'"),seg,16,function(c,rank)
        local x=native_row(c,keys,tone,rank)
        if x and not x.combined then x.score=6-math.log(rank);offer(x) end
      end)
    end
  end
  if normal then
    local s,r=split_direct(raw);dialect(s,r,search)
  else
    local n=math.ceil(#raw/2)
    if candidate_length(n) then dialect(raw:sub(1,n),raw:sub(n+1),search) end
    if #raw>n and #raw<=6 and digits=='' then dialect(raw,'',search) end
  end
  local nearby={};for _,x in pairs(pool) do nearby[#nearby+1]=x end
  return blend(base,nearby)
end
local function alternate(env,seg,input,normal,base)
  if not next(correction) then return end
  local raw,digits=input:match('^(%l+)([67890]*)$');if not raw or #raw<3 or #raw>16 then return end
  local tone=digits:gsub('.',tr)
  local seen,tried,pool={},{},{}
  for _,x in ipairs(base) do seen[x.w]=true end
  local scans,attempts,host_calls=0,0,0
  local function search(s,r,why)
    local n=#s;local key=s..r
    if n==0 or n>16 or #tone>n or #r>n then return end
    if tried[n..':'..key] or scans>=480 or attempts>=640 then return end
    attempts=attempts+1;tried[n..':'..key]=true
    local keys={}
    for i=1,n do
      local k=s:sub(i,i)..r:sub(i,i)
      if not syllables[k] then return end
      keys[i]=k
    end
    local function accept(x)
      if seen[x.w] then return end
      x.reason=why;x.score=(x.score or 0)+(x.w==defaults[s] and 12 or 0)+(#r==n and 5 or 0)
      if not pool[x.w] or better(x,pool[x.w]) then pool[x.w]=x end
    end
    local bucket=index.R[n]
    if bucket then
      local i=lower(bucket,key)
      for j=i,math.min(#bucket,i+11) do
        local row=bucket[j];if row:sub(1,#key)~=key then break end
        scans=scans+1
        local d,t,f,w=row:match(' R (%l+) (%d+) (%d+) (%S+)$')
        if d and t:sub(1,#tone)==tone then accept({w=w,d=d,t=t,score=math.log(tonumber(f)+1)}) end
      end
    end
    if env.tr and host_calls<5 and #r==n and not env.engine.context:get_option(id..'_local') then
      host_calls=host_calls+1
      query(env.tr,table.concat(keys,"'"),seg,6,function(c,rank)
        local x=native_row(c,keys,tone,rank)
        if x and not x.combined then x.score=5-math.log(rank);accept(x) end
      end)
    end
  end
  local function typo(code)
    if normal then local s,r=split_direct(code);search(s,r,'纠错')
    else
      local n=math.ceil(#code/2);search(code:sub(1,n),code:sub(n+1),'纠错')
      if #code<=4 and #tone==0 then search(code,'','纠错') end
    end
  end
  if #raw>=3 then
    if correction.transpose then
      for i=1,#raw-1 do
        if raw:sub(i,i)~=raw:sub(i+1,i+1) then typo(raw:sub(1,i-1)..raw:sub(i+1,i+1)..raw:sub(i,i)..raw:sub(i+2)) end
      end
    end
    if correction.extra then for i=1,#raw do typo(change(raw,i,'')) end end
    if correction.neighbor then
      for i=1,#raw do for c in near[raw:sub(i,i)]:gmatch('.') do typo(change(raw,i,c)) end end
    end
    if correction.missing then
      for i=1,#raw+1 do for c=97,122 do typo(raw:sub(1,i-1)..string.char(c)..raw:sub(i)) end end
    end
  end
  local list={};for _,x in pairs(pool) do list[#list+1]=x end
  table.sort(list,better)
  for i=1,math.min(#list,20) do
    local x=list[i];local c=Candidate(id..'_alt',seg.start,seg._end,x.w,x.reason..(x.host and ' · 宿主 ' or ' ')..x.d..' '..x.t)
    c.preedit='〔'..raw..'〕'..tone..' · '..x.reason;yield(c)
  end
end
function M.T.init(env)
  load()
  local cfg=env.engine.schema.config
  local dict=cfg:get_string('translator/dictionary')
  if dict and dict~='' then
    local backend=cfg:get_string('mortis_host/component') or 'script_translator'
    local ok,component=pcall(function()
      if backend=='script_translator' then return Component.ScriptTranslator(env.engine,'translator',backend) end
      if backend:match('^[a-zA-Z0-9_]+$') then return Component.Translator(env.engine,'translator',backend) end
    end)
    if ok then env.tr=component end
    if env.tr then pcall(function() env.tr:set_memorize_callback(function() return true end) end) end
  end
  if cfg:get_string('custom_phrase/user_dict') then env.ph=Component.Translator(env.engine,'custom_phrase','table_translator@custom_phrase') end
end
-- Keep the backing string intact until selection. A partial candidate
-- leaves one byte for the native tap notifier (as with explicit segments).
-- Limit only the dictionary window, never the user's stream of initials.
local function stream_candidates(input,seg,env)
  local long={}
  if #input>EDIT_LIMIT and personal_lengths[#input] then
    matches('R',#input,input,'',function(x) long[#long+1]=x end)
    table.sort(long,better)
    for _,x in ipairs(long) do
      local c=Candidate(id,seg.start,seg._end,x.w,candidate_comment(x));c.preedit=input;yield(c)
    end
  end
  local key=input:sub(1,WINDOW);local lists={}
  if #input>WINDOW and env.prefix_key==key and env.prefix_set==parts then lists=env.prefix_lists
  else
    for n=math.min(WINDOW,#input-1),1,-1 do
      local head=input:sub(1,n);local list={}
      matches('R',n,head,'',function(x)
        if x.w==(pins[head] or defaults[head]) then x.score=x.score+100 end
        list[#list+1]=x
      end)
      if #list>0 then
        table.sort(list,better);for i=#list,21,-1 do list[i]=nil end
        lists[#lists+1]=list
      end
    end
    if #input>WINDOW then env.prefix_key,env.prefix_set,env.prefix_lists=key,parts,lists end
  end
  -- Round-robin so single characters are available even after a frequent prefix.
  for i=1,20 do
    local more=false
    for _,list in ipairs(lists) do
      local x=list[i]
      if x then
        more=true
        local c=Candidate(id..'_prefix',seg.start,seg._end-1,x.w,'前段 '..#x.t..'字')
        c.preedit=input:sub(1,-2);yield(c)
      end
    end
    if not more then break end
  end
end
local function take_prefix(ctx,env,c)
  local count=utf8.len(c.text);local raw=ctx.input
  if not count or count<1 or count>=#raw or not raw:match('^%l+$') then return end
  local rest=raw:sub(count+1)
  ctx:clear();forget(ctx);env.recent={};env.engine:commit_text(c.text);ctx:push_input(rest)
end
function M.T.func(input,seg,env)
  if not seg:has_tag('abc') or not input:match('^%l[%l67890]*$') then return end
  local ctx=env.engine.context;local normal=ctx:get_option(mode_key)
  local p=current(ctx)
  if not p and phone.render(ctx,input,seg) then return end
  if p then
    if input~=p.s then return end
    if p.segment then segments(p,seg,env);return end
    local display=span_display(p,#p.initial)
    local list=constrained(p,#p.initial,env,seg)
    if #list==0 then empty(seg,display) end
    for _,x in ipairs(list) do
      local c=Candidate(id,seg.start,seg._end,x.w,candidate_comment(x));c.preedit=display;yield(c)
    end
    return
  end
  -- Lookup is bounded, composition is not. Keep one non-committing span
  -- for long raw text or a new spelling following an unlocked tone.
  local initials_only=not normal and input:match('^%l+$') and input==ctx.input
  if input:find('%d%l') then
    empty(seg,literal(ctx,input));return
  end
  local letters,digits=input:match('^(%l+)(%d*)$');local len=#letters
  local v={list={}}
  if len>32 then
    local n=math.ceil(len/2);local a,b
    if normal then a,b=split_direct(letters) else a,b=letters:sub(1,n),letters:sub(n+1) end
    if normal or len%2==0 then v.list=sentence(env,seg,a,b,digits:gsub('.',tr),nil,1,normal) end
    if digits=='' and not ctx:get_option(id..'_local') then
      query(env.ph,input,seg,4,function(c) if c.text~='' then table.insert(v.list,1,{custom=true,w=c.text,t='',d=input}) end end)
    end
  else
    v=extend(env,seg,input,normal,nil,lookup(input,normal))
    v=prefer_complete_backfill(env,seg,input,normal,v)
  end
  local head=ranked_head(ctx,v.list)
  if head then
    local reordered={};for i,x in ipairs(v.list) do reordered[i]=head[i] or x end
    v={valid=v.valid,list=reordered}
  end
  if initials_only and len>=4 and len<=EDIT_LIMIT then
    local pure=sentence(env,seg,input,'','',nil,1,false)
    local first=v.list[1];local protect=first and (first.pinned or first.learned or first.custom or first.full or not first.combined and not first.host)
    -- Keep real host words available even when four initials also form two pairs.
    local host_word
    if len<=6 and env.tr and not ctx:get_option(id..'_local') then
      local keys={};for i=1,len do keys[i]=input:sub(i,i) end
      query(env.tr,table.concat(keys,"'"),seg,10,function(c,rank)
        if c.type~='sentence' then host_word=native_row(c,keys,'',rank) end
        return host_word~=nil
      end)
    end
    local merged,seen={},{}
    local function add(x) if x and not seen[x.w] then merged[#merged+1]=x;seen[x.w]=true end end
    if protect and not (pure[1] and (pure[1].pinned or pure[1].personal) and not first.pinned) then add(first) end
    if len>=7 or pure[1] and (pure[1].pinned or pure[1].personal) or len>=5 and not protect and (not first or first.combined) then add(pure[1]) end
    for i=1,math.min(2,#v.list) do add(v.list[i]) end
    add(host_word);add(pure[1]);add(pure[2]);for _,x in ipairs(v.list) do add(x) end
    v.list=merged
  end
  if len>32 and #v.list==0 and not initials_only then empty(seg,literal(ctx,input));return end
  local list=v.list
  list=mix_fuzzy(env,seg,input,normal,list)
  -- Choose a reading, not a particular phrase. A shortcut, explicit lock,
  -- tone, or normal double-pinyin composition never goes through this path.
  if initials_only and len>=2 and len<=EDIT_LIMIT then
    local pureFirst=ctx:get_option(pure_key)
    local n=math.floor(len/2);local expected=nil
    if len%2==0 then
      local seq={}
      for j=1,n do
        local pair=letters:sub(j,j)..letters:sub(n+j,n+j)
        if not syllables[pair] then break end
        seq[j]=pair
      end
      if #seq==n then expected=table.concat(seq) end
    end
    local preferredRows,otherRows,priorityRows={}, {}, {}
    local function exact(x) return expected and not x.fuzzy and x.d==expected and #x.t==n end
    for _,x in ipairs(list) do
      local pureRow=#x.t==len and not x.fuzzy
      local bucket=otherRows
      if x.custom or pins[input]==x.w then bucket=priorityRows
      elseif (pureFirst and pureRow) or (not pureFirst and exact(x)) then bucket=preferredRows end
      bucket[#bucket+1]=x
    end
    if #preferredRows>0 then
      local ordered={}
      local function append(rows) for _,row in ipairs(rows) do ordered[#ordered+1]=row end end
      append(priorityRows);append(preferredRows);append(otherRows);list=ordered
    end
    -- Keep an alternative interpretation reachable on the first page.
    -- A fresh list avoids changing the cached rank for other sessions.
    if expected and #list>5 then
      for j,x in ipairs(list) do
        if (pureFirst and exact(x)) or (not pureFirst and #x.t==len and not x.fuzzy and not x.combined) then
          if j>5 and #priorityRows<5 then
            local fresh={};for k,v0 in ipairs(list) do fresh[k]=v0 end
            table.insert(fresh,5,table.remove(fresh,j));list=fresh
          end
          break
        end
      end
    end
  end
  for _,x in ipairs(list) do
    local c=Candidate(x.custom and id..'_custom' or id,seg.start,seg._end,x.w,candidate_comment(x))
    c.preedit=ctx.caret_pos==#ctx.input and (len<=32 or x.full and #x.t*2==len) and phase_display(input,normal,x) or input:gsub('%d',tr);yield(c)
  end
  if initials_only and #input>1 and (#list==0 or #input>16) then stream_candidates(input,seg,env) end
  alternate(env,seg,input,normal,list)
  local first=list[1]
  if len<=32 and (normal or (first and first.full and not first.direct)) then
    local start=base_edit(input,normal,false)
    if start and #start.initial>1 then start.segment=true;segments(start,seg,env,true) end
  end
end
local function choose(ctx,c,tap)
  local s=ctx.input;local p=current(ctx);local h=p and p.history or (s..':P:|S')
  local d,t=c.comment:match('(%l+) ([1-5?]+)$')
  if not d or #d~=2*#t or utf8.len(c.text)~=#t or c.text:find('|',1,true) then return end
  h=h..'|C'..d..' '..t..' '..c.text
  local value=replay(s,ctx:get_option(mode_key),h)
  if not value or #value.tones>#value.initial then return end
  if tap then ctx:clear();ctx:set_property(journal,h);ctx:push_input(s) else show(ctx,h) end
  if #value.tones==#value.initial then ctx:commit() end
end
local function tapped(ctx,env)
  if ctx.input=='' then return end
  local segments=ctx.composition:toSegmentation()
  if segments.size<2 then return end
  local c=segments:get_at(0):get_selected_candidate()
  if c and c.type==id..'_notice' then ctx:clear();return end
  if c and c.type==id..'_prefix' then take_prefix(ctx,env,c)
  elseif c and c.type==id..'_part' then choose(ctx,c,true) end
end
function M.P.init(env)
  load();configure();env.recent={}
  local ctx=env.engine.context
  for name,default in pairs(options) do
    local value=saved[name];if value==nil then value=default end
    ctx:set_option(name,value)
  end
  sessions[env]=true
  env.sel=ctx.select_notifier:connect(function(c) tapped(c,env) end)
  env.edit=ctx.update_notifier:connect(function(c)
    local h=c:get_property(journal) or ''
    if c.input=='' then phone.clear(c);reset(c);c:set_property(raw_tones,'')
    elseif h~='' and h:match('^([^:]+):')~=c.input then
      -- Native Delete changed the backing spelling, unlike a caret move.
      -- Do not resurrect obsolete slot edits if the same letters are retyped.
      reset(c)
    end
  end)
  env.options=ctx.option_update_notifier:connect(function(c,name)
    if options[name]~=nil and not env.following then remember(c,name) end
    if name==pure_key or options[name]~=nil
      or name=='ascii_mode' or name=='_cyime_incognito' or name=='private_mode' or name=='_no_learning' then
      forget(c)
      if name==mode_key or name=='ascii_mode' then reset(c) end
      if c.input~='' then c:refresh_non_confirmed_composition() end
      if not can_learn(c) then env.recent={} end
    end
  end)
  env.conn=ctx.commit_notifier:connect(function(c)
    forget(c)
    if not can_learn(c) then env.recent={};return end
    local text=c:get_commit_text();local p=current(c);local cand=c:get_selected_candidate()
    if p and p.segment then
      if p.w==text and #p.tones==#p.initial and not p.tones:find('?') then learn(c,env,{w=text,d=p.d,t=p.tones,combined=true}) else env.recent={} end
    elseif cand and cand.type==id and cand.text==text then
      local d,t=cand.comment:match('(%l+) ([1-5]+)$')
      if d and #d==#t*2 and utf8.len(text)==#t then
        learn(c,env,{w=text,d=d,t=t,combined=cand.comment:find('宿主 ',1,true) or cand.comment:find('组 ',1,true)})
      else env.recent={} end
    else env.recent={} end
  end)
end
function M.P.fini(env)
  sessions[env]=nil
  for _,name in ipairs({'sel','edit','options','conn'}) do if env[name] then env[name]:disconnect() end end
end
local function fill(ctx,p,field,v,key)
  local i=p.i
  local actual=key or v
  if field=='r' and (p.aux_input or (ctx:get_option(second_key) and p.r[i]~='')) then field='a' end
  if field=='a' then
    v=p.a[i]..v:lower()
  else
    while i<=#p.initial and p[field][i]~='' do i=i+1 end
    if i>#p.initial then
      if field=='r' and p.pending and #p.pending<EDIT_LIMIT then apply_event(ctx,p,'X'..v) end
      return
    end
  end
  local suffix=#actual==1 and ('~'..actual:byte()) or ''
  apply_event(ctx,p,field..i..':'..v..suffix)
end
-- Undo is opt-in. Default BackSpace edits the selected syllable, never
-- the navigation history. Already confirmed segments are not editable.
local function erase_slot(ctx,p)
  local first=#p.tones+1
  if p.aux_input and p.a[p.i]=='' then apply_event(ctx,p,'A');return end
  if p.extending then
    local before=p.history:match('^(.*)|I%a$') or p.history:match('^(.*)|E$')
    if before then show(ctx,before);return end
  end
  -- p.map tracks input order, not the visual final/tone/aux order.
  -- Skip intervening moves and edits to other syllables. Deleting a
  -- multi-letter auxiliary removes only its most recently typed byte.
  local recent={}
  for j=#p.map,1,-1 do
    local tag=p.map[j]
    local i=tonumber(tag:match('^[art](%d+)$'))
    if i and i>=first and not recent[i] then recent[i]=tag end
  end
  local count=#p.initial-first+1
  for step=0,count-1 do
    local i=first+(p.i-first-step)%count
    if recent[i] then apply_event(ctx,p,'D'..recent[i]);return end
  end
  if p.segment then
    if #p.tones>0 then
      -- Remove just the most recent selection, retaining any later edits.
      local before,tones,after=p.history:match('^(.*)|C%l+ ([1-5?]+) [^|]+(.*)$')
      if before then show(ctx,before..after..'|M'..(first-#tones));return end
    end
    local h=p.history:gsub('|S',''):gsub('|W%d+',''):gsub('|E','')
    show(ctx,h:match(':P:$') and '' or h);return
  end
  if p.kind=='B' then
    local before=p.history:match('^(.*)|B%l')
    if before then show(ctx,before) else reset(ctx);ctx:pop_input(1) end
  else
    reset(ctx)
    if p.initial~=ctx.input then ctx.input=p.initial;ctx.caret_pos=#p.initial end
    ctx:refresh_non_confirmed_composition()
  end
end
local function move_menu(ctx,env,k)
  env.forwarding=true
  env.engine:process_key(KeyEvent(k))
  env.forwarding=false
end
-- Partial Rime candidates may expose a different comment or no preedit.
-- Prefer the actual full-span spelling. Do not infer from a formatted label.
local function reading_kind(ctx,s,normal,cand)
  if normal or s:find('%d') then return 'P' end
  if cand and #s%2==0 and cand.type==id then
    local d,t=cand.comment:match('(%l+) ([1-5?]+)$')
    if d and #t*2==#s and #d==#s then
      local a,b=split_direct(d)
      if a..b==s then return 'P' end
    end
  end
  if ctx:get_option(pure_key) or #s<3 or not cand or #s>16 then return 'L' end
  local count=utf8.len(cand.text) or 0
  return count>=math.ceil(#s/2) and count<#s and 'P' or 'L'
end
local navigation={pagePrev='Page_Up',pageNext='Page_Down',up='Up',down='Down'}
function M.P.func(key,env)
  if key:release() or env.forwarding then return 2 end
  local ctx=env.engine.context;local s=ctx.input
  if key:super() or ctx:get_option('ascii_mode') then forget(ctx);return 2 end
  local k=symbol(key)
  if k and #s==7 and not current(ctx) and phone.process(ctx,s,k) then return 1 end
  local act=keys[k];local normal=ctx:get_option(mode_key)
  local code=key.keycode
  if s~='' and not act and not key:ctrl() and not key:alt() and not key:shift() and (code==65361 or code==65363 or code==65535) then
    local edit=current(ctx)
    if edit and edit.edit_initial then
      if code==65535 then if #edit.initial>#edit.tones+1 then apply_event(ctx,edit,'JD') end
      else local first=#edit.tones+1;apply_event(ctx,edit,'M'..(first+(edit.i-first+(code==65361 and -1 or 1))%(#edit.initial-first+1))) end
      return 1
    end
  end
  if code>=65360 and code<=65367 then
    -- Do not let selector consume application shortcuts or placeholder rows.
    -- A real composition may have no menu while the caret is inside it:
    -- Left/Right/Home/End must still reach navigator so End can restore it.
    if s=='' or (not act and (key:shift() or key:ctrl() or key:alt())) then
      forget(ctx);return 0
    end
    if code==65362 or code==65364 or code==65365 or code==65366 then
      local selected=ctx:get_selected_candidate()
      if not ctx:has_menu() or not selected or selected.type==id..'_empty' then return 0 end
    end
    -- Up/Down and paging already go through Rime. Only an explicit
    -- remap needs translation; legacy default bindings are native too.
    if not act or (navigation[act] and navigation[act]:gsub('_','')==k) then return 2 end
  end
  if (key:alt() or key:ctrl()) and not act and not (s~='' and k=='Ctrl+e') then forget(ctx);return 2 end
  if not k then return 2 end
  if act=='mode' then ctx:set_option(mode_key,not normal);return 1 end
  if act=='join' and s=='' and can_learn(ctx) then
    local a,b=env.recent[1],env.recent[2]
    if a and b and #(a.t..b.t)<=16 then
      local args=a.d..b.d..' '..a.t..b.t..' '..a.w..b.w
      if save('W '..args) then save('L '..args);env.recent={false,{w=a.w..b.w,d=a.d..b.d,t=a.t..b.t}} end
      return 1
    end
  end
  if s=='' and not k:match('^%a$') then forget(ctx);return 2 end
  if s~='' and not s:match('^%l[%l67890]*$') then return 2 end
  local p=current(ctx);local cand=ctx:get_selected_candidate()
  -- Native cursor movement works on the backing spelling. Resume the
  -- journal at its full span before a slot edit or candidate operation.
  if p and ctx.caret_pos~=#s and not navigation[act] and (act or k:match('^%a$')) then
    ctx.caret_pos=#s;ctx:refresh_non_confirmed_composition();cand=ctx:get_selected_candidate()
  end
  -- Reuse only unassigned keys; never reinterpret X11 Compose as punctuation.
  if s~='' and not act and (k=='?' or k=='Ctrl+e') then
    if not p then
      local letters=s:match('^(%l+)')
      if not letters then return 2 end
      local kind=reading_kind(ctx,s,normal,cand)
      p=replay(s,normal,s..':'..kind..':',literal(ctx,s))
    end
    if p and not p.extending then apply_event(ctx,p,'JT') end
    return 1
  end
  if p and p.edit_initial then
    if act=='next' or act=='prev' or k=='Left' or k=='Right' then
      local first=#p.tones+1;local delta=(act=='prev' or k=='Left') and -1 or 1
      apply_event(ctx,p,'M'..(first+(p.i-first+delta)%(#p.initial-first+1)))
    elseif act=='extend' or (not act and k=='^') then apply_event(ctx,p,'JI')
    elseif act=='undo' or k=='BackSpace' or k=='Delete' then
      if p.insert_initial then apply_event(ctx,p,'JI')
      elseif #p.initial>#p.tones+1 then apply_event(ctx,p,'JD') end
    elseif k:match('^%l$') then apply_event(ctx,p,(p.insert_initial and 'JP' or 'JR')..k);return 1
    elseif act=='cancel' or act=='lock' then apply_event(ctx,p,'JT')
    elseif act=='raw' then
      local raw=p.raw;forget(ctx);env.recent={};ctx:clear();env.engine:commit_text(raw)
    elseif act=='segment' or act=='confirm' then apply_event(ctx,p,'JT') end
    return 1
  end
  if act=='raw' then
    local original=p and p.raw or literal(ctx,s)
    forget(ctx);env.recent={};ctx:clear();env.engine:commit_text(original);return 1
  end
  if act=='cancel' then forget(ctx);ctx:clear();return 1 end
  if act=='undo' then
    if p then
      if not backspace_undo then erase_slot(ctx,p);return 1 end
      local prior=p.history:match('^(.*)|[^|]*$')
      if prior then show(ctx,prior:match(':P:$') and '' or prior)
      elseif p.kind=='B' then reset(ctx);ctx:pop_input(1)
      else show(ctx,'') end
    else
      if #s==1 then forget(ctx) end
      if k=='BackSpace' then return 2 end
      ctx:pop_input(1)
    end
    return 1
  end
  if navigation[act] then
    if not ctx:has_menu() or not cand or cand.type==id..'_empty' then return 0 end
    move_menu(ctx,env,navigation[act])
    return 1
  end
  -- The spelling no longer has a dictionary interpretation. Stay in
  -- the same context until undo restores one or the user submits raw text.
  if #s>0 and s:find('%d%l') then
    if k:match('^%l$') then ctx:push_input(k) end
    return 1
  end
  if act=='pin' then
    if can_learn(ctx) and not normal and cand and cand.type==id then
      local code=p and p.initial..table.concat(p.r) or s
      save('P '..code..' '..(pins[code]==cand.text and '-' or cand.text)..' -');ctx:refresh_non_confirmed_composition()
    end
    return 1
  end
  if act=='first' or act=='last' then
    if cand and (cand.type==id or cand.type==id..'_part' or cand.type==id..'_custom' or cand.type==id..'_alt') then
      local w=cand.text;local pos=act=='first' and 1 or utf8.offset(w,-1)
      local ch=w:sub(pos,(utf8.offset(w,2,pos) or (#w+1))-1)
      forget(ctx);ctx:clear();env.recent={};env.engine:commit_text(ch)
    end
    return 1
  end
  if act=='confirm' or (act and act:match('^pick')) then
    if ctx:has_menu() then
      local seg=ctx.composition:back();local pos=seg.selected_index
      if act~='confirm' then pos=pos-pos%5+tonumber(act:sub(-1))-1 end
      local c=seg:get_candidate_at(pos)
      if c and c.type==id..'_prefix' then take_prefix(ctx,env,c)
      elseif c and c.type==id..'_part' then choose(ctx,c,false) elseif c and c.type~=id..'_empty' then ctx:select(pos) end
    end
    return 1
  end
  if act=='extend' or (p and p.extending and act=='lock') then
    if p and p.segment then apply_event(ctx,p,'E') end
    return 1
  end
  if p and p.extending and k:match('^%a$') then
    if #p.initial<EDIT_LIMIT then apply_event(ctx,p,'I'..k) end
    return 1
  end
  if act=='lock' then
    if p and not p.segment and p.history:find('|J[PRD]') then
      local edited=p.raw; if edited:match('^%l+$') then reset(ctx);ctx.input=edited;ctx.caret_pos=#edited;ctx:refresh_non_confirmed_composition() end
    elseif p and not p.segment then
      if p.pending then apply_event(ctx,p,'L')
      else show(ctx,'') end
    elseif not p and #s<=EDIT_LIMIT and not s:find('%d') then show(ctx,s..':L:') end
    return 1
  end
  if act=='segment' then
    if p and p.segment then
      local prior=p.history:match('^(.-)|S');show(ctx,prior and not prior:match(':P:$') and prior or '')
    elseif p and #p.initial>1 then
      if #s<2 then
        local h=p.initial..':L:'
        for j=1,#p.initial do
          for _,field in ipairs({'r','t','a'}) do
            if p[field][j]~='' then h=h..'|'..field..j..':'..p[field][j] end
          end
        end
        local original=p.raw:gsub('.',function(ch) return string.format('%03d',ch:byte()) end)
        ctx:set_property(journal,h..'|R'..original..'|O'..table.concat(p.map)..'|M'..p.i..'|S');ctx.input=p.initial;ctx.caret_pos=#p.initial
      else apply_event(ctx,p,'S') end
    elseif not p then
      -- Two letters can only be split as two initials.
      local kind=reading_kind(ctx,s,normal,cand)
      if not normal and #s==2 and not s:find('%d') then kind='L' end
      local initial=base_edit(s,normal,kind=='L')
      if initial and #initial.initial>1 then show(ctx,s..':'..kind..':|S') end
    end
    return 1
  end
  if act=='next' or act=='prev' then
    if not p then
      local kind=reading_kind(ctx,s,normal,cand)
      p=replay(s,normal,s..':'..kind..':')
    end
    if p then
      local first=#p.tones+1;local i=first+(p.i-first+(act=='next' and 1 or -1))%(#p.initial-first+1)
      apply_event(ctx,p,'M'..i)
    end
    return 1
  end
  if act and (act:match('^width') or act=='shrink' or act=='grow') then
    if p and p.segment then
      local n=math.min(16,#p.initial-#p.tones)
      local width=p.width or (cand and cand.text~='' and utf8.len(cand.text)) or 1
      width=tonumber(act:sub(-1)) or (width+(act=='grow' and 1 or -1))
      apply_event(ctx,p,'W'..math.max(1,math.min(n,width)))
    end
    return 1
  end
  if act and act:match('^tone') then
    local t=act:sub(-1)
    if p then fill(ctx,p,'t',t,k)
    elseif ctx.caret_pos==#s then
      local digit=('67890'):sub(tonumber(t),tonumber(t))
      local digits=s:match('%d+$') or ''
      local actual=#k==1 and k or ("';/.,"):sub(tonumber(t),tonumber(t))
      ctx:set_property(raw_tones,(ctx:get_property(raw_tones) or ''):sub(1,#digits)..actual)
      if #s:match('^%l+')>32 and #digits<math.ceil(#s:match('^%l+')/2) then ctx:push_input(digit)
      elseif lookup(s..digit,normal).valid then ctx:push_input(digit)
      elseif cand and (cand.comment:find('宿主 ',1,true) or ctx:get_option(fuzzy_key)) then ctx:push_input(digit);if not ctx:has_menu() then ctx:pop_input(1) end end
    end
    return 1
  end
  -- An unlocked tone suffix already fixed the reading length. Enter the
  -- same slot editor as navigation, keeping the actual tone punctuation.
  local guide=k==':' and not act
  if not p and s~='' and (guide or k:match('^%u$')) then
    local letters,tones=s:match('^(%l+)(%d*)$')
    local full_aux=false
    if letters and #tones==0 and not guide and #letters%2==0 and cand and cand.type==id
      and utf8.len(cand.text)==#letters/2 and #letters>=4 then
      local tail=utf8.offset(cand.text,-1)
      full_aux=tail and shape_matches(cand.text:sub(tail),k:lower())
    end
    if letters and (#tones>0 or guide or full_aux) then
      local n=math.ceil(#letters/2)
      local pos=#tones>0 and #tones or math.max(1,#letters-n)
      p=replay(s,normal,s..':P:|M'..pos,literal(ctx,s))
    end
  end
  if p and not p.extending and guide then apply_event(ctx,p,'A');return 1 end
  if k:match('^%u$') then
    local use_aux=false
    if p and p.pending and p.r[p.i]~='' then
      -- The intended character need not be the highlighted homophone.
      local stem=p.initial:sub(p.i,p.i)..p.r[p.i]
      local function try_reading(code)
        matches('R',1,code,'',function(x)
          if shape_matches(x.w,k:lower()) then use_aux=true end
        end)
      end
      try_reading(stem)
      if not use_aux and ctx:get_option(fuzzy_key) then
        dialect(stem:sub(1,1),stem:sub(2),function(a,b) if not use_aux then try_reading(a..b) end end)
      end
    end
    if p and p.pending and not use_aux and #p.pending<EDIT_LIMIT then apply_event(ctx,p,'B'..k:lower())
    elseif p then fill(ctx,p,'a',k)
    elseif #s<EDIT_LIMIT and not s:find('%d') then
      ctx:set_property(journal,s..k:lower()..':B:');ctx:push_input(k:lower())
    end
    return 1
  end
  if k:match('^%l$') then
    if p then
      -- Mobile Shift may apply to just the first shape key. Complete a
      -- valid prefix before considering the next final or auto-commit.
      if p.r[p.i]~='' and p.a[p.i]~='' and not p.aux_input then
        local code=p.a[p.i]..k
        local found=false
        local function test_code(stem)
          matches('R',1,stem,p.t[p.i],function(x)
            if shape_matches(x.w,code) then found=true end
          end)
        end
        local a=p.initial:sub(p.i,p.i)
        test_code(a..p.r[p.i])
        if not found and ctx:get_option(fuzzy_key) then
          dialect(a,p.r[p.i],function(si,ri) if not found then test_code(si..ri) end end)
        end
        if found then fill(ctx,p,'a',k);return 1 end
      end
      -- Only an explicit lock or capital boundary can start a new word.
      -- Earlier finals are optional; only the focused last slot matters.
      -- A second final configured as auxiliary is still part of this word.
      if not p.segment and not p.aux_input and (p.kind=='L' or p.kind=='B') and not ctx:get_option(second_key)
        and not ctx:get_option(id..'_manual') and cand and cand.type==id
        and cand.text~='' and utf8.len(cand.text)==#p.initial
        and p.i==#p.initial and p.r[p.i]~='' then
        ctx:commit();ctx:push_input(k)
      else fill(ctx,p,'r',k) end
      return 1
    end
    -- Bypass speller's candidate-dependent auto-selection and length limits.
    ctx:push_input(k);return 1
  end
  if k:match('^%d$') or special[k] then return 1 end
  if k:match('^%p$') then return 0 end
  return 2
end
M.lookup=lookup
return M
