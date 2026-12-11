-- Recognize the legacy !()['course-notes/image.png'] notation before writing notebooks.
local function legacy_image(inlines, index)
  local start, target, closing = inlines[index], inlines[index + 1], inlines[index + 2]
  if start.t ~= "Str" or start.text ~= "!()[" or not target or target.t ~= "Quoted"
      or target.quotetype ~= "SingleQuote" or not closing or closing.t ~= "Str"
      or not closing.text:match("^%]") then
    return nil
  end

  local filename = pandoc.utils.stringify(target.content):match("^course%-notes/([^/]+)$")
  if filename and filename:lower():match("%.[%a%d]+$") then
    return pandoc.Image({}, "../" .. filename)
  end
end

return {
  Inlines = function(inlines)
    if not quarto.doc.is_format("ipynb") then
      return nil
    end

    local result = pandoc.Inlines({})
    local index = 1
    while index <= #inlines do
      local image = legacy_image(inlines, index)
      if image then
        result:insert(image)
        local suffix = inlines[index + 2].text:sub(2)
        if suffix ~= "" then
          result:insert(pandoc.Str(suffix))
        end
        index = index + 3
      else
        result:insert(inlines[index])
        index = index + 1
      end
    end
    return result
  end,
}
