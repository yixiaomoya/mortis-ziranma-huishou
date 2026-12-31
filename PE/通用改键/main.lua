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

local plugin={}
local function field(k,default)
  local v=host.config.get(k); if v==nil or v=='' then return default end; return tostring(v)
end
local function find(list,v)
  for i,item in ipairs(list) do if item==v then return i end end
end
function plugin.getSettingsSchema()
  local options={'恢复此项'}
  for _,key in ipairs(symbols) do options[#options+1]=key end
  return {
    {section='四套 PE 共用 · 单项改键',type='select',key='target',label='要改的功能',options=titles,defaultValue=titles[1],helpText='这里保存的是草稿，不是当前绑定。默认 1–5 补调，点候选选词。'},
    {section='四套 PE 共用 · 单项改键',type='select',key='binding',label='新键',options=options,defaultValue='%',helpText='选择主键盘能送出的半角键。替换该功能的绑定；恢复此项可撤销。'},
    {section='四套 PE 共用 · 单项改键',type='button',key='generate',label='生成本次改键码',helpText='记下 7 个小写字母。切到要改的方案，使用中文模式，在空白便签逐键输入，不粘贴。核对后按 y 确认，按 n 取消。看到结果再按退格。'},
    {section='恢复',type='button',key='resetCode',label='生成全部还原码',helpText='只恢复输入还原码的方案，不影响其他方案、词频或导入设置。'}
  }
end
function plugin.generate()
  local a=find(titles,field('target',titles[1]));local s=field('binding','%')
  local b=find(symbols,s);if s=='恢复此项' then b=0 end
  if not a or not b then return '请重新选择功能与按键' end
  if b>=6 and b<=10 and actionNames[a]:match('^tone') then return '6–0 保留给分段范围' end
  if b>0 and b<=10 and (actionNames[a]=='mode' or actionNames[a]=='join') then return '空码数字由键盘直接输出，请选符号' end
  return encode(a,b)..'  ·  '..titles[a]..' → '..s..'（未应用）'
end
function plugin.resetCode() return encode(0,0)..'  ·  撤销所有插件改键（未应用）' end
function plugin.onLoad() return true end
return plugin
