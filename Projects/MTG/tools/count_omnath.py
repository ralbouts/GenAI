import sys, re, requests, time
from pathlib import Path

lines = Path('c:/GenAI/Decklist Omnath.md').read_text(encoding='utf-8').splitlines()

cards = []
in_sideboard = False
in_commander = False
for line in lines:
    s = line.strip()
    if not s: continue
    lower = s.lower()
    if lower in ('# commander', 'commander:'):
        in_commander = True; continue
    if 'sideboard' in lower:
        in_sideboard = True; continue
    m = re.match(r'^#\s+(\d+)\s+(.+)$', s)
    if m:
        qty, name = int(m.group(1)), m.group(2).strip()
        if in_commander:
            in_commander = False
        elif not in_sideboard:
            cards.append((name, qty))

names = [n for n, _ in cards]
result = {}
HEADERS = {'User-Agent': 'MTGCounter/1.0', 'Accept': 'application/json'}

for i in range(0, len(names), 75):
    batch = names[i:i+75]
    r = requests.post(
        'https://api.scryfall.com/cards/collection',
        headers=HEADERS,
        json={'identifiers': [{'name': n} for n in batch]},
        timeout=30
    )
    data = r.json()
    for card in data.get('data', []):
        result[card['name']] = card
    for nf in data.get('not_found', []):
        print(f"  NOT FOUND: {nf}", file=sys.stderr)
    time.sleep(0.15)

print(f'Fetched {len(result)}/{len(names)} cards\n')

lands, ramp, draw, wipes, removal, tutors, protection = [], [], [], [], [], [], []

for name, qty in cards:
    d = result.get(name, {})
    tl = d.get('type_line', '')
    ot = d.get('oracle_text', '').lower()

    if 'Land' in tl:
        lands.append((name, qty))
        continue  # lands don't count toward other categories

    if any(k in ot for k in [
        'search your library for a land', 'put a land card', 'put that card onto the battlefield',
        'additional land drop', 'you may play an additional land',
        'untap up to', 'untap target land',
    ]):
        ramp.append((name, qty))

    if any(k in ot for k in [
        'draw a card', 'draw cards', 'draw two cards', 'draw three cards',
        'draws a card', 'draw x cards',
    ]):
        draw.append((name, qty))

    if any(k in ot for k in [
        'destroy all creatures', 'exile all creatures', 'return all',
        'each creature gets -', 'deals 13 damage to each creature',
        'all creatures get -', 'destroy all nonland',
    ]):
        wipes.append((name, qty))

    if any(k in ot for k in [
        'exile target creature', 'destroy target creature', 'destroy target permanent',
        'exile target permanent', 'exile target nonland',
        'counter target spell', 'return target creature',
        'exile target artifact or enchantment',
    ]):
        removal.append((name, qty))

    if any(k in ot for k in [
        'search your library for a card and put it into your hand',
        'search your library for a creature card',
        'search your library for an enchantment card',
        'search your library for a land card',
        'search your library for a permanent card',
        'search your library for a basic land',
        'search your library for any card',
    ]):
        tutors.append((name, qty))

    if any(k in ot for k in [
        'hexproof', 'indestructible', "can't be countered", 'protection from',
        'shroud', 'ward',
    ]):
        protection.append((name, qty))

cats = [
    ('LANDS',          lands,      sum(q for _,q in lands)),
    ('RAMP',           ramp,       len(ramp)),
    ('CARD DRAW',      draw,       len(draw)),
    ('BOARD WIPES',    wipes,      len(wipes)),
    ('REMOVAL',        removal,    len(removal)),
    ('TUTORS',         tutors,     len(tutors)),
    ('PROTECTION',     protection, len(protection)),
]

for label, lst, count in cats:
    print(f'=== {label} ({count}) ===')
    for n, q in sorted(lst):
        print(f'  {q}x {n}')
    print()
