#!/usr/bin/env python3
"""
deck_health.py - MTG Commander deck health checker
Usage: python tools/deck_health.py "Decklist Omnath.md"
Output: deck_health_<name>.html  (same folder as the decklist)
"""

import sys
import json
import re
import time
import textwrap
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path
from datetime import date

# ── TARGETS ─────────────────────────────────────────────────────────────────
CATEGORIES = {
    "ramp":       {"green": 10, "amber": 7,  "label": "Ramp"},
    "draw":       {"green": 10, "amber": 7,  "label": "Card Draw"},
    "removal":    {"green": 8,  "amber": 5,  "label": "Removal"},
    "wipe":       {"green": 3,  "amber": 2,  "label": "Board Wipes"},
    "tutor":      {"green": 3,  "amber": 1,  "label": "Tutors"},
    "protection": {"green": 3,  "amber": 1,  "label": "Protection"},
    "wincon":     {"green": 3,  "amber": 2,  "label": "Win Cons"},
}

SCRYFALL_HEADERS = {
    "User-Agent": "MTGDeckHealth/1.0",
    "Accept":     "application/json",
}


# ── SCRYFALL ─────────────────────────────────────────────────────────────────

def _http(req, retries=5):
    """Execute an HTTP request with exponential backoff on 429/503."""
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < retries - 1:
                wait = 2 ** attempt * 3
                print(f"  HTTP {e.code}, retrying in {wait}s...")
                time.sleep(wait)
            else:
                raise


def scryfall_post(url, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={
        **SCRYFALL_HEADERS,
        "Content-Type": "application/json",
    })
    return _http(req)


def scryfall_get(url):
    req = urllib.request.Request(url, headers=SCRYFALL_HEADERS)
    return _http(req)


def fetch_cards(names):
    """Fetch card objects from Scryfall in batches of 75. Falls back to fuzzy per-card."""
    results = {}
    batches = [names[i:i+75] for i in range(0, len(names), 75)]

    for batch in batches:
        payload = {"identifiers": [{"name": n} for n in batch]}
        resp = scryfall_post("https://api.scryfall.com/cards/collection", payload)
        for card in resp.get("data", []):
            results[card["name"].lower()] = card
            # MDFCs: also store under front-face name so "Ondu Inversion" finds "Ondu Inversion // Ondu Sea Gate"
            if " // " in card["name"]:
                results[card["name"].split(" // ")[0].strip().lower()] = card
        # Retry not-found cards with fuzzy lookup
        for nf in resp.get("not_found", []):
            name = nf.get("name", "")
            try:
                time.sleep(0.1)
                enc = urllib.parse.quote(name, safe="")
                card = scryfall_get(f"https://api.scryfall.com/cards/named?fuzzy={enc}")
                results[name.lower()] = card
                results[card["name"].lower()] = card
                if " // " in card["name"]:
                    results[card["name"].split(" // ")[0].strip().lower()] = card
            except Exception:
                print(f"  WARNING: not found on Scryfall: {name}")
        time.sleep(0.1)

    return results


# ── CATEGORISATION ───────────────────────────────────────────────────────────

def oracle(card):
    """Combined oracle text for DFCs."""
    if "card_faces" in card:
        return " \n ".join(f.get("oracle_text", "") for f in card["card_faces"]).lower()
    return card.get("oracle_text", "").lower()


def type_line(card):
    if "card_faces" in card:
        return " ".join(f.get("type_line", "") for f in card["card_faces"]).lower()
    return card.get("type_line", "").lower()


def categorize(card):
    txt  = oracle(card)
    typ  = type_line(card)
    kw   = [k.lower() for k in card.get("keywords", [])]
    prod = card.get("produced_mana", [])
    cats = set()

    # ── RAMP ────────────────────────────────────────────────────────────────
    # Anything that produces mana (except basic lands themselves)
    if prod and "basic" not in typ:
        cats.add("ramp")
    # Land fetchers
    if re.search(r"search your library for (up to \w+ )?(basic )?land", txt):
        cats.add("ramp")
    # Extra land drops
    if re.search(r"you may play (an? |one |two |\d+ )?additional land", txt):
        cats.add("ramp")
    # Land to battlefield directly
    if re.search(r"put (a |that |the )?land card.{0,40}onto the battlefield", txt):
        cats.add("ramp")

    # ── CARD DRAW ────────────────────────────────────────────────────────────
    if re.search(r"draw (a|\d+|x|two|three|four|five) cards?", txt):
        cats.add("draw")
    # Triggered draw engines ("whenever … draw a card")
    if "whenever" in txt and "draw a card" in txt:
        cats.add("draw")
    # Impulse draw / look at top
    if re.search(r"look at the top \d+ cards?.{0,60}put (one|a card|them)", txt):
        cats.add("draw")

    # ── REMOVAL (single target) ───────────────────────────────────────────────
    if re.search(r"(destroy|exile) target (creature|permanent|nonland|artifact|enchantment|planeswalker)", txt):
        cats.add("removal")
    if re.search(r"counter target (spell|creature spell|instant|sorcery|activated|triggered)", txt):
        cats.add("removal")
    if re.search(r"return target (creature|permanent|nonland).{0,50}(hand|library)", txt):
        cats.add("removal")
    # Damage-based removal (Lightning Bolt style)
    if re.search(r"deals? \d+ damage to (target|any) (creature|player|planeswalker)", txt):
        cats.add("removal")

    # ── BOARD WIPES ──────────────────────────────────────────────────────────
    if re.search(r"(destroy|exile) all (creatures|permanents|nonland permanents|artifacts|enchantments)", txt):
        cats.add("wipe")
    if re.search(r"all creatures (get|have|deal|fight)", txt):
        cats.add("wipe")
    if re.search(r"each (creature|player).{0,30}(deals damage|gets -\d)", txt):
        cats.add("wipe")
    if re.search(r"(sacrifices?|sacrifice) (all|each) (creature|permanent)", txt):
        cats.add("wipe")
    # "each player sacrifices all other nonland permanents" — Tragic Arrogance style
    if re.search(r"sacrifices? all (other )?(nonland )?(creatures?|permanents?)", txt):
        cats.add("wipe")
    # "Destroy X target artifacts and/or enchantments" — Heliod's Intervention style
    if re.search(r"destroy x target (creatures?|artifacts?|enchantments?|permanents?)", txt):
        cats.add("wipe")

    # ── TUTORS ───────────────────────────────────────────────────────────────
    # Non-land search
    if re.search(r"search your library for (a|an|up to \w+) (instant|sorcery|creature|artifact|enchantment|permanent|card)", txt):
        if not re.search(r"search your library for.{0,20}land card", txt):
            cats.add("tutor")
    # Non-basic land tutors (Crop Rotation, Expedition Map etc.)
    land_search = re.search(r"search your library for (up to \d+ )?land cards?", txt)
    if land_search:
        # Check if it can get non-basics
        context = txt[land_search.start():land_search.start()+80]
        if "basic" not in context:
            cats.add("tutor")

    # ── PROTECTION ────────────────────────────────────────────────────────────
    # Spells that GRANT hexproof / indestructible to your stuff
    if re.search(r"(creatures?|permanents?|artifacts?).{0,30}(you control|you own).{0,30}(gain|have|get).{0,20}(hexproof|indestructible|shroud)", txt):
        cats.add("protection")
    if re.search(r"(gain|gets?|have) (hexproof|indestructible|shroud) (until|for)", txt):
        cats.add("protection")
    if re.search(r"(spells?|abilities).{0,30}can't (destroy|exile|target) (them|it|permanents you)", txt):
        cats.add("protection")
    if "can't be countered" in txt and "spells you control" in txt:
        cats.add("protection")
    if re.search(r"prevent all (combat )?damage (that would be dealt to|dealt to) (it|them|creatures you)", txt):
        cats.add("protection")
    # Flicker-based protection (Semester's End etc.)
    if re.search(r"exile (any number of|each|all) (target )?(creatures?|permanents?) (you control|owned)", txt):
        if re.search(r"return (them|those cards|those permanents).{0,60}battlefield", txt):
            cats.add("protection")

    # ── WIN CONS ─────────────────────────────────────────────────────────────
    if "you win the game" in txt:
        cats.add("wincon")
    # Mass damage to all opponents
    if re.search(r"deals? \d+ damage to (each opponent|all opponents|each player|each other player)", txt):
        cats.add("wincon")
    # ETB damage engines (Purphoros, Blood Artist etc.)
    if re.search(r"whenever.{0,60}enters.{0,60}deals? \d+ damage", txt):
        cats.add("wincon")
    # Overrun / pump effects (Craterhoof, Finale of Devastation)
    if re.search(r"creatures you control get \+\d+/\+\d+.{0,60}trample", txt):
        cats.add("wincon")
    if re.search(r"gets \+x/\+x.{0,60}trample", txt):
        cats.add("wincon")
    # Drain life (Gray Merchant, Blood Artist etc.)
    if re.search(r"(each opponent|each player) loses? \d+ life.{0,30}(you gain|gain \d+)", txt):
        cats.add("wincon")
    if re.search(r"whenever.{0,60}(dies|leaves the battlefield).{0,60}(loses? \d+ life|you gain \d+ life)", txt):
        cats.add("wincon")

    return sorted(cats)


# ── DECKLIST PARSER ──────────────────────────────────────────────────────────

def parse_decklist(path):
    commander = None
    main = []
    description = None
    in_sideboard = False
    in_commander_block = False

    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()

        m_desc = re.match(r"#\s*Description:\s*(.+)", line, re.I)
        if m_desc:
            description = m_desc.group(1).strip()
            continue

        if re.search(r"^#?\s*sideboard", line, re.I):
            in_sideboard = True
            in_commander_block = False
            continue
        if re.search(r"^#?\s*commander\s*:?\s*$", line, re.I):
            in_commander_block = True
            in_sideboard = False
            continue

        m = re.match(r"#?\s*1\s+(.+)", line)
        if not m:
            continue
        name = m.group(1).strip().lstrip("#").strip()
        if not name:
            continue

        if in_commander_block:
            commander = name
            in_commander_block = False
        elif not in_sideboard:
            main.append(name)

    return commander, main, description


# ── HTML RENDERER ─────────────────────────────────────────────────────────────

def status(cat, count):
    t = CATEGORIES[cat]
    if count >= t["green"]: return "green"
    if count >= t["amber"]: return "amber"
    return "red"


def render_html(deck_name, commander, buckets, uncategorized):
    today = date.today().strftime("%Y-%m-%d")

    # ── stat cards
    stats = ""
    for cat, t in CATEGORIES.items():
        count = len(buckets[cat])
        s = status(cat, count)
        icon = {"green": "✓", "amber": "~", "red": "✗"}[s]
        stats += f"""
        <div class="stat stat-{s}">
            <div class="stat-icon">{icon}</div>
            <div class="n">{count}</div>
            <div class="lbl">{t['label']}</div>
            <div class="tgt">target {t['green']}+</div>
        </div>"""

    # ── category rows
    details = ""
    for cat, t in CATEGORIES.items():
        cards = sorted(buckets[cat])
        count = len(cards)
        s = status(cat, count)
        chips = "".join(
            f'<div class="chip">'
            f'<img src="images/{n}.jpg" onerror="this.style.display=\'none\'" loading="lazy">'
            f'<span>{n}</span>'
            f'</div>'
            for n in cards
        ) or '<em style="color:#555">None detected</em>'
        details += f"""
        <div class="cat cat-{s}">
            <div class="cat-head">
                <span class="cat-name">{t['label']}</span>
                <span class="cnt cnt-{s}">{count}</span>
                <span class="tgt-lbl">/ {t['green']} target</span>
            </div>
            <div class="chips">{chips}</div>
        </div>"""

    # ── uncategorized
    unc = "".join(f'<span class="unc">{n}</span>' for n in sorted(uncategorized)) \
          or '<em style="color:#555">All cards categorized</em>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{deck_name} — Deck Health</title>
<style>
:root {{
  --bg:#020b0e; --bg2:#071318; --bg3:#0a1a1f;
  --teal:#1ab8a0; --teal2:#2de0c5; --text:#d8e8e6;
  --muted:#5a8a88; --border:#0e2428;
  --green:#22c55e; --amber:#f59e0b; --red:#ef4444;
}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:var(--bg);color:var(--text);font-family:Georgia,serif;line-height:1.6}}

.hero{{background:linear-gradient(160deg,#010608,#04141a,#020b0e);border-bottom:3px solid var(--teal);padding:50px 20px 36px;text-align:center}}
.hero h1{{font-size:clamp(1.6rem,5vw,3rem);color:var(--teal);letter-spacing:3px;text-shadow:0 0 30px rgba(26,184,160,.4);margin-bottom:6px}}
.hero .sub{{color:var(--muted);letter-spacing:2px;font-size:.9em}}

.wrap{{max-width:1100px;margin:0 auto;padding:36px 24px}}
h2{{font-size:1.3em;color:var(--teal);letter-spacing:2px;margin:36px 0 14px;display:flex;align-items:center;gap:12px}}
h2::after{{content:'';flex:1;height:1px;background:linear-gradient(to right,var(--teal),transparent)}}
p{{margin-bottom:12px;color:var(--muted);font-size:.88em}}

/* stat grid */
.stats{{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:12px;margin-bottom:36px}}
.stat{{background:var(--bg2);border:2px solid var(--border);border-radius:10px;padding:16px 10px;text-align:center}}
.stat-green{{border-color:#166534}}.stat-amber{{border-color:#92400e}}.stat-red{{border-color:#7f1d1d}}
.stat-icon{{font-size:1.1em;margin-bottom:2px}}
.stat-green .stat-icon,.stat-green .n{{color:var(--green)}}
.stat-amber  .stat-icon,.stat-amber  .n{{color:var(--amber)}}
.stat-red    .stat-icon,.stat-red    .n{{color:var(--red)}}
.stat .n{{font-size:2em;font-weight:bold;line-height:1.1}}
.stat .lbl{{font-size:.7em;color:var(--muted);letter-spacing:1px;margin-top:3px}}
.stat .tgt{{font-size:.62em;color:#3a5a58;margin-top:2px}}

/* category rows */
.cat{{background:var(--bg2);border:1px solid var(--border);border-radius:8px;margin-bottom:10px;overflow:hidden}}
.cat-green{{border-left:4px solid var(--green)}}
.cat-amber {{border-left:4px solid var(--amber)}}
.cat-red   {{border-left:4px solid var(--red)}}
.cat-head{{display:flex;align-items:center;gap:10px;padding:11px 14px;background:var(--bg3)}}
.cat-name{{font-weight:bold;color:var(--teal2);flex:1;font-size:.9em}}
.cnt{{font-size:1.25em;font-weight:bold}}
.cnt-green{{color:var(--green)}}.cnt-amber{{color:var(--amber)}}.cnt-red{{color:var(--red)}}
.tgt-lbl{{font-size:.75em;color:var(--muted)}}
.chips{{display:flex;flex-wrap:wrap;gap:7px;padding:10px 14px}}
.chip{{display:flex;align-items:center;gap:5px;background:var(--bg);border:1px solid var(--border);border-radius:16px;padding:2px 9px 2px 3px;font-size:.76em;transition:border-color .15s}}
.chip:hover{{border-color:var(--teal)}}
.chip img{{width:26px;height:26px;object-fit:cover;object-position:top center;border-radius:50%;border:1px solid var(--border);flex-shrink:0}}

/* uncategorized */
.unc{{display:inline-block;background:var(--bg2);border:1px solid var(--border);border-radius:4px;padding:3px 8px;font-size:.75em;margin:3px;color:var(--muted)}}

footer{{text-align:center;padding:28px;color:var(--muted);font-size:.78em;border-top:1px solid var(--border);margin-top:36px}}
</style>
</head>
<body>
<div class="hero">
  <h1>{deck_name.upper()}</h1>
  <div class="sub">DECK HEALTH &nbsp;·&nbsp; {commander or "Unknown Commander"} &nbsp;·&nbsp; {today}</div>
</div>
<div class="wrap">
  <h2>Category Overview</h2>
  <div class="stats">{stats}</div>

  <h2>Cards by Category</h2>
  {details}

  <h2>Uncategorized ({len(uncategorized)})</h2>
  <p>Lands, combo enablers, and utility pieces that don't fit a functional bucket — not necessarily problems.</p>
  <div>{unc}</div>
</div>
<footer>deck_health.py &nbsp;·&nbsp; {today}</footer>
</body>
</html>"""


# ── NARRATIVE SECTIONS ───────────────────────────────────────────────────────

def _section(emoji, label, text, wrap_at=54):
    """Header line then text — same left margin, no emoji-width issues."""
    lines = textwrap.wrap(text, wrap_at)
    return "\n".join([f"  {emoji}  {label}"] + [f"  {l}" for l in lines])


def auto_strengths(buckets):
    parts = []
    for cat, t in CATEGORIES.items():
        count = len(buckets[cat])
        if count < t["green"]:
            continue
        ratio = count / t["green"]
        lbl = t["label"].lower()
        if ratio >= 3:
            parts.append(f"exceptional {lbl} ({count} pieces)")
        elif ratio >= 2:
            parts.append(f"very strong {lbl} ({count} pieces)")
        elif ratio >= 1.5:
            parts.append(f"strong {lbl} ({count} pieces)")
        else:
            parts.append(f"solid {lbl} ({count} pieces)")
    if not parts:
        return "No categories currently meet their targets — the deck needs work across the board."
    if len(parts) == 1:
        return f"The deck has {parts[0]}."
    return f"The deck excels at {', '.join(parts[:-1])}, and {parts[-1]}."


def auto_weaknesses(buckets):
    reds, ambers = [], []
    for cat, t in CATEGORIES.items():
        count = len(buckets[cat])
        if count >= t["green"]:
            continue
        gap = t["green"] - count
        lbl = t["label"].lower()
        entry = f"{lbl} ({count}/{t['green']} target, missing {gap})"
        if count < t["amber"]:
            reds.append(entry)
        else:
            ambers.append(entry)
    parts = reds + ambers
    if not parts:
        return "All categories meet their targets."
    text = "Needs work on " + ", ".join(parts) + "."
    wipe_count = len(buckets.get("wincon", []))
    if wipe_count < CATEGORIES["wincon"]["green"]:
        text += " Note: win cons may be undercounted if the deck wins primarily through combos."
    return text


# ── MAIN ─────────────────────────────────────────────────────────────────────

def _enable_ansi():
    """Enable ANSI escape processing on Windows."""
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_ulong()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
    except Exception:
        pass


def main():
    _enable_ansi()
    if len(sys.argv) < 2:
        print("Usage: python tools/deck_health.py <Decklist file.md>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.is_absolute():
        path = Path("c:/GenAI") / path
    if not path.exists():
        print(f"File not found: {path}")
        sys.exit(1)

    deck_name = re.sub(r"^Decklist\s*", "", path.stem, flags=re.I).strip()

    commander, main_cards, description = parse_decklist(path)
    all_names = main_cards + ([commander] if commander else [])
    card_data = fetch_cards(all_names)
    buckets = {k: [] for k in CATEGORIES}
    uncategorized = []

    for name in main_cards:
        card = card_data.get(name.lower())
        if not card:
            uncategorized.append(name)
            continue
        cats = categorize(card)
        if not cats:
            uncategorized.append(name)
        for cat in cats:
            if cat in buckets:
                buckets[cat].append(name)

    # ── Console summary
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    def icon(count, cat):
        t = CATEGORIES[cat]
        if count >= t["green"]: return "✅"
        if count >= t["amber"]: return "⚠️"
        return "❌"

    print(f"\n  {'─'*42}")
    print(f"  📊 DECK HEALTH  {deck_name}")
    print(f"  {'─'*42}")
    print(f"  {'Category':14} {'Have':>4}   {'Target':6}  {'Status'}")
    print(f"  {'─'*42}")
    for cat, t in CATEGORIES.items():
        count = len(buckets[cat])
        tgt   = t["green"]
        print(f"  {t['label']:14} {count:4}   {tgt:2}+       {icon(count, cat)}")
    print(f"  {'─'*42}")
    goal_text = description or f"{commander} Commander deck."
    print()
    print(_section("🎯", "Goal",       goal_text))
    print()
    print(_section("💪", "Strengths",  auto_strengths(buckets)))
    print()
    print(_section("⚠️ ", "Weaknesses", auto_weaknesses(buckets)))
    print(f"\n  {'─'*42}\n")



if __name__ == "__main__":
    main()
