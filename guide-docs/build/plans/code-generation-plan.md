# Code Generation Plan - Module 2

## Function 1: `split_into_rules()` in `build_index.py`

- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings and their positions
- [x] Create a list to collect the matches with their start positions
- [x] Loop through matches to extract rule_id (group 1) and title (group 2) for each
- [x] For each match, determine where its text starts (end of the heading line) and where it ends (start of next heading, or end of text for the last rule)
- [x] Extract and strip the text between those positions
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

## Function 2: `search()` in `handbook_search.py`

- [x] Call `embed_question(question)` to get the question's embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract ids, distances, and metadatas from the query result (they're lists of lists, take [0] for the first query)
- [x] Build the results list by zipping ids, distances, and metadatas together
- [x] For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- [x] Build passage dict with rule_id, title, text, source (from metadata), and score
- [x] Return the list of passage dicts (already in best-first order from Chroma)

## Function 3: `found_rule_ids()` in `handbook_search.py`

- [x] Build a set of rule_ids from passages: `passage_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to find all rule ID mentions in the reply
- [x] Filter to keep only IDs that are in passage_ids
- [x] Deduplicate while preserving first-mention order (use dict.fromkeys() or manual tracking)
- [x] Return the filtered, deduplicated list

## Verification Steps

- [x] Run `uv run pytest tests/test_module2.py` - all tests must pass (live test skipped)
- [x] Run `uv run build_index.py` - must end with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - must cite FIN-001
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - must show no citation for FIN-099
- [x] Run `uv run check.py` - all checks must pass
