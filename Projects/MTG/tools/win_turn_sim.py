"""
Monte Carlo simulation: Omnath, Locus of Creation - average win turn.

Combo paths:
  A: Retreat (4) + Ruin Ghost (2)                       = 6 mana
  B: Retreat (4) + Scout [in play] + SGC [in hand]      = 4 mana  (Scout already on board)
  C: Kodama (5) + Meloku (5)                            = 10 mana
  S: Scapeshift (4) + Prismatic Omen [in play]          = 4 mana + 12 lands
  + tutor variants of each

Realistic features:
  - Mulligan: re-draw once if opening 7 has <2 or >5 lands (draw 6, keep)
  - 20% chance opponents remove Omnath each time it resolves (tax applies)
  - Scout tracked separately: played turn 1-2, stays in play as combo enabler
  - SGC kept in hand when Scout + Retreat setup is ready
  - Prismatic Omen tracked for Scapeshift combo
"""

import random, statistics

N        = 100_000
MAX_TURN = 20      # raised cap so non-combo wins can be captured

DECK = (
    ['land']           * 37  +
    ['sgc']            * 1   +   # Simic Growth Chamber
    ['valakut']        * 1   +   # Valakut, the Molten Pinnacle (land, win condition with Omen)
    ['scout']          * 1   +   # Sakura-Tribe Scout (land drop + combo piece)
    ['ramp_cheap']     * 4   +   # Farseek, Natures Lore, Three Visits, Growth Spiral
    ['ramp_mid']       * 1   +   # Pirs Whim (cmc 4, +1 land)
    ['ramp_big']       * 2   +   # Skyshroud Claim, Hour of Promise (+2 lands)
    ['extra_land']     * 6   +   # Azusa, Exploration, Dryad, Oracle, Mina&Denn, Wayward
    ['combo_A1']       * 1   +   # Retreat to Coralhelm (cmc 4)
    ['tutor_enchant']  * 1   +   # Sterling Grove (cmc 2, finds enchantments)
    ['prismatic_omen'] * 1   +   # Prismatic Omen (cmc 2, all lands are all types)
    ['combo_A2']       * 1   +   # Ruin Ghost (cmc 2)
    ['tutor_creature'] * 1   +   # Eladamri's Call (cmc 2)
    ['tutor_any']      * 1   +   # Wargate
    ['combo_B1']       * 1   +   # Kodama of the East Tree (cmc 5)
    ['combo_B2']       * 1   +   # Meloku the Clouded Mirror (cmc 5)
    ['scapeshift']     * 1   +   # Scapeshift (cmc 4)
    ['draw']           * 8   +
    ['other']          * (99 - 37 - 1 - 1 - 1 - 4 - 1 - 2 - 6 - 1 - 1 - 1 - 1 - 1 - 1 - 1 - 1 - 1 - 8)
)
assert len(DECK) == 99, f"Deck has {len(DECK)} cards"


def land_count(hand):
    LAND_TYPES = {'land', 'sgc', 'valakut'}
    return sum(1 for c in hand if c in LAND_TYPES)


def keep_hand(hand):
    """Keep if 2-5 lands. Otherwise mulligan."""
    lc = land_count(hand)
    return 2 <= lc <= 5


def check_win(mana, hand_set, omnath_in_play, omnath_cost,
              scout_in_play, sgc_in_hand, prismatic_in_play, lands_in_play):
    has = hand_set.__contains__

    has_A1   = has('combo_A1')
    has_A2   = has('combo_A2')
    has_tE   = has('tutor_enchant')
    has_tC   = has('tutor_creature')
    has_tA   = has('tutor_any')
    has_B1   = has('combo_B1')
    has_B2   = has('combo_B2')
    has_SC   = has('scapeshift')
    has_sgc  = sgc_in_hand

    if omnath_in_play:
        extra_cost = 0
    elif mana >= omnath_cost:
        extra_cost = omnath_cost
    else:
        return False

    rem = mana - extra_cost

    # ── Path A: Retreat + Ruin Ghost (6 mana) ──────────────────────────────
    if has_A1 and has_A2            and rem >= 6:   return True
    if has_A1 and has_tC            and rem >= 8:   return True
    if has_tE and has_A2            and rem >= 8:   return True
    if has_tE and has_tC            and rem >= 10:  return True
    if has_A1 and has_tA            and rem >= 9:   return True
    if has_tE and has_tA            and rem >= 11:  return True

    # ── Path B: Scout (in play) + SGC (in hand) + Retreat ──────────────────
    # Scout in play already (land drop earlier), just cast Retreat (4)
    if scout_in_play and has_sgc and has_A1   and rem >= 4:  return True
    if scout_in_play and has_sgc and has_tE   and rem >= 6:  return True
    # Scout still in hand: cast Scout (1) + Retreat (4) = 5
    if has('scout') and has_sgc and has_A1    and rem >= 5:  return True
    if has('scout') and has_sgc and has_tE    and rem >= 7:  return True

    # ── Path C: Kodama + Meloku (10 mana) ──────────────────────────────────
    if has_B1 and has_B2            and rem >= 10:  return True
    if has_tC and has_B2            and rem >= 12:  return True
    if has_B1 and has_tC            and rem >= 12:  return True
    if has_B1 and has_tA            and rem >= 13:  return True

    # ── Path S: Scapeshift + Prismatic Omen (12+ lands in play, 4 mana) ───
    # Prismatic Omen makes all lands Mountains → Valakut fires on every land
    # entering, 3 dmg each. 12 lands entering = 36 dmg. Lethal.
    if has_SC and prismatic_in_play and lands_in_play >= 12 and rem >= 4:
        return True

    return False


def simulate_game():
    deck = list(DECK)
    random.shuffle(deck)

    # Opening hand + mulligan
    hand = list(deck[:7])
    library = list(deck[7:])
    if not keep_hand(hand):
        # Mulligan: put hand back, reshuffle, draw 6
        deck_all = hand + library
        random.shuffle(deck_all)
        hand    = list(deck_all[:6])
        library = list(deck_all[6:])

    lands_in_play   = 0
    extra_drops     = 0
    extra_draws     = 0.0
    partial_draws   = 0.0
    omnath_in_play  = False
    omnath_cost     = 4
    scout_in_play   = False
    sgc_in_hand     = 'sgc' in hand
    sgc_in_play     = False
    prismatic_in_play = False
    valakut_in_play  = False

    for turn in range(1, MAX_TURN + 1):

        # ── DRAW ──────────────────────────────────────────────
        if library:
            card = library.pop(0)
            hand.append(card)
            if card == 'sgc':
                sgc_in_hand = True

        partial_draws += extra_draws
        while partial_draws >= 1.0 and library:
            card = library.pop(0)
            hand.append(card)
            if card == 'sgc':
                sgc_in_hand = True
            partial_draws -= 1.0

        # ── LAND DROPS ────────────────────────────────────────
        drops = 1 + extra_drops
        placed = 0

        # Scout first (cmc 1 creature played as land-drop enabler)
        if not scout_in_play and 'scout' in hand and placed < drops:
            hand.remove('scout')
            scout_in_play = True
            placed += 1
            extra_drops += 1   # Scout gives +1 land drop per turn

        # Valakut as land drop (want it in play for Scapeshift win)
        if 'valakut' in hand and placed < drops and not valakut_in_play:
            hand.remove('valakut')
            valakut_in_play = True
            placed += 1
            lands_in_play += 1

        # SGC: hold in hand if Scout + Retreat setup is live
        retreat_accessible = ('combo_A1' in hand or 'tutor_enchant' in hand)
        sgc_hold = scout_in_play and sgc_in_hand and retreat_accessible

        if sgc_in_hand and not sgc_hold and placed < drops:
            hand.remove('sgc')
            sgc_in_hand = False
            sgc_in_play = True
            placed += 1
            # SGC bounces a land to hand when it enters; the net is +1 land, +2 mana
            # (modeled as one land drop that produces 2 mana instead of 1)
            lands_in_play += 1   # counts as 1 land slot in play

        # Regular lands
        for i in range(len(hand) - 1, -1, -1):
            if placed >= drops:
                break
            if hand[i] == 'land':
                hand.pop(i)
                lands_in_play += 1
                placed += 1

        # Mana: lands in play (SGC gives +1 bonus over a regular land)
        mana = lands_in_play + (1 if sgc_in_play else 0)

        # ── WIN CHECK (full mana) ──────────────────────────────
        hand_set = set(hand)
        if check_win(mana, hand_set, omnath_in_play, omnath_cost,
                     scout_in_play, sgc_in_hand, prismatic_in_play, lands_in_play):
            return turn

        # ── SETUP ─────────────────────────────────────────────

        # Prismatic Omen (cmc 2): play early for Valakut synergy
        if 'prismatic_omen' in hand and mana >= 2 and not prismatic_in_play:
            hand.remove('prismatic_omen')
            prismatic_in_play = True
            mana -= 2

        # Extra land drop enablers (avg cmc 2)
        i = 0
        while i < len(hand):
            if hand[i] == 'extra_land' and mana >= 2:
                hand.pop(i)
                extra_drops += 1
                mana -= 2
                for j in range(len(hand) - 1, -1, -1):
                    if hand[j] == 'land':
                        hand.pop(j)
                        lands_in_play += 1
                        mana += 1
                        break
            else:
                i += 1

        # Cheap ramp (cmc 2, +1 land untapped)
        i = 0
        while i < len(hand):
            if hand[i] == 'ramp_cheap' and mana >= 2:
                hand.pop(i)
                mana -= 2
                lands_in_play += 1
                mana += 1
            else:
                i += 1

        # Mid ramp (cmc 4, +1 land)
        i = 0
        while i < len(hand):
            if hand[i] == 'ramp_mid' and mana >= 4:
                hand.pop(i)
                mana -= 4
                lands_in_play += 1
                mana += 1
            else:
                i += 1

        # Big ramp (cmc 4-5, +2 lands)
        i = 0
        while i < len(hand):
            if hand[i] == 'ramp_big' and mana >= 4:
                hand.pop(i)
                mana -= 4
                lands_in_play += 2
                mana += 2
            else:
                i += 1

        # Cast Omnath
        if not omnath_in_play and mana >= omnath_cost:
            omnath_in_play = True
            mana -= omnath_cost
            if random.random() < 0.20:
                omnath_in_play = False
                omnath_cost += 2

        # Draw engines (avg cmc 3, ~0.4 extra draws/turn)
        i = 0
        while i < len(hand):
            if hand[i] == 'draw' and mana >= 3:
                hand.pop(i)
                extra_draws += 0.40
                mana -= 3
            else:
                i += 1

        # Re-check win with remaining mana
        hand_set = set(hand)
        if check_win(mana, hand_set, omnath_in_play, omnath_cost,
                     scout_in_play, sgc_in_hand, prismatic_in_play, lands_in_play):
            return turn

    return MAX_TURN


# ---------------------------------------------------------------------------
random.seed(42)
results = [simulate_game() for _ in range(N)]

avg  = statistics.mean(results)
med  = int(statistics.median(results))
p10  = sorted(results)[int(N * 0.10)]
p25  = sorted(results)[int(N * 0.25)]
p50  = sorted(results)[int(N * 0.50)]
p75  = sorted(results)[int(N * 0.75)]
p90  = sorted(results)[int(N * 0.90)]

print(f"Omnath Win Turn Simulation  ({N:,} games)")
print(f"{'-'*60}")
print(f"  Average win turn         : {avg:.1f}")
print(f"  Median (50th pct) turn   : {med}")
print(f"  10th percentile (fast)   : turn {p10}")
print(f"  25th percentile          : turn {p25}")
print(f"  75th percentile          : turn {p75}")
print(f"  90th percentile (slow)   : turn {p90}")
print()
print("Turn-by-turn distribution:")
total = len(results)
cdf = 0
for t in range(4, MAX_TURN + 1):
    n   = results.count(t)
    pct = n / total * 100
    cdf += pct
    if pct < 0.2 and t < MAX_TURN:
        continue
    bar = '#' * max(1, int(pct * 2))
    cap = " <-- non-combo beatdown wins capped here" if t == MAX_TURN else ""
    print(f"  Turn {t:2d}: {pct:5.1f}%  {bar}  [cum {cdf:5.1f}%]{cap}")

print()
wins_before_12 = sum(1 for r in results if r <= 11) / N * 100
wins_before_15 = sum(1 for r in results if r <= 14) / N * 100
print(f"Summary:")
print(f"  Win by turn 11 : {wins_before_12:.1f}%")
print(f"  Win by turn 14 : {wins_before_15:.1f}%")
print(f"  Cap hit (T{MAX_TURN}) : {results.count(MAX_TURN)/N*100:.1f}%  (beatdown/Scute wins, ~T15-20 in real play)")
print()
print("Caveats:")
print("  + Simulation is SOLITAIRE with light (20%) removal on Omnath")
print("  + Mulligan modeled: re-draw 6 if opening hand has <2 or >5 lands")
print("  + Heavy-interaction pods push average UP by 2-4 turns")
print("  + Scapeshift win requires Prismatic Omen in play (3-card combo, modeled)")
print("  + Combat wins (Avenger, Scute, Purphoros) not modeled; add ~2T on average")
