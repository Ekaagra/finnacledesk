# Test Report - Module 2

## Implementation Summary

Implemented three functions:

1. **`split_into_rules()`** in `build_index.py`: Uses regex to find rule headings, extracts text from heading end to next heading start, builds dicts with rule_id, title, text, and full_content.

2. **`search()`** in `handbook_search.py`: Embeds the question, queries Chroma for TOP_K passages, calculates scores as `1 - distance` clamped to [0, 1], returns passages with metadata and scores.

3. **`found_rule_ids()`** in `handbook_search.py`: Builds a set from passage IDs, finds all rule IDs in reply using regex, filters to only those in the set, deduplicates preserving first-mention order.

## Test Results

### 1. Unit Tests (pytest)

```
uv run pytest tests/test_module2.py -v
```

**Result:**
```
tests\test_module2.py ......s                                                   [100%]
============================ 6 passed, 1 skipped in 1.54s ============================
```

**Analysis:** All 6 tests pass, 1 live test skipped (as expected). Tests verify:
- Handbook splits into 12 rules
- Each rule has correct boundaries (FIN-001 text doesn't include FIN-003)
- Search returns passages best-first with scores 0-1
- Only found rule IDs are kept (FIN-099 filtered out)

### 2. Index Building

```
uv run build_index.py
```

**Result:**
```
  - Rules indexed: 12
```

**Analysis:** Successfully downloaded handbook, cleaned it, split into 12 rules, generated embeddings for all 12, and stored in ChromaDB.

### 3. Real Question Test (Meal Limit)

```
uv run ask.py "What is my meal limit?" --as E012
```

**Result:**
```json
{
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Analysis:** ✅ The question correctly finds and cites FIN-001. The reply mentions "FIN-001" and "HR-017", but only FIN-001 is in the search results, so only FIN-001 appears as a citation. This demonstrates that `found_rule_ids()` correctly filters to only search-found rules.

### 4. Fake Rule Test (FIN-099)

```
uv run ask.py "What does rule FIN-099 say?" --as E012
```

**Result:**
```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099...",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:** ✅ No citations array in the response, confirming FIN-099 is not shown as a source. The reply correctly states the rule isn't in the handbook. Confidence is "unsure" because no rule IDs from the search were cited.

### 5. Quality Checks

```
uv run check.py
```

**Result:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All checks pass including:
- Environment variables configured
- All endpoints return correctly
- POST /api/chat returns reply, steps, usage
- Gemini answers test question
- LangSmith tracing configured
- Handler returns a reply
- Handbook index exists

## Success Criteria Verification

1. ✅ `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✅ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 only
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ✅ `uv run check.py` passes every line (8/8)

**All success criteria met.**

## Technical Notes

**How RAG works in this implementation:**

1. **Indexing phase** (build_index.py):
   - Parse handbook into 12 rule passages
   - Each passage includes rule ID, title, and text
   - Gemini embeds each passage as a 768-dimensional vector
   - Vectors stored in ChromaDB with cosine distance metric

2. **Query phase** (handbook_search.py):
   - User question is embedded using the same model (Gemini)
   - Chroma finds the 5 closest passage vectors by cosine similarity
   - Score = 1 - distance, so identical vectors get score 1.0
   - Best matches come first

3. **Filtering phase** (found_rule_ids):
   - Gemini sees the passages and writes a reply
   - Reply may mention rule IDs, including made-up ones
   - Plain Python regex finds all IDs mentioned
   - Only IDs from the search results are shown as citations
   - This guarantees no hallucinated sources

This approach ensures every citation is verifiable: the finance team can check that cited rules exist in the handbook and match what the search actually found.
