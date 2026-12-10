-- Filtre pandoc de la documentation HTML (voir la cible « docs » du Makefile).
--   * liens relatifs « .md » réécrits en « .html » (erreur si la cible manque) ;
--   * blocs mermaid transmis tels quels à la bibliothèque JavaScript ;
--   * métadonnées du modèle : titre de la page et chemin relatif vers la racine.

local source = PANDOC_STATE.input_files[1]
local source_dir = pandoc.path.directory(source)

local function rewrite_link(link)
  local path, anchor = link.target:match("^([^#]+%.md)(#?.*)$")
  if not path or path:match("^%a[%w+.-]*:") then
    return nil
  end
  local file = io.open(pandoc.path.join({ source_dir, path }), "r")
  if not file then
    error(source .. " : lien cassé vers " .. path)
  end
  file:close()
  link.target = path:gsub("DOCS%.md$", "index.md"):gsub("%.md$", ".html") .. anchor
  return link
end

local function keep_mermaid(block)
  if not block.classes:includes("mermaid") then
    return nil
  end
  local text = block.text:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;")
  return pandoc.RawBlock("html", '<pre class="mermaid">' .. text .. "</pre>")
end

local function set_metadata(doc)
  local title = source
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" then
      title = pandoc.utils.stringify(block)
      break
    end
  end
  doc.meta.pagetitle = title
  doc.meta.root = ("../"):rep(select(2, source:gsub("/", "")))
  doc.blocks:walk({
    CodeBlock = function(block)
      if block.classes:includes("mermaid") then
        doc.meta.mermaid = true
      end
    end,
  })
  return doc
end

return {
  { Pandoc = set_metadata },
  { Link = rewrite_link, CodeBlock = keep_mermaid },
}
