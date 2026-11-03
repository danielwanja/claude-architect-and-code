-- Prompts (code blocks starting with "# Prompt") get a labeled clay box.
-- Other code blocks without a highlighted language get a plain gray box.
local known = {ts=1,tsx=1,typescript=1,javascript=1,js=1,json=1,bash=1,
  sh=1,yaml=1,yml=1,markdown=1,md=1,sql=1,php=1,html=1,css=1}

local function latex_box(opts, text)
  return pandoc.RawBlock('latex',
    '\\begin{tcolorbox}[' .. opts .. ']\n' ..
    '\\begin{Verbatim}[fontsize=\\small,breaklines=true,breakanywhere=true]\n' ..
    text .. '\n\\end{Verbatim}\n\\end{tcolorbox}')
end

function CodeBlock(el)
  local is_prompt = el.text:match('^# Prompt[^\n]*\n')
  if FORMAT:match('latex') then
    if is_prompt then
      local body = el.text:gsub('^# Prompt[^\n]*\n', '')
      return latex_box('colback=clay!6,colframe=clay,boxrule=0pt,' ..
        'leftrule=3pt,arc=0pt,left=8pt,right=6pt,top=4pt,bottom=4pt,' ..
        'breakable,title={\\sffamily\\bfseries\\small Prompt},' ..
        'coltitle=clay,colbacktitle=clay!6,attach title to upper,' ..
        'after title={\\par}', body)
    end
    local lang = el.classes[1]
    if not lang or not known[lang] then
      return latex_box('colback=black!3,colframe=black!12,boxrule=0.4pt,' ..
        'arc=2pt,left=6pt,right=6pt,top=3pt,bottom=3pt,breakable', el.text)
    end
  elseif FORMAT:match('epub') or FORMAT:match('html') then
    if is_prompt then
      local body = el.text:gsub('^# Prompt[^\n]*\n', '')
      return pandoc.Div({pandoc.Para{pandoc.Strong{pandoc.Str('Prompt')}},
        pandoc.CodeBlock(body)}, {class='prompt'})
    end
  end
end

-- Inline code: allow line breaks after / . - _ so long paths don't overflow.
local function tex_escape(s)
  s = s:gsub('\\', '\0BS\0')
  s = s:gsub('([{}$&#%%_])', '\\%1')
  s = s:gsub('~', '\\textasciitilde{}'):gsub('%^', '\\textasciicircum{}')
  s = s:gsub('\0BS\0', '\\textbackslash{}')
  return s
end

function Code(el)
  if not FORMAT:match('latex') then return nil end
  local s = tex_escape(el.text)
  s = s:gsub('([/%.%-])', '%1\\allowbreak{}')
  s = s:gsub('(\\_)', '%1\\allowbreak{}')
  return pandoc.RawInline('latex', '\\texttt{' .. s .. '}')
end
