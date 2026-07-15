---
name: reference-primer-generator
description: "Primer generator script at c:\\GenAI\\tools\\ — use automatically when asked to \"generate primer\""
metadata: 
  node_type: memory
  type: reference
  originSessionId: 89b550e7-300d-40d0-a5d1-b8932d2e10a6
---

## Primer Generator Tool

Location: `c:\GenAI\MTG\tools\generate_primer.py`
Template: `c:\GenAI\MTG\tools\primer_template.j2`

### When to use
Automatically invoke this script whenever the user says "generate primer", "create a primer scaffold", or "make a new primer" for a Commander deck.

### How to run

```powershell
cd c:\GenAI\MTG
python tools/generate_primer.py `
  --deck-file "Decklist <Name>.md" `
  --colors <e.g. BG, WUBRG, C> `
  --bg "<dark bg hex>" --bg2 "<slightly lighter>" --bg3 "<nav bg>" `
  --accent1 "<dark accent for borders>" --accent2 "<light accent for glow/text>" `
  --muted "<muted text color>" --border "<border color>" `
  --archetype "<e.g. ELF TRIBAL COMBO DRAIN>" `
  --playstyle "<e.g. JOHNNY / SPIKE>" `
  --output "c:/GenAI/MTG/primer <name>.html"
```

### What it does
1. Parses the decklist .md (auto-detects commander from `# commander` or `Commander:` section)
2. Fetches all card types from Scryfall API (~2 batch calls)
3. Uses local `images/` folder where available, falls back to Scryfall image API
4. Generates a themed HTML scaffold with all cards in grids + ✏️ placeholders for prose

### What you still need to write manually
- Overview paragraph
- Commander section description
- Section subgroupings (e.g. split Creatures into Mana Dorks / Lords / Utility)
- Key card `.row` spotlight blocks with descriptions
- Game plan steps
- Callout boxes (.box, .box.tip, .box.warn)

### Minimum info needed from user to run
- Deck file name (required)
- Color identity — e.g. BG, WUBRG, C (required for pips)
- Theme colors — accent1 (dark) and accent2 (light) at minimum; can default the rest

### Existing deck color schemes for reference
- Lathril (BG): accent1 #166534, accent2 #4ade80, bg #040a04
- Syr Konrad (B): accent1 #8b5cf6, accent2 #c4b5fd
- Yurlok (BRG): accent1 #16a34a, accent2 #4ade80, bg #060e08
- Dhalsim (GW): accent1 #c2670a, accent2 #fb923c
- Omnath (WURG): accent1 #0d9488 (teal)
- Eldrazi (C): colorless theme
