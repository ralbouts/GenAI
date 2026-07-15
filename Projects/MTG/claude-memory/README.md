# Claude Memory Snapshot — MTG Project

Snapshot taken: **2026-07-05**

These are copies of Claude's persistent memory files for the MTG Commander project, included so any computer using this central repository has the full context: deck states, combo knowledge, working rules, tooling references, and acquisition history.

**Live location (on the machine where Claude Code runs):**
`C:\Users\<user>\.claude\projects\C--GenAI\memory\`

**Important:** Claude reads and writes only the live location. These copies are point-in-time snapshots — re-copy them after significant sessions to keep the repository current. On a new computer, copy these files INTO the live memory folder (adjusting for that machine's project path) to give Claude the same knowledge there.

Excluded from this snapshot: `project_fitness_coach.md` (not MTG-related).

## Contents

| File | What it holds |
|---|---|
| MEMORY.md | Index of all memories (note: references the fitness project, which is not in this repo) |
| user_profile.md | Who Ronny is as a player; flavor matters |
| project_mtg_decks.md | All deck states, combos, rules verifications, pending swaps |
| project_card_acquisition.md | Proxy vs. real purchases, order history |
| feedback_primer_writing.md | Accuracy rules for primers (no commander tutoring, no generic game plans, no sideboards) |
| feedback_deck_analysis.md | Verify combo roles before cuts; check commander pip costs; Game Changers cap |
| feedback_show_output.md | Always paste script output as text in responses |
| reference_commanderspellbook_api.md | Commander Spellbook API usage (find-my-combos) |
| reference_primer_generator.md | How to run tools/generate_primer.py |
