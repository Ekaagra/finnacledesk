# Execution Plan - Module 2: RAG over the handbook

## Files to Change

### 1. `build_index.py` - Fill `split_into_rules()`
**What:** Implement the function that parses the cleaned handbook text into 12 rule dictionaries.

**How:**
- Use `RULE_ID_PATTERN.finditer()` to find all headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of the heading line to the start of the next heading (or end of file for the last rule)
- Strip whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

**Why first:** The other functions need the index to exist, which requires this function to work.

### 2. `handbook_search.py` - Fill `search()`
**What:** Implement the function that finds the TOP_K closest handbook passages to a question.

**How:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[vector], n_results=TOP_K)` to search
- Extract the results: ids, distances, and metadatas from the query response
- For each result, calculate score as `max(0, min(1, 1 - distance))`
- Build a dict for each passage with rule_id, title, text, source (from metadata) and score
- Return the list ordered by score descending (Chroma already returns best-first)

**Why second:** Once rules are indexed, we need search to retrieve them.

### 3. `handbook_search.py` - Fill `found_rule_ids()`
**What:** Implement the function that filters the reply's mentioned rule IDs to only those the search found.

**How:**
- Build a set of rule_ids from the passages parameter: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- Filter to only IDs in the set, keeping first-mention order
- Deduplicate while preserving order (use a dict or set to track seen IDs)
- Return the filtered list

**Why third:** This function depends on understanding what search() returns, so it comes after search is implemented.

## Tests

The locked test file `tests/test_module2.py` already covers all three functions:
- `test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` test `split_into_rules()`
- `test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` test `search()`
- `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` test `found_rule_ids()`

No new tests are needed. The locked tests are sufficient and use a fake embedder and throwaway collection, so they run without a key.

## What Will Not Be Done

1. **No changes to given helpers:** `open_collection()`, `embed_question()`, the download, the embedding loop, and storing in `build_index.py` remain as-is.

2. **No changes to handler, main, or UI:** The desk already calls the search functions correctly. `handler.py` already builds context from passages and uses `found_rule_ids()` to filter citations.

3. **No new configuration:** TOP_K stays at 5, the collection name stays "finance_handbook", and chromadb stays at 1.5.9.

4. **No prompt engineering:** The system instruction in `handler.py` (HANDBOOK_SYSTEM_INSTRUCTION) already tells Gemini to cite rule IDs and not guess.

5. **No logging or monitoring changes:** The existing logging in `build_index.py` and `handler.py` is sufficient.

6. **No changes to locked tests:** `tests/test_module2.py` is locked and cannot be modified.

## Implementation Order

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run `uv run pytest tests/test_module2.py` to verify all tests pass
5. Run `uv run build_index.py` to build the real index (requires API key)
6. Run `uv run ask.py` with test questions to verify end-to-end behavior
7. Run `uv run check.py` to verify code quality

This order builds from the foundation (parsing) through search to filtering, testing each layer before moving to the next.
