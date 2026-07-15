---
name: feedback-deck-analysis
description: "Rules for deck analysis — verify combo roles before suggesting cuts, understand card interactions fully"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: d5810efb-ca1b-48e7-aaf5-f63e549098c4
---

**Rule: Always verify a card's combo role before suggesting it as a cut.**
Don't assume a card is inefficient or counterproductive based on its surface behavior — check whether it's a combo piece first.

**Why:** In the Omnath deck analysis, Meloku the Clouded Mirror was flagged as a cut because "bouncing lands is a cost that delays your engine." Ronny corrected this — Meloku + Kodama of the East Tree + Lotus Cobra is an infinite combo (bounce land → Kodama triggers → put land into play → Cobra produces mana → repeat = infinite tokens + infinite landfall).

**How to apply:** Before listing a card as a cut candidate, ask whether it interacts with other cards in the deck in a non-obvious way. Cards that look like they work against the strategy (e.g. bouncing your own lands in a landfall deck) may be the engine of an infinite loop. Cross-reference against the deck's other pieces before recommending removal. Spellbook membership is not the whole story — Mythos of Illuna in Omnath is a combo *duplicator* (copies Valakut/SGC/Greenwarden) despite appearing in no registered combo. See [[feedback-primer-writing]] for related rules on deck accuracy.

---

**Rule: Check the commander's actual mana cost before claiming ramp "accelerates the commander."**
Omnath, Locus of Creation is {R}{G}{W}{U} — all colored pips. Colorless ramp (Sol Ring etc.) cannot cast him; only colored sources/lands accelerate him.

**Why:** Suggested Sol Ring would enable "turn-3 Omnath" — factually impossible. Ronny caught it.

---

**Rule: Respect the Game Changers bracket cap when suggesting upgrades.**
Ronny's decks play under the Commander bracket system. The Omnath deck is AT its Game Changers cap — never suggest adding GC-list cards (Teferi's Protection, Enlightened Tutor, Glacial Chasm, Field of the Dead, etc. were all rejected for this reason on 2026-07-05). The GC list may have changed after knowledge cutoff — verify against the current list when in doubt.

**How to apply:** Before proposing any upgrade, check whether it's on the Game Changers list and whether the deck has cap room. Ask Ronny for the deck's current GC count if unknown.
