# Requirements - Module 2: RAG over the handbook

## Goal
FinnacleDesk answers Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only the rules that the search actually found as sources. This ensures every answer is verifiable: the finance team can check that cited rules match what the handbook says.

## Functional Requirements

### FR1: Parse handbook into searchable passages
The handbook is split into 12 individual rules, each extracted with:
- **rule_id**: The rule identifier (e.g., FIN-001, AUTO-001)
- **title**: The rule's title (e.g., "Meals")
- **text**: The rule's content, from the end of its heading to the start of the next heading
- **full_content**: The combined text that gets embedded: `"{rule_id} {title}\n\n{text}"`

The splitting uses the given `RULE_ID_PATTERN` regex that matches headings like `### FIN-001 Meals`. Each rule's text stops at the next `###` heading, so no rule accidentally includes the next rule's content.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass, confirming 12 rules are extracted with correct boundaries.

### FR2: Find closest passages by meaning
When a user asks a question, the system embeds the question using the same Gemini model and finds the TOP_K (5) closest handbook passages using cosine similarity. Results are ordered best-match first, and each includes:
- All the rule's metadata (rule_id, title, text, source)
- **score**: A number from 0 to 1 showing how closely the passage matches the question, calculated as `1 - cosine_distance` and clamped to [0, 1]

A score near 1 means the passage and question have very similar meanings; a score near 0 means they're unrelated.

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` confirm passages are ordered by score, scores are in [0, 1], and all required fields are present.

### FR3: Show only verified rule IDs as sources
When Gemini writes its reply, it may cite rule IDs like "FIN-001" or even make up fake IDs like "FIN-099". The desk scans the reply with a regex pattern, finds all rule IDs mentioned, filters to only those that the search actually returned, and shows only those as citations. The order matches the reply's first mention of each ID.

This guarantees that made-up rule IDs never appear as sources, so users can trust every citation links to a real handbook rule that the search found.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` confirm fake IDs are filtered out and only search-found IDs appear in citations.

## Guardrails

### G1: No hallucinated sources
The desk must never show a rule ID as a source if that rule wasn't in the search results, even if Gemini mentions it in the reply. The `found_rule_ids()` function uses plain Python string matching (no AI call) to ensure this filtering is deterministic and reliable.

**How enforced:** `found_rule_ids()` builds a set of rule IDs from the passages parameter, then filters the reply's mentioned IDs to only those in that set. The function has no AI call, so there's no chance of non-deterministic behavior.

**Test:** Success criterion 4 (`uv run ask.py "What does rule FIN-099 say?" --as E012`) confirms FIN-099 shows no citation even if Gemini names it.

### G2: Preserve given code and versions
The download, embedding, and storing logic in `build_index.py`, the helper functions in `handbook_search.py`, and all of `handler.py`, `main.py`, and `ui/` are not modified. The locked test file `tests/test_module2.py` is not changed. ChromaDB stays at version 1.5.9.

**How enforced:** Only three function bodies are filled: `split_into_rules()`, `search()`, and `found_rule_ids()`. The module 2 checklist explicitly lists what must not change.

**Test:** Code review and execution plan confirm only the three specified functions are modified.

### G3: Keep API keys secure
The Gemini API key stays in `.env` and is never printed, logged, or written to any other file.

**How enforced:** None of the three functions being written access the key (embedding is handled by the given `embed_question()` function). The finish stage includes a key check that scans staged files for key patterns.

**Test:** The key check command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no files at Finish stage.

## Success Criteria Summary

1. All pytest tests pass (live test skipped): 12 rules extracted correctly, search returns best-first with scores, only found IDs kept
2. Building the index processes 12 rules
3. A real question about meals cites FIN-001 and shows only rules the reply mentions
4. Asking about a fake rule (FIN-099) shows no citation for it
5. All quality checks pass (check.py)
