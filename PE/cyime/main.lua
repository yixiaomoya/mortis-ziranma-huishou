--[=[
MIT License

Copyright (c) 2026 逸筱墨

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

CyIME host integration: https://github.com/iyekusaLumin/CyIME
Project credits: https://github.com/yixiaomoya/mortis-ziranma-huishou/blob/pe-v0.1.10/CREDITS.md
]=]
-- CyIME LuaJ: a route and settings bridge for one schema only.
local plugin = {}
local id = 'mortis_ziranma_huishou_pe'
local path = id .. '.settings.txt'
local backup = 'mortis_zrm_cy/previous.txt'
local required = '请使用提供 host.rime 大写和符号接口的 CyIME 1.16.14 或兼容版本。'
local function available()
  return host and host.rime and host.rime.setCapitalsMode and host.rime.setCommitChars
end
local function route(on)
  if not available() then return required end
  local r = host.rime
  if on and not r.exists(id .. '.schema.yaml') then return '请先导入墨然码 PE 方案 ZIP，再点启用按键。' end
  local chars = {}
  if on then
    -- Capitals have their own API. Include digits for selection and ranges.
    for i=33,126 do
      local ch=string.char(i)
      if not ch:match('[a-zA-Z]') then chars[#chars+1]=ch end
    end
  end
  if r.setCapitalsMode(id,on and 'always' or 'off') == false then return '宿主未接受大写按键设置。' end
  if r.setCommitChars(id,table.concat(chars)) == false then
    if on then r.setCapitalsMode(id,'off') end
    return '宿主未接受功能键设置。'
  end
end
local function protect(fn)
  local ok,detail=pcall(fn)
  if not ok then return '操作失败：'..tostring(detail) end
  return detail
end
function plugin.enableKeys() return protect(function() return route(true) end) end
function plugin.onLoad()
  local msg=plugin.enableKeys()
  if msg and host and host.logError then host.logError(msg) end
  return true
end
function plugin.onUnload() protect(function() return route(false) end) end
local function readCurrent()
  if not host.rime.exists(path) then return '' end
  local previous=host.rime.read(path)
  if not previous or previous=='' then error('无法完整读取已有设置，未覆盖。') end
  return previous
end
local function store(file,text)
  if not host.rime.write(file,text) or host.rime.read(file)~=text then error('写入或回读校验失败：'..file) end
end
local function replace(text)
  if text=='' then
    if host.rime.exists(path) and not host.rime.delete(path) then error('无法恢复为无配置状态。') end
  else store(path,text) end
end
local function install(text)
  local current=readCurrent()
  if current==text then
    if not host.rime.deploy() then return '无法请求重新部署，请在宿主手动部署。' end
    return
  end
  -- Prefix distinguishes an absent file from an unreadable backup.
  store(backup,'previous\n'..current)
  local ok,detail=pcall(function()
    replace(text)
    if not host.rime.deploy() then error('宿主拒绝部署请求。') end
  end)
  if not ok then
    local recovered=pcall(replace,current)
    return tostring(detail)..(recovered and ' 已恢复原配置。' or ' 请从 '..backup..' 恢复原配置。')
  end
end
local named={}
for name in ("Tab Shift+Tab Space Enter BackSpace Escape Up Down PageUp PageDown"):gmatch("%S+") do named[name]=true end
for i=1,12 do named['F'..i]=true end
local groups={fuzzy={},correction={}}
for name in ('z_zh c_ch s_sh n_l f_h r_l an_ang en_eng in_ing ian_iang uan_uang'):gmatch('%S+') do groups.fuzzy[name]=true end
for name in ('neighbor transpose missing extra'):gmatch('%S+') do groups.correction[name]=true end
local function validKey(k)
  local base=k:gsub('^Ctrl%+',''):gsub('^Alt%+',''):gsub('^Shift%+','')
  return named[base] or base:match('^%p$') or base:match('^%d$') or
    (base:match('^[a-z]$') and (k:match('^Ctrl%+') or k:match('^Alt%+')))
end
local actions={}
for name in ('lock segment extend raw prev next first last tone1 tone2 tone3 tone4 tone5 width1 width2 width3 shrink grow mode join pin pagePrev pageNext pick1 pick2 pick3 pick4 pick5 confirm undo cancel up down'):gmatch('%S+') do actions[name]=true end
local compatible={raw=true,extend=true}
local function check(text)
  local seen,keys,count={},{},0
  local wants_aux,has_aux=false,false
  if #text>512*1024 then return '粘贴文本超过 512 KiB，请用文件方式导入。' end
  for line in (text..'\n'):gmatch('([^\n]*)\n') do
    line=line:match('^%s*(.-)%s*$')
    if line~='' and line:sub(1,1)~='#' then
      local action,values=line:match('^key%s+(%S+)%s*(.*)$')
      if action then
        if not actions[action] or seen[action] then return '未知或重复功能：'..action end
        if values=='' then return '未设置快捷键：'..action end
        seen[action]=true
        for key in values:gmatch('%S+') do
          if not validKey(key) then return '不支持的快捷键：'..key end
          if action:match('^tone') and key:match('^[67890]$') then return '67890 不可用于补调。' end
          if keys[key] then return '快捷键重复：'..key end
          keys[key]=action
        end
      elseif line:match('^backspace_undo%s+[01]$') then
        if seen.backspace_undo then return '退格设置重复。' end
        seen.backspace_undo=true
      elseif line:match('^cy_follow%s+[01]$') then
        if seen.cy_follow then return '跟随设置重复。' end
        seen.cy_follow=true
      elseif groups[line:match('^%S+')] then
        local group,rest=line:match('^(%S+)%s*(.*)$')
        if seen[group] then return '拼写选项重复：'..group end
        seen[group]=true
        for token in rest:gmatch('%S+') do
          if not groups[group][token] then return '不支持的拼写选项：'..token end
        end
      elseif line:match('^second_aux%s+[01]$') then
        if seen.second_aux then return '第二韵母选项重复。' end
        seen.second_aux=true;wants_aux=line:sub(-1)=='1'
      elseif line:match('^aux%s+%S+%s+[a-zA-Z]+$') then has_aux=true
      else return '无法识别配置行：'..line:sub(1,48) end
      count=count+1
    end
  end
  if count==0 then return '请先粘贴配置页生成的设置。' end
  if wants_aux and not has_aux then return '请先添加个人辅助码。' end
  for action in pairs(actions) do if not seen[action] and not compatible[action] then return '请粘贴完整配置，缺少：'..action end end
  if not seen.second_aux then return '缺少第二韵母选项。' end
end
function plugin.applySettings()
  return protect(function()
    if not available() then return required end
    local text=tostring(host.config.get('settings') or ''):gsub('^\239\187\191',''):gsub('\r\n','\n'):gsub('\r','\n')
    text=text:gsub('！','!'):gsub('＠','@'):gsub('（','('):gsub('）',')'):gsub('［','['):gsub('］',']'):gsub('｛','{'):gsub('｝','}')
    local problem=check(text) or route(true)
    if problem then return problem end
    return install(text)
  end)
end
function plugin.restoreSettings()
  return protect(function()
    if not available() then return required end
    local data=host.rime.read(backup)
    if not data or data:sub(1,9)~='previous\n' then return '没有可恢复的上一份配置。' end
    return install(data:sub(10))
  end)
end
function plugin.models()
  return protect(function()
    if not available() then return required end
    local labels={}
    for _,v in ipairs({{'词组','t9_ngram.lm'},{'整句重排','t9_rerank.onnx','t9_rerank.vocab'},{'万象语法','wanxiang-lts-zh-hans.gram'},{'CyLM','cylm_model.lm','cylm_lexicon.cylx'}}) do
      local found=true
      for j=2,#v do if not host.rime.exists(v[j]) then found=false end end
      labels[#labels+1]=v[1]..(found and '：文件齐全' or '：未检出完整文件')
    end
    return table.concat(labels,'；')..'。仅检查 Rime 用户目录，不代表已参与排序；下载、切换由 CyIME 管理。'
  end)
end
function plugin.getSettingsSchema()
  return {
    {type='button',section='按键',key='enableKeys',label='启用墨然码大写与功能键',helpText='请先导入墨然码 PE 方案，停用旧兼容插件对墨然码的增强。只设置本方案的按键路由。无需插件也能使用原生方案；仅按键被拦截时启用。'},
    {type='button',section='按键',key='models',label='检查宿主已下载的候选模型',helpText='只查文件是否存在，不读取模型内容。'},
    {type='textarea',section='方案设置',key='settings',label='粘贴配置页导出的完整文本',defaultValue='',helpText='含原码回车、模糊音、纠错与个人辅助码。应用时整体替换，保留上一份；草稿不会自动生效。'},
    {type='button',section='方案设置',key='applySettings',label='备份、应用并请求重新部署',helpText='部署完成后重新切入本方案。'},
    {type='button',section='方案设置',key='restoreSettings',label='交换当前与上一份设置',helpText='不改草稿。首次应用之前没有设置时，将恢复方案默认值。'}
  }
end
return plugin
