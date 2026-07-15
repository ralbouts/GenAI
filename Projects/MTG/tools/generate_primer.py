#!/usr/bin/env python3
"""
MTG Commander Primer Generator
Generates an HTML primer scaffold from a decklist .md file.

Usage:
    python generate_primer.py --deck-file "c:/GenAI/Decklist Lathril.md" \
        --colors BG \
        --bg "#040a04" --bg2 "#0b140b" --bg3 "#101a10" \
        --accent1 "#166534" --accent2 "#4ade80" \
        --muted "#4d7a4d" --border "#182818" \
        --archetype "ELF TRIBAL COMBO DRAIN" \
        --playstyle "JOHNNY / SPIKE"
"""

import argparse
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

import requests
from jinja2 import Environment, FileSystemLoader

SCRYFALL_COLLECTION_URL = "https://api.scryfall.com/cards/collection"
SCRYFALL_HEADERS = {"User-Agent": "MTGPrimerGenerator/1.0", "Accept": "application/json"}
IMAGES_DIR = Path("c:/GenAI/images")

COLOR_PIPS = {
    "W": ("W", "pip-w"),
    "U": ("U", "pip-u"),
    "B": ("B", "pip-b"),
    "R": ("R", "pip-r"),
    "G": ("G", "pip-g"),
    "C": ("C", "pip-c"),
}


def parse_decklist(filepath):
    """Return (commander_name, [(card_name, qty), ...]) from a decklist .md file."""
    lines = Path(filepath).read_text(encoding="utf-8").splitlines()
    commander = None
    cards = []
    in_commander_section = False
    in_sideboard = False

    for line in lines:
        s = line.strip()
        if not s:
            continue

        lower = s.lower()
        if lower in ("# commander", "commander:"):
            in_commander_section = True
            in_sideboard = False
            continue
        if "sideboard" in lower:
            in_sideboard = True
            in_commander_section = False
            continue

        m = re.match(r"^#\s+(\d+)\s+(.+)$", s)
        if m:
            qty, name = int(m.group(1)), m.group(2).strip()
            if in_commander_section:
                commander = name
                in_commander_section = False
            elif not in_sideboard:
                cards.append((name, qty))

    return commander, cards


def local_image(card_name):
    """Return a relative image path if the local file exists, else None."""
    plain = card_name + ".jpg"
    if (IMAGES_DIR / plain).exists():
        return "images/" + plain
    # Some images are saved with URL-encoded names (e.g. Nature%27s Lore.jpg).
    # Double-encode the % so browsers resolve the path to the literal filename.
    encoded = urllib.parse.quote(card_name + ".jpg", safe=" ")
    if (IMAGES_DIR / encoded).exists():
        return "images/" + encoded.replace("%", "%25")
    return None


def scryfall_image(card_name):
    return f"https://api.scryfall.com/cards/named?fuzzy={urllib.parse.quote(card_name)}&format=image&version=normal"


def best_image(card_name):
    return local_image(card_name) or scryfall_image(card_name)


def fetch_scryfall(card_names):
    """Fetch Scryfall card objects for a list of names. Returns {name: card_dict}."""
    result = {}
    names = list(set(card_names))
    for i in range(0, len(names), 75):
        batch = names[i : i + 75]
        resp = requests.post(
            SCRYFALL_COLLECTION_URL,
            headers=SCRYFALL_HEADERS,
            json={"identifiers": [{"name": n} for n in batch]},
        )
        resp.raise_for_status()
        data = resp.json()
        for card in data.get("data", []):
            result[card["name"]] = card
        for nf in data.get("not_found", []):
            print(f"  [warn] not found: {nf.get('name', nf)}", file=sys.stderr)
        if i + 75 < len(names):
            time.sleep(0.1)
    return result


def get_oracle_text(d):
    """Return full oracle text, joining both faces for double-faced cards."""
    text = d.get("oracle_text", "")
    if not text and "card_faces" in d:
        text = " ".join(f.get("oracle_text", "") for f in d["card_faces"])
    return text


def count_functional_tags(cards, scryfall_data):
    """Count cards by functional role using oracle text heuristics.

    A card can belong to multiple categories (e.g. Growth Spiral is ramp + draw).
    Counts are per-card (not per-copy), matching how primers list stats.
    """
    counts = {"ramp": 0, "draw": 0, "wipes": 0, "removal": 0,
              "tutors": 0, "protection": 0, "win_con": 0}

    for name, qty in cards:
        d = scryfall_data.get(name, {})
        type_line = d.get("type_line", "")
        text = get_oracle_text(d).lower()
        is_land = "land" in type_line.lower()

        # RAMP — extra mana or land acceleration (skip lands themselves)
        if not is_land and (
            re.search(r"search your library for \S*\s*land", text) or
            re.search(r"put.{0,25}land.{0,35}(onto|into) the battlefield", text) or
            re.search(r"play (an additional|\d+ additional) land", text) or
            re.search(r"\badd \{", text)
        ):
            counts["ramp"] += qty

        # CARD DRAW
        if re.search(r"draw (a|\d+|x) card", text):
            counts["draw"] += qty

        # BOARD WIPES — mass removal
        if (
            re.search(r"destroy all (creatures|permanents|nonland)", text) or
            re.search(r"exile all creatures", text) or
            re.search(r"deals? \d+ damage to each (creature|player and each creature)", text) or
            re.search(r"all creatures get -\d+/-\d+", text) or
            re.search(r"return all (creatures|permanents)", text)
        ):
            counts["wipes"] += qty
        # REMOVAL — targeted (mutually exclusive with board wipes)
        elif (
            re.search(r"(destroy|exile) target (creature|permanent|artifact|enchantment|planeswalker|nonland)", text) or
            re.search(r"counter target (spell|creature spell|instant|sorcery|activated|triggered)", text) or
            re.search(r"target (creature|permanent).{0,30}gets? -\d+/-\d+", text)
        ):
            counts["removal"] += qty

        # TUTORS — search library for a non-land card
        if (
            re.search(r"search your library for (a |an )?\S*(creature|instant|sorcery|enchantment|artifact|permanent|card)", text) and
            not re.search(r"search your library for \S*\s*land\b", text)
        ):
            counts["tutors"] += qty

        # PROTECTION — grants hexproof/shroud/indestructible to your permanents
        if re.search(r"\b(hexproof|shroud|indestructible)\b", text) and re.search(
            r"(you control|target (permanent|creature|artifact|enchantment)|permanents you|creatures you)", text
        ):
            counts["protection"] += qty

        # WIN CONDITIONS
        if (
            re.search(r"you win the game", text) or
            re.search(r"(each|all) opponents? (lose|loses) the game", text) or
            re.search(r"(each|all) opponents? (lose|loses).{0,15}life equal", text) or
            re.search(r"deal(s)? damage to (each|all) opponent", text)
        ):
            counts["win_con"] += qty

    return counts


def categorize(cards, scryfall_data):
    """Return dict of category -> [(name, qty, card_data), ...]."""
    cats = {k: [] for k in ("Creatures", "Instants", "Sorceries", "Enchantments", "Artifacts", "Planeswalkers", "Lands")}
    for name, qty in cards:
        d = scryfall_data.get(name, {})
        tl = d.get("type_line", "")
        if "Land" in tl:
            cats["Lands"].append((name, qty, d))
        elif "Creature" in tl:
            cats["Creatures"].append((name, qty, d))
        elif "Planeswalker" in tl:
            cats["Planeswalkers"].append((name, qty, d))
        elif "Enchantment" in tl:
            cats["Enchantments"].append((name, qty, d))
        elif "Artifact" in tl:
            cats["Artifacts"].append((name, qty, d))
        elif "Instant" in tl:
            cats["Instants"].append((name, qty, d))
        elif "Sorcery" in tl:
            cats["Sorceries"].append((name, qty, d))
        else:
            cats.setdefault("Other", []).append((name, qty, d))
    return cats


def card_entries(cat_list):
    return [
        {
            "name": name,
            "qty": qty,
            "image": best_image(name),
            "type_line": data.get("type_line", ""),
            "mana_cost": data.get("mana_cost", ""),
        }
        for name, qty, data in cat_list
    ]


def main():
    parser = argparse.ArgumentParser(description="Generate an MTG Commander primer HTML scaffold")
    parser.add_argument("--deck-file", required=True)
    parser.add_argument("--commander", help="Override auto-detected commander name")
    parser.add_argument("--title", help="Title override (defaults to commander name)")
    parser.add_argument("--subtitle", default="COMMANDER DECK PRIMER")
    parser.add_argument("--archetype", default="")
    parser.add_argument("--playstyle", default="")
    parser.add_argument("--colors", default="", help="e.g. BG, WUBRG, C")
    parser.add_argument("--bg",      default="#0a0a0a")
    parser.add_argument("--bg2",     default="#111111")
    parser.add_argument("--bg3",     default="#161616")
    parser.add_argument("--accent1", default="#444444", help="Dark accent (borders, headings)")
    parser.add_argument("--accent2", default="#aaaaaa", help="Light accent (glow, highlights)")
    parser.add_argument("--muted",   default="#666666")
    parser.add_argument("--border",  default="#222222")
    parser.add_argument("--text",    default="#e0e0e0")
    parser.add_argument("--output",  help="Output .html path")
    parser.add_argument("--no-scryfall", action="store_true", help="Skip Scryfall API calls")
    args = parser.parse_args()

    print(f"Parsing {args.deck_file} ...")
    file_commander, cards = parse_decklist(args.deck_file)
    commander_name = args.commander or file_commander
    if not commander_name:
        sys.exit("Error: commander not detected — use --commander 'Name'")

    title = args.title or commander_name.upper()

    scryfall_data = {}
    if not args.no_scryfall:
        all_names = [commander_name] + [n for n, _ in cards]
        print(f"Fetching {len(set(all_names))} cards from Scryfall ...")
        scryfall_data = fetch_scryfall(all_names)
        print(f"  Got data for {len(scryfall_data)} cards.")

    cmd_data = scryfall_data.get(commander_name, {})
    cats = categorize(cards, scryfall_data)

    land_count = sum(qty for _, qty, _ in cats["Lands"])
    total_cards = sum(qty for _, qty in cards) + 1
    tag_counts = count_functional_tags(cards, scryfall_data)

    pips = [COLOR_PIPS[c] for c in args.colors.upper() if c in COLOR_PIPS]

    output_path = args.output or f"c:/GenAI/primer {commander_name.lower()}.html"

    tools_dir = Path(__file__).parent
    env = Environment(loader=FileSystemLoader(str(tools_dir)), autoescape=False)
    template = env.get_template("primer_template.j2")

    html = template.render(
        title=title,
        commander_name=commander_name,
        commander_image=best_image(commander_name),
        commander_type=cmd_data.get("type_line", "Legendary Creature"),
        commander_mana=cmd_data.get("mana_cost", ""),
        subtitle=args.subtitle,
        archetype=args.archetype,
        playstyle=args.playstyle,
        pips=pips,
        total_cards=total_cards,
        land_count=land_count,
        bg=args.bg, bg2=args.bg2, bg3=args.bg3,
        accent1=args.accent1, accent2=args.accent2,
        muted=args.muted, border=args.border, text_color=args.text,
        creatures=card_entries(cats["Creatures"]),
        instants=card_entries(cats["Instants"]),
        sorceries=card_entries(cats["Sorceries"]),
        enchantments=card_entries(cats["Enchantments"]),
        artifacts=card_entries(cats["Artifacts"]),
        planeswalkers=card_entries(cats["Planeswalkers"]),
        lands=card_entries(cats["Lands"]),
        cats=cats,
        ramp_count=tag_counts["ramp"],
        draw_count=tag_counts["draw"],
        wipes_count=tag_counts["wipes"],
        removal_count=tag_counts["removal"],
        tutors_count=tag_counts["tutors"],
        protection_count=tag_counts["protection"],
        win_con_count=tag_counts["win_con"],
    )

    Path(output_path).write_text(html, encoding="utf-8")
    print(f"\nGenerated: {output_path}")
    print(f"\nDeck summary:")
    print(f"  Commander : {commander_name}")
    print(f"  Total     : {total_cards} cards")
    for cat, entries in cats.items():
        if entries:
            print(f"  {cat:<14}: {len(entries)}")
    print(f"\nFunctional tags (auto-detected):")
    for tag, count in tag_counts.items():
        print(f"  {tag:<14}: {count}")


if __name__ == "__main__":
    main()
