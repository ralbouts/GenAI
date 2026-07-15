---
name: project-mtg-decks
description: "Eight Commander decks in c:\\GenAI with decklists, primers, and buylists — ongoing optimization across sessions"
metadata: 
  node_type: memory
  type: project
  originSessionId: 3eda6649-72b1-4529-8b8b-88744c935e3b
---

All deck files live in `c:\GenAI\MTG` (moved 2026-07-05 from `c:\GenAI` root; folder is synced to a central repository for use across computers — snapshot copies of these memory files live in `c:\GenAI\MTG\claude-memory\`). Eight decks worked on so far:

**1. Eldrazi — Zhulodok, Void Gorger**
- File: `Decklist Eldrazi.md` (restored 2026-07-03 from Ronny's export after it was overwritten with Slivers content)
- Primer: `primer eldrazi.html`
- Colorless Commander, cascade cascade on 7+ CMC spells, Annihilator beatdown
- IMPORTANT: in THIS file the SIDEBOARD section means MISSING cards, not cuts — 85 owned main-deck cards + 14 missing sideboard cards = the full 99. The 14 (Devourer of Destiny, Echoes of Eternity, Erratic Portal, Glaring Fleshraker, Kozilek the Broken Reality, Ultima Origin of Oblivion, etc.) are not yet acquired.
- Ronny's only physical Rings of Brighthearth lives in this deck — this is why the Konrad Rings swap is on hold. Basalt Monolith is also here, so the Rings + Basalt infinite colorless mana combo is in Eldrazi too.

**2. Jurassic Park Dinos — Pantlaza, Sun-Favored**
- File: `Decklist Jurassic Park Dinos.md`
- Primer: `primer jurassic park dinos.html`
- Buylist: `Buylist Jurassic Park Dinos.md`
- Naya (RGW), 99 cards + commander, 35 lands, 14 ramp, enrage package with Forerunner of the Empire
- Deck is complete and optimized. JP theme cards kept intentionally.
- "Sideboard" in the md file = cards cut during optimization, not a real sideboard

**3. Omnath — Omnath, Locus of Creation**
- File: `Decklist Omnath.md`
- Primer: `primer omnath.html` (dark teal color scheme)
- 4-color WURG, 40 lands, 18 ramp, landfall combo
- Four infinite combos: Ruin Ghost + Retreat to Coralhelm (cheapest loop); Retreat to Coralhelm + Sakura-Tribe Scout; Meloku + Kodama + Lotus Cobra; Valakut + Prismatic Omen/Dryad
- Meloku the Clouded Mirror is a combo piece (NOT a cut) — feeds Kodama for infinite tokens/landfall
- Mythos of Illuna is a combo piece (NOT a cut) — duplicates engine permanents: copy Valakut for double Scapeshift burn, or SGC/Greenwarden for loops
- Deck is AT its Game Changers cap — no GC-list additions allowed (Rhystic Study, Mana Drain already in)
- SPEED PACKAGE (agreed 2026-07-05, cards to buy, added to shopping-list.html): +Green Sun's Zenith −Wrath of God (alt cut: Greater Good if meta is aggro/token-heavy — Ronny hasn't picked yet); +Chord of Calling −Consecrated Sphinx; +Burgeoning −Trove Warden. Veil of Summer REJECTED (Ronny doesn't like it), Negate stays. Teferi's Protection/Enlightened Tutor rejected (GC cap). Apply to decklist+primer once bought and sleeved.
- RULES (verified 2026-07-05): Omnath's landfall caps at the 3rd resolution per turn (4th+ lands do nothing); the 3rd-tier damage hits each opponent and their PLANESWALKERS, not creatures; doubled triggers (Twinflame/Greenwarden/Chocobo) ADVANCE the counter rather than repeat a tier. Infinite-landfall combos kill via UNCAPPED payoffs (Valakut+Omen/Dryad, Purphoros, token armies), never via Omnath's own trigger. Primer corrected accordingly.
- Burst win via Scapeshift into Valakut
- "Sideboard" = Midnight Clock + Zacama (cut during optimization)

**4. Slivers — Sliver Gravemother**
- File: `Decklist Slivers.md`
- Primer: `primer slivers.html` (pre-existing, used as template for other primers)
- 5-color tribal, encore recursion theme
- 2026-07-03: Chronicle of Victory added (6-mana anthem: +2/+2/first strike/trample to Slivers + draw per Sliver cast); Striking Sliver and Capricious Sliver cut (sideboard section = cut pile). Physical deck, decklist, and primer all match at 99.
- Sundial of the Infinite is a COMBO PIECE: end the turn with Gravemother's encore-sacrifice trigger on the stack to keep encore tokens permanently — never suggest as a cut
- Manabase verified healthy: 36 lands, 20-24 sources per color, 12 any-color lands; Secluded Courtyard/Unclaimed Territory/Sliver Hive only make colored mana for Sliver spells (can't pay Distant Melody/Patriarch's Bidding/Kindred Summons colored costs)

**5. Dhalsim — Dhalsim, Pliable Pacifist**
- File: `Decklist Dhalsim.md`
- Primer: `primer dhalsim.html` (dark orange/amber theme, #c2670a / #fb923c accents)
- Selesnya GW, 99 cards + commander, 35 lands, power level 5-6
- Archetype: TOUGHNESS MATTERS · TIMMY / JOHNNY
- Strategy: low-power (mostly 1) high-toughness reach creatures (mainly spiders) deal damage equal to toughness, made unblockable via Sidar Kondo of Jamuraa
- 6 toughness-as-damage pieces: Dhalsim, Rasaad yn Bashir, Baldin, Tapestry Warden, Assault Formation, Huatli the Sun's Heart
- Key evasion: Sidar Kondo (power ≤2 unblockable by power ≤2), Champion of Lambholt
- Hidden gem: Noetic Scales bounces creatures with power > hand size — 1-power creatures are never at risk
- One-sided wipe: Dusk/Dawn (destroys power ≥3, your whole board survives; Dawn returns all power ≤2 from graveyard)
- Bar the Door / Tower Defense = instant-speed pump surprise (+0/+4 and +0/+5) during attacks
- DO NOT attack with Dhalsim unless closing the game — he loses hexproof when attacking
- Deck fully analyzed and primer written as of 2026-05-23

**6. Syr Konrad, the Grim**
- File: `Decklist Syr Konrad.md`
- Primer: `primer syr konrad.html` (dark purple/violet theme, #8b5cf6 / #c4b5fd accents)
- Add/cut list covered in `addcut-list.html`
- Mono-black, 99 cards + commander, 37 lands, 22 creatures, power level 7
- Archetype: GRAVEYARD COMBO · JOHNNY / SPIKE
- Key combos: Gravecrawler + Phyrexian Altar (infinite pings), Bloodchief Ascension + Mindcrank (infinite mill), Exquisite Blood + Sanguine Bond (infinite drain), Basalt Monolith + Rings of Brighthearth (infinite mana), Morality Shift (mass burst)
- Mana engine: Cabal Coffers + Urborg, Tomb of Yawgmoth + Crypt Ghast regularly produces 15–20 mana
- Ulamog is a DETERRENT — opponents can't kill it safely because the graveyard shuffle triggers Konrad for every creature leaving the graveyard (20 creatures = 60 damage burst)
- Deck fully optimized and primer written as of 2026-05-23

**7. Yurlok of Scorch Thrash**
- File: `Decklist Yurlok.md`
- Primer: `primer yurlok.html` (dark green theme, #16a34a / #4ade80 accents, bg #060e08)
- Add/cut list covered in `addcut-list.html`
- Jund (BRG), 99 cards + commander, 36 lands, ~24 enchantments, power level 7
- Archetype: GROUP SLUG ENCHANTRESS · JOHNNY
- Commander: Vigilance + static "player losing unspent mana loses that much life" + {T}: each player adds {B}{R}{G}
- CRITICAL RULES: Forced tapping (War's Toll, Mana Web) does NOT produce mana — it's pure resource denial. Only Yurlok's activated ability and Eladamri's Vineyard/Overabundance actually force mana into players' pools.
- Three damage layers: (1) Guaranteed — Yurlok tap, Eladamri's Vineyard, Overabundance each drain unused mana; (2) Punishes playing — Manabarbs, Citadel of Pain, Power Surge; (3) Denial trap — War's Toll, Mana Web tap lands for nothing
- Enchantress engine: ~24 enchantments feed Enchantress's Presence, Eidolon of Blossoms, Argothian Enchantress
- Sanctum Weaver + Staff of Domination = infinite card draw with 15+ enchantments
- Mana multipliers: Nyxbloom Ancient (3×) + Mana Reflection (2×) = 6× mana for X-spells
- Win conditions: Exsanguinate, Torment of Hailfire, Comet Storm, Crackle with Power; Repercussion + Blasphemous Act combo
- Horizon Stone: YOUR unspent mana becomes colorless instead of draining — protects you from your own Yurlok passive
- NO TUTORS by design — chaos/variance is the point, every game plays differently
- NO Exquisite Blood combo — already in Syr Konrad, intentionally excluded from Yurlok
- Add/cut list: +Repercussion, +Rain of Gore, +Havoc Festival, +Argothian Enchantress, +Bojuka Bog; −Structural Assault, −Stoneshaker Shaman, −Relic of Progenitus, −Wildest Dreams, −Tectonic Instability
- Deck fully analyzed and primer written as of 2026-05-23

**8. Lathril — Lathril, Blade of the Elves**
- File: `Decklist Lathril.md`
- Primer: `primer lathril.html` (dark forest green theme, #166534 / #4ade80 accents, bg #040a04)
- Golgari BG, 99 cards + commander, 34 lands (intentionally low — 10+ mana Elves), power level 7
- Archetype: ELF TRIBAL COMBO DRAIN · JOHNNY / SPIKE
- Primary win: Lathril's tap-10-Elves ability drains 10 life per opponent; with Quest for Renewal/Seedborn Muse fires once per player's untap step = 40 damage/round
- Secondary win: Kindred Summons doubles Elf board, swing with Ezuri Overrun or Finale of Devastation X=10
- Key engine: Heritage Druid (taps summoning-sick Elves for mana) + Priest of Titania/Wirewood Channeler/Circle of Dreams Druid (tap for G per Elf) + Leyline of Abundance (doubles creature-tap mana)
- Token loop: Lathril connects → tokens; Elvish Warmaster/Lys Alana Huntmaster grow board passively; Kindred Summons doubles it; Skullclamp on 1/1 tokens = draw engine
- Skemfar Shadowsage ETB drains X life per opponent (X = Elf count) — with 20 Elves = 20 to each opponent instantly
- Recovery: Patriarch's Bidding names Elf, returns entire graveyard army to battlefield in one spell
- Lathril needs Gnarlroot Trapper (deathtouch) to ensure she connects; has no built-in protection
- Deck analyzed and primer written as of 2026-05-23

**9. Hakbal — Hakbal of the Surging Soul (precon)**
- Files: `Decklist Hakbal.md`, `primer hakbal.html` (Simic teal theme, #0e7490 / #34d3b8)
- UNMODIFIED "Explorers of the Deep" precon (LCC 2023), found in a deckbox 2026-07-09. 99 + commander verified against the official list.
- Simic (GU) Merfolk explore tribal: Hakbal explores the whole team each combat; payoffs = counters (Herald of Secret Streams, Simic Ascendancy alt-win), lands (Tatyova, Nicanzil), lords
- Power 4/10, low Bracket 2 — no tutors, no Game Changers. First cut when upgrading: Temple of the False God.
- All card images downloaded locally to `images/`; primer is fully self-hosted
- Listed on index.html (10 decks) and in `deck bracket table.html`

**Physical upgrade status (2026-07-03):** `swap-sheet.html` tracks the physical swaps for the card order. DONE physically and matching their decklist files: Omnath, Yurlok (sideboard = 5 cuts incl. Exquisite Blood), Dinos (Ronny considered keeping Descendants' Path over Monster Manual but removed Descendants' Path per the original plan; Flawless Maneuver and Atla Palani in the binder), Slivers (Chronicle of Victory upgrade). STILL PENDING: Konrad's 6 other swaps (not yet confirmed done by Ronny); Konrad's Rings of Brighthearth swap ON HOLD (Ronny's only copy lives in the Eldrazi deck) — Profane Memento stays in physically, Basalt+Rings combo offline in Konrad; decklist/primer show target state with Rings. Ruxa's 14 swaps pending — upgrade cards possibly not yet ordered (unconfirmed). Eldrazi: 14 missing cards being ordered first.

**Cross-deck utility files:**
- `shopping-list.html` — interactive checklist of all cards to buy across all decks (checkboxes saved in localStorage). Currently covers JP Dinos (24 cards) and Syr Konrad (7 cards) = 31 cards total with High/Medium/Low priority badges and per-deck progress counters.
- `addcut-list.html` — formatted add/cut reference tables for JP Dinos, Syr Konrad, and Yurlok, with full reasoning per swap and priority badges. Omnath (#0d9488 teal) and Dhalsim (#c2670a orange) themes also present in CSS.

**Primer format:** HTML files with dark themed backgrounds, Scryfall card image API, sticky nav, card grids, .row image+text cards, .box callouts, .step numbered game plan. Each deck has its own color scheme. Use `https://api.scryfall.com/cards/named?fuzzy=CARD+NAME&format=image&version=normal` for images.

**Why:** Ronny is building out his Commander collection and wants analysis, buylists, and visual primers for each deck.
**How to apply:** When opening a decklist, count cards, categorize by ramp/draw/removal/protection/boardwipes, compare to Commander targets (36 lands, 10+ ramp, 8-10 draw, 6-8 removal, 2-3 wipes).
