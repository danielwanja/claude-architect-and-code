-- Print edition: make links usable on paper.
-- * External links whose text is not the URL get the URL as a footnote.
-- * Links whose text already is the URL stay as typeset URLs.
-- * Internal (#anchor) links become plain text.
-- * Part openers start on a right-hand page.

local function strip(u)
  return (u:gsub('^mailto:', ''):gsub('^https?://', ''):gsub('/$', ''))
end

function Link(el)
  local t = el.target
  if t:match('^#') then return el.content end
  local text = pandoc.utils.stringify(el.content)
  if strip(text) == strip(t) then
    return pandoc.RawInline('latex', '\\url{' .. t:gsub('([%%#])', '\\%1') .. '}')
  end
  local note = pandoc.Note{pandoc.Plain{pandoc.RawInline('latex',
    '\\url{' .. t:gsub('([%%#])', '\\%1') .. '}')}}
  local out = el.content
  out:insert(note)
  return out
end

function RawBlock(el)
  if el.format == 'latex' or el.format == 'tex' then
    local s = el.text:gsub('^\\clearpage\\thispagestyle{empty}\\vspace%*{0%.32\\textheight}',
      '\\cleardoublepage\\thispagestyle{empty}\\vspace*{0.32\\textheight}')
    if s ~= el.text then return pandoc.RawBlock(el.format, s) end
  end
end
