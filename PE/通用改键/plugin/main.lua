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
  options[#options+1]='，';options[#options+1]='。'
  return {
    {section='四套 PE 共用 · 单项改键',type='select',key='target',label='要改的功能',options=titles,defaultValue=titles[1],helpText='这里保存的是草稿，不是当前绑定。标准版默认数字选号。数字补调状态以方案提示为准。'},
    {section='四套 PE 共用 · 单项改键',type='button',key='inspectKeys',label='查本项并逐键解绑 · 四套正式版',helpText='选好上面的功能，点这里生成查询码。在本轮正式版双拼中文键盘逐键输入，看实际绑定。w/s 选键，x 申请解绑，y 确认，n 取消。旧包不支持查询，若出现普通候选请勿确认。'},
    {section='四套 PE 共用 · 单项改键',type='select',key='binding',label='新键',options=options,defaultValue='%',helpText='新版双拼的 ，。与 , . 同键。默认属轻声和四声，先解绑或开启数字补调。替换该功能的绑定；恢复此项可撤销。'},
    {section='四套 PE 共用 · 单项改键',type='button',key='generate',label='生成本次改键码',helpText='记下 7 个小写字母。切到要改的方案，使用中文模式，在空白便签逐键输入，不粘贴。核对后按 y 确认，按 n 取消。看到结果再按退格。'},
    {section='版本与简拼',type='button',key='infoCode',label='查看当前方案版本',helpText='生成版本查询码，需在目标方案中文键盘逐键输入。显示的是运行中的 Lua 版本，不是插件版本。'},
    {section='版本与简拼',type='button',key='pureCode',label='查看简拼优先切换码',helpText='临时切换声韵优先与纯简拼优先。长期使用请在方案菜单选择。'},
    {section='数字补调',type='button',key='toneCode',label='查看数字补调切换码',helpText='标准版中文空码逐键输入；出现提示后才按 y，退格退出。'},
    {section='方案检查',type='button',key='checkSchemes',label='检查四套双拼入口（含墨然两代）',helpText='墨然两代分别显示。只检查登记和启用，不判断当前方案、版本或部署状态。'},
    {section='方案检查',type='button',key='routeStandard',label='登记已启用双拼入口的按键',helpText='仅在符号、大写未送达时使用。将登记列表中明确启用的受支持入口，包括同时启用的墨然两代；不改布局或个人文件。'},
    {section='恢复',type='button',key='resetCode',label='生成全部还原码',helpText='只恢复输入还原码的方案，不影响其他方案、词频或导入设置。'}
  }
end
function plugin.inspectKeys()
  local i=find(titles,field('target',titles[1]))
  if not i then return '请重新选择功能' end
  local code='mpek'..letter(math.floor((i-1)/26))..letter(i-1)..'u'
  return code..' · '..titles[i]..' · 中文空码逐键输入。w/s 选键，x 申请解绑，y 确认，n 取消。若为普通候选勿确认，请用 mpeinfo 核对版本。'
end
function plugin.generate()
  local a=find(titles,field('target',titles[1]));local s=field('binding','%')
  if s=='，' then s=',' elseif s=='。' then s='.' end
  local b=find(symbols,s);if s=='恢复此项' then b=0 end
  if not a or not b then return '请重新选择功能与按键' end
  if b>=6 and b<=10 and actionNames[a]:match('^tone') then return '6–0 保留给分段范围' end
  if b>0 and b<=10 and (actionNames[a]=='mode' or actionNames[a]=='join') then return '空码数字由键盘直接输出，请选符号' end
  return encode(a,b)..'  ·  '..titles[a]..' → '..s..'（未应用）'
end
function plugin.resetCode() return encode(0,0)..'  ·  撤销所有插件改键（未应用）' end
local schemes={
  {'墨然 gen2','mortis_ziranma_pe_gen2'}, {'墨然原标准版','mortis_ziranma_huishou_pe'}, {'归鹤','mortis_flypy_huishou_pe'},
  {'回音','mortis_pyjj_huishou_pe'}, {'循道','mortis_xundao_pe'}
}
function plugin.infoCode()
  return 'mpeinfo · 中文空码逐键输入，按 n 退出。正式版：归鹤 0.1.13、墨然 gen2 0.1.15、回音 0.1.8、循道 0.1.9。普通候选请核对方案包、部署并重启 CyIME。'
end
function plugin.pureCode()
  return 'mpepure · 中文空码逐键输入，看到切换提示再按 y，n 取消，退格退出。仅临时切换，普通候选勿确认。'
end
function plugin.toneCode()
  return 'mpetone · 在对应方案中文空码逐键打，看到提示按 y 确认、n 取消。普通中文候选请先检查入口，勿直接按 y。'
end
local function inspectSchemes(route)
  local r=host and host.rime
  if not r or not r.schemas then return '无法读取方案列表，请在 CyIME 方案管理中核对当前入口。' end
  local ok,rows=pcall(function() return r.schemas() end)
  if not ok or type(rows)~='table' then return '无法读取方案列表，请手动核对。' end
  local states={}
  for k,row in pairs(rows) do
    local item=type(row)=='table' and row or {}
    local sid=item.id or item.schema_id or item.schemaId or (type(row)=='string' and row) or k
    local enabled=item.enabled
    if enabled==nil then enabled=item.isEnabled end
    if type(sid)=='string' then
      local state='已登记'
      if enabled==true or enabled=='true' or enabled==1 then state='已启用'
      elseif enabled==false or enabled=='false' or enabled==0 then state='未启用' end
      if states[sid] and states[sid]~=state then state='状态冲突' end
      states[sid]=state
    end
  end
  local report={}
  for _,scheme in ipairs(schemes) do
    local base=scheme[2];local sid=base..'_std'
    local state=states[sid] or ((states[base] or states[base..'_plain'] or states[base..'_digits'] or states[base..'_digits_plain']) and '仅旧入口' or '未列出')
    if route and state=='已启用' then
      local chars={}
      for i=33,126 do
        local ch=string.char(i)
        if not ch:match('[a-zA-Z]') then chars[#chars+1]=ch end
      end
      -- Do not disable a previously configured route on partial failure.
      if not r.setCapitalsMode or not r.setCommitChars then state='缺少登记接口'
      else
        local okCap,cap=pcall(function() return r.setCapitalsMode(sid,'always') end)
        if not okCap or cap==false then state='大写登记失败'
        else
          local okChars,symbolsDone=pcall(function() return r.setCommitChars(sid,table.concat(chars)) end)
          if not okChars or symbolsDone==false then state='符号登记失败，大写可能已登记'
          elseif cap==true and symbolsDone==true then state='已登记按键'
          else state='已请求登记，请试打' end
        end
      end
    end
    report[#report+1]=scheme[1]..'：'..state
  end
  return table.concat(report,'；')..'。墨然 gen2 请选择「墨然码 PE 0.1.15 正式版」，其余请选择「标准26键」。'
end
function plugin.checkSchemes() return inspectSchemes(false) end
function plugin.routeStandard() return inspectSchemes(true) end
function plugin.onLoad() return true end
return plugin
