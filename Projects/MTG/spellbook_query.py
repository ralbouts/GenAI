import requests
import json
import re

def parse_decklist(filepath, commander_override=None):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.splitlines()

    commander = None
    main_cards = []
    in_sideboard = False
    commander_section = False
    maindeck_section = False

    for line in lines:
        stripped = line.strip()

        # Detect sideboard
        if re.search(r'SIDEBOARD', stripped, re.IGNORECASE):
            in_sideboard = True
            continue

        # Detect commander section
        if re.match(r'^#?\s*commander\s*:?\s*$', stripped, re.IGNORECASE):
            commander_section = True
            in_sideboard = False
            continue

        # Detect maindeck section
        if re.match(r'^#?\s*maindeck\s*:?\s*$', stripped, re.IGNORECASE):
            maindeck_section = True
            commander_section = False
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
                # Add card (expand by qty for uniqueness but API just needs names)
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


def format_combo(combo):
    card_names = [u['card']['name'] for u in combo.get('uses', [])]
    results = [p['feature']['name'] for p in combo.get('produces', [])]
    description = combo.get('description', '')
    return {
        'cards': card_names,
        'produces': results,
        'description': description
    }


def format_almost(combo):
    c = format_combo(combo)
    missing = [u['card']['name'] for u in combo.get('requires', []) if not u.get('inDeck', True)]
    # almostIncluded items have 'missingCards' or check 'notIncluded' usage
    # The API returns almostIncluded with info about which cards are missing
    c['missing_cards'] = missing
    return c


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

# Eldrazi deck appears identical to Slivers, skip or note
# ("Decklist Eldrazi.md", "Zhulodok, Void Gorger"),

import os

all_results = {}

for filename, commander_name in decks:
    filepath = os.path.join("c:/GenAI", filename)
    print(f"\n{'='*60}")
    print(f"Processing: {filename} | Commander: {commander_name}")

    try:
        commander, main_cards = parse_decklist(filepath, commander_name)
        print(f"  Parsed commander: {commander}")
        print(f"  Main deck cards: {len(main_cards)}")

        data = query_spellbook(commander, main_cards)

        included = data.get('results', {}).get('included', [])
        almost = data.get('results', {}).get('almostIncluded', [])

        print(f"  Included combos: {len(included)}")
        print(f"  Almost included: {len(almost)}")

        all_results[filename] = {
            'commander': commander,
            'included': [format_combo(c) for c in included],
            'almostIncluded': []
        }

        # Format almostIncluded - check actual structure
        for combo in almost:
            c = format_combo(combo)
            # Try to find missing cards from the API response
            # almostIncluded items may have 'notInDeck' structure
            missing = []
            for u in combo.get('uses', []):
                card_info = u.get('card', {})
                # Check if there's an indicator it's not in deck
                if not u.get('inDeck', True):
                    missing.append(card_info.get('name', ''))
            c['missing_cards'] = missing
            all_results[filename]['almostIncluded'].append(c)

    except Exception as e:
        print(f"  ERROR: {e}")
        import traceback
        traceback.print_exc()
        all_results[filename] = {'error': str(e), 'commander': commander_name}

# Save raw results for inspection
with open("c:/GenAI/spellbook_results.json", "w", encoding="utf-8") as f:
    json.dump(all_results, f, indent=2, ensure_ascii=False)

print("\n\nDone! Results saved to c:/GenAI/spellbook_results.json")
print("\n=== SUMMARY ===")
for fname, res in all_results.items():
    if 'error' in res:
        print(f"{fname}: ERROR - {res['error']}")
    else:
        print(f"{fname} ({res['commander']}): {len(res['included'])} combos, {len(res['almostIncluded'])} almost")
