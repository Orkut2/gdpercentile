See `/datascience/chart_local_fit.png` and `/datascience/chart_extrapolation.png` for the charts this project has built up toward.

The content outside `/datascience/` was mostly written by Claude.ai mostly in May.

Everything in `/datascience/` was written by hand using material from class over the last two months, except for `claude_victors.tsv`, which was merged from the four lists output by Python scripts using the following prompt:

---

The attached file contains four Geometry Dash lists: AREDL, Global, Pointercrate, and Ratedplus. In each row, the first column is a level name and every later column is one of that level's victors.

Goal: produce one merged victors table that follows Pointercrate's ranking.

STEP 1 — Merge duplicate usernames.
Across all four lists, find usernames that belong to the same player (differences in capitalization, spacing, underscores, look-alike characters, obvious variants) and merge them under one name. Use best judgement. Do this before any other step.

STEP 2 — Match level names.
Level names match across lists, ignoring capitalization.

STEP 3 — Place levels that aren't on Pointercrate's 1–150.
Pointercrate's 1–150 is authoritative; the other lists conform to it. For each level that appears in AREDL, Global, or Ratedplus but not in Pointercrate's 1–150:
- Score every possible slot within Pointercrate's 1–150 by counting violated pairwise orderings: each pair formed by this level and another level in the same list that is also in Pointercrate's 1–150.
- If the level is on both Global and Ratedplus, sum the violations from both lists for each slot. Otherwise, use only the list it appears on.
- Choose the slot with the fewest violations. On a tie, choose the lowest slot (highest rank number, easiest).
- Process these levels hardest first.

STEP 4 — Merge victors downward.
Merge all victors of each placed level into the Pointercrate level directly below its chosen slot. If a player has already beaten that Pointercrate level, carry that player's extra point down one level at a time until reaching a Pointercrate level they aren't already listed on. If the point would pass #150, drop it. A player must never appear twice on one level.

Victors of Pointercrate's 1–150 are the union of that level's victors across all four lists, after Step 1.

STEP 5 — Output.
- Final TSV: rows in Pointercrate order, column 1 = level name, then that level's victors. Include every level in Pointercrate's 1–150, in Pointercrate order. If a level is missing from any list, still include it, using the victors from the lists that have it. List those levels at the top of the audit log.
- Audit log (separate file):
  - every username merge;
  - each placed level's chosen slot, its violation count, and any tied slots;
  - every carried point, with its start and end level.
