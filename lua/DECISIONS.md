# Lua: open decisions

Questions about the Lua rules that are not settled. The owner decides; the
guide then states the rule and this list drops the item.

1. **Formatter.** None is chosen. Adopt StyLua (`column_width = 120`,
   `indent_type = "Spaces"`, `indent_width = 2`, `quote_style =
   "AutoPreferDouble"`) with a `make fmt` / format-check target in each
   repository with Lua, or keep formatting to review.
2. **Linter.** None is chosen. Adopt luacheck or selene with the host globals
   (`workflow`, `json`, `regex`) declared and globals otherwise forbidden, or
   keep it to review.
3. **Line width.** 120 (`lua:line-width`, proposed), or match C++'s 130.
4. **Single-letter capitals in scenarios** (`local A = chat("A")`): allow them
   as a scenario's names for its actors, or require `snake_case`
   (`local chat_a = chat("A")`).
5. **Bundle layout for new workflows**: the script beside its host code
   (`src/<area>/<name>.lua`), or `bundles/<bundle>/main.lua`. Both occur.
