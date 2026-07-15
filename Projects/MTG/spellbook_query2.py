import requests
import json
import re
import os

def parse_decklist(filepath, commander_override=None):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.splitlines()

    commander = None
    main_cards = []
    in_sideboard = False
    commander_section = False

    for line in lines:
        stripped = line.strip()

        # Detect sideboard
        if re.search(r'SIDEBOARD', stripped, re.IGNORECASE):
            in_sideboard = True
            continue

        # Detect commander section (line is exactly "# commander" or "Commander:" or "commander:")
        if re.match(r'^#?\s*commander\s*:?\s*$', stripped, re.IGNORECASE):
            commander_section = True
            in_sideboard = False
            continue

        # Detect maindeck section - reset sideboard
        if re.match(r'^#?\s*maindeck\s*:?\s*$', stripped, re.IGNORECASE):
            in_sideboard = False
            continue

        # Parse card lines: # 1 Card Name or # 13 Forest
        m = re.match(r'^#\s+(\d+)\s+(.+)$', stripped)
        if m:
            qty = int(m.group(1))
            name = m.group(2).strip()

            if commander_section:
                commander = name
                commander_section = False
            elif not in_sideboard:
                main_cards.append(name)

    if commander_override:
        commander = commander_override

    # Remove commander from main if present
    main_cards_clean = [c for c in main_cards if c != commander]

    return commander, main_cards_clean


def query_spellbook(commander, main_cards):
    url = "https://backend.commanderspellbook.com/find-my-combos/"
    payload = {
        "commanders": [{"card": commander}],
        "main": [{"card": c} for c in main_cards]
    }
    headers = {"Content-Type": "application/json"}
    resp = requests.post(url, json=payload, headers=headers, timeout=60)
    resp.raise_for_status()
    return resp.json()


def format_combo(combo, deck_card_names_lower, commander_name_lower):
    card_names = [u['card']['name'] for u in combo.get('uses', [])]
    results = [p['feature']['name'] for p in combo.get('produces', [])]
    description = combo.get('description', '')

    # Determine missing cards: cards in uses that are NOT in the deck (and not the commander)
    missing = []
    for u in combo.get('uses', []):
        name = u['card']['name']
        if name.lower() not in deck_card_names_lower and name.lower() != commander_name_lower:
            missing.append(name)

    return {
        'id': combo.get('id', ''),
        'cards': card_names,
        'produces': results,
        'description': description,
        'missing_cards': missing
    }


decks = [
    ("Decklist Lathril.md",           "Lathril, Blade of the Elves"),
    ("Decklist Omnath.md",             "Omnath, Locus of Creation"),
    ("Decklist Syr Konrad.md",         "Syr Konrad, the Grim"),
    ("Decklist Yurlok.md",             "Yurlok of Scorch Thrash"),
    ("Decklist Dhalsim.md",            "Dhalsim, Pliable Pacifist"),
    ("Decklist Jurassic Park Dinos.md","Pantlaza, Sun-Favored"),
    ("Decklist Slivers.md",            "Sliver Gravemother"),
    ("Decklist Ruxa.md",               "Ruxa, Patient Professor"),
]

all_results = {}

for filename, commander_name in decks:
    filepath = os.path.join("c:/GenAI", filename)
    print(f"\n{'='*60}")
    print(f"Processing: {filename} | Commander: {commander_name}")

    try:
        commander, main_cards = parse_decklist(filepath, commander_name)
        deck_lower = {c.lower() for c in main_cards}
        cmd_lower = commander.lower()

        print(f"  Parsed commander: {commander}")
        print(f"  Main deck cards: {len(main_cards)}")

        raw_data = query_spellbook(commander, main_cards)

        included_raw = raw_data.get('results', {}).get('included', [])
        almost_raw = raw_data.get('results', {}).get('almostIncluded', [])

        print(f"  Included combos: {len(included_raw)}")
        print(f"  Almost included: {len(almost_raw)}")

        included_fmt = [format_combo(c, deck_lower, cmd_lower) for c in included_raw]
        almost_fmt = [format_combo(c, deck_lower, cmd_lower) for c in almost_raw]

        all_results[filename] = {
            'commander': commander,
            'main_card_count': len(main_cards),
            'included': included_fmt,
            'almostIncluded': almost_fmt,
        }

    except Exception as e:
        print(f"  ERROR: {e}")
        import traceback
        traceback.print_exc()
        all_results[filename] = {'error': str(e), 'commander': commander_name}

# Save
with open("c:/GenAI/spellbook_results2.json", "w", encoding="utf-8") as f:
    json.dump(all_results, f, indent=2, ensure_ascii=False)

print("\n\n=== FULL RESULTS ===\n")

for filename, res in all_results.items():
    deck_name = filename.replace("Decklist ", "").replace(".md", "")
    print(f"\n{'#'*70}")
    print(f"DECK: {deck_name}")
    print(f"Commander: {res.get('commander', 'N/A')}")
    print(f"{'#'*70}")

    if 'error' in res:
        print(f"ERROR: {res['error']}")
        continue

    included = res['included']
    almost = res['almostIncluded']

    print(f"\n--- INCLUDED COMBOS ({len(included)}) ---")
    if not included:
        print("  (none)")
    for i, combo in enumerate(included, 1):
        print(f"\n  [{i}] Cards: {', '.join(combo['cards'])}")
        print(f"       Produces: {', '.join(combo['produces'])}")
        print(f"       Description: {combo['description']}")

    print(f"\n--- ALMOST INCLUDED ({len(almost)}) ---")
    if not almost:
        print("  (none)")
    for i, combo in enumerate(almost, 1):
        print(f"\n  [{i}] Cards: {', '.join(combo['cards'])}")
        print(f"       Produces: {', '.join(combo['produces'])}")
        print(f"       MISSING: {', '.join(combo['missing_cards']) if combo['missing_cards'] else '(check manually)'}")
        print(f"       Description: {combo['description']}")

print("\n\nDone!")
