---
name: reference-commanderspellbook-api
description: Commander Spellbook API usage — how to find combos from a decklist programmatically
metadata: 
  node_type: memory
  type: reference
  originSessionId: d5810efb-ca1b-48e7-aaf5-f63e549098c4
---

## Commander Spellbook API — Find My Combos

Base URL: `https://backend.commanderspellbook.com/`

### Find combos from a decklist

**POST** `https://backend.commanderspellbook.com/find-my-combos/`

Content-Type: `application/json`

Request body schema (`DeckRequest`):
```json
{
  "commanders": [ { "card": "Omnath, Locus of Creation", "quantity": 1 } ],
  "main":       [ { "card": "Lotus Cobra", "quantity": 1 }, ... ]
}
```

- Field is `main` (NOT `cards`) for the 99
- Each entry is a `CardInDeckRequest`: `{ "card": "<exact name>", "quantity": <int, default 1> }`
- `quantity` is optional (defaults to 1)
- Max 600 cards in `main`, max 12 in `commanders`

### Response structure

```json
{
  "results": {
    "included": [ ...combos fully in deck... ],
    "almostIncluded": [ ...combos missing 1+ cards... ],
    "almostIncludedByAddingColors": [ ... ],
    "includedByChangingCommanders": [ ... ]
  }
}
```

Each combo object:
- `combo.uses[i].card.name` — card name
- `combo.produces[i].feature.name` — result (e.g. "Infinite landfall triggers")
- `combo.description` — step-by-step text from Commander Spellbook
- `combo.bracketTag` — power level: E = Elevated, S = Storm Scale (very powerful)
- `combo.notablePrerequisites` — conditions needed beyond the listed cards

### Search variants directly

**GET** `https://backend.commanderspellbook.com/variants/?q=card%3A%22Card+Name%22+card%3A%22Card+Name%22`

Returns combos containing those specific cards.

### OpenAPI schema

`https://backend.commanderspellbook.com/schema/?format=json`

### PowerShell pattern used in this project

```powershell
$lines = Get-Content "c:\GenAI\MTG\Decklist Omnath.md"
$cards = @()
$inSideboard = $false
foreach ($line in $lines) {
    if ($line -match "SIDEBOARD|Commander:") { $inSideboard = $true; continue }
    if ($inSideboard) { continue }
    if ($line -match "^# 1 (.+)") { $cards += $matches[1].Trim() }
}
$body = @{
    commanders = @(@{ card = "Omnath, Locus of Creation" })
    main = $cards | ForEach-Object { @{ card = $_ } }
} | ConvertTo-Json -Depth 4
$r = Invoke-RestMethod -Uri "https://backend.commanderspellbook.com/find-my-combos/" -Method POST -Body $body -ContentType "application/json"
# $r.results.included = fully assembled combos
# $r.results.almostIncluded = 1-card-away combos
```

### Key gotchas
- The field name is `main`, not `cards` — using `cards` silently returns 0 results
- No API key required
- No auth headers required (unlike Scryfall which needs User-Agent + Accept)
