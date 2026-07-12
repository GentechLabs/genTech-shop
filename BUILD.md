# GenTech Shop MCP Server — Build Pattern Reference

## Purpose
Build and ship MCP servers for GenTech's gaming intelligence services.

## Structure
```
repo/
├── README.md            ← Service listing + badges + how to access
├── SKILL.md             ← npx skills ecosystem format (YAML frontmatter)
├── plugin.json          ← MCP plugin manifest (transport, tools, command)
├── server.py            ← FastMCP server with all tools
├── requirements.txt
└── .github/FUNDING.yml
```

## Key Commands
- **Serve (stdio):** `python server.py` (MCP stdio transport)
- **Test tools:** Import functions directly and call them
- **Push:** `git push origin main` after `git add -A && git commit`

## Pitfalls
- **FastMCP init:** Older SDK versions don't support `description=` or `version=` params — just pass the name.
- **Dollar signs in markdown:** GitHub markdown eats `$` signs in PR bodies — escape with `\$`.
- **Vault data varies:** Gaming JSON files have inconsistent structures (monk has `character` wrapper, warrior has `characters` array, vanito has flat keys). Handle each shape defensively.
- **Wishlist HTML parsing:** Steam wishlist HTML isn't standard table rows — fall back to link extraction.
