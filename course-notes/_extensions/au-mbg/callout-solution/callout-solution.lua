local function show_solutions()
  local value = quarto.metadata.get("teaching.show-solutions")
  if value ~= nil then
    return pandoc.utils.stringify(value):lower() == "true"
  end

  local profile = os.getenv("QUARTO_PROFILE") or ""
  return profile:find("solution") ~= nil
end

local function has_class(div, class)
  for _, c in ipairs(div.classes or {}) do
    if c == class then return true end
  end
  return false
end

local function notebook_solution(title, content)
  local escaped_title = title:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;")
  -- Keep the wrapper in Markdown cells. The notebook writer splits raw blocks into raw cells.
  local blocks = pandoc.Blocks({
    pandoc.Para({pandoc.RawInline("html", "<details><summary>" .. escaped_title .. "</summary>")}),
  })
  blocks:extend(content)
  blocks:insert(pandoc.Para({pandoc.RawInline("html", "</details>")}))
  return blocks
end

return {
  Div = function(div)
    if not has_class(div, "callout-solution") then
      return nil
    end

    -- Strip entirely when not in instructor profile
    if not show_solutions() then
      return {}
    end

    local value = quarto.metadata.get("teaching.default-solution-title")
    local title = div.attributes["title"] or (value and pandoc.utils.stringify(value)) or "Solution"

    if quarto.doc.is_format("ipynb") then
      return notebook_solution(title, div.content)
    end

    return quarto.Callout({
      type = "important",
      title = title,
      collapse = true,
      content = div.content,
    })
  end
}
