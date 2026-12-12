# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting each rule's text from the handbook, should the text include:
A. From the heading's end to the next heading's start (stop at "###")  
B. From the heading's end to the next heading's end (include next heading)  
C. From the heading's start to the next heading's start (include own heading)  
D. Other (please describe)

**Recommended:** A  
**Reason:** The prompt says "A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one."

[Answer]: A

## Question 2: What goes into full_content for embedding?
The full_content field that gets embedded should be:
A. "{rule_id} {title}\n\n{text}" (ID, title and text together)  
B. Only the text (no ID or title)  
C. Only the title and text (no ID)  
D. Other (please describe)

**Recommended:** A  
**Reason:** The docstring says `full_content = f"{rule_id} {title}\n\n{text}"` explicitly, which helps the embedding understand what the rule is about.

[Answer]: A

## Question 3: Score calculation from Chroma distance
Chroma returns cosine distances. The score we show (0 to 1, where 1 is best match) should be:
A. 1 minus the distance, clamped between 0 and 1  
B. The distance itself (0 to 1)  
C. 1 divided by (1 plus distance)  
D. Other (please describe)

**Recommended:** A  
**Reason:** The prompt states "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1."

[Answer]: A

## Question 4: Finding rule IDs in the reply
When scanning the reply for rule IDs, should we:
A. Use regex to find all IDs matching the pattern, then filter to only those in passages, keeping first-mention order  
B. Check only for exact strings from passage rule_ids, in passage order  
C. Split on whitespace and check each token  
D. Other (please describe)

**Recommended:** A  
**Reason:** The prompt says "in the order the reply first names them", which means we find them in the reply's order, not the passage order. The pattern `\b[A-Z]+-\d{3}\b` is already given in handbook_search.py.

[Answer]: A - Use plain Python regex (no AI call) to find rule IDs in the reply. Return each ID only once, in the order it first appears in the reply, and only if that ID exists in the search results. This ensures made-up rule IDs can never become sources.

## Question 5: When a rule ID appears multiple times in the reply
If the reply mentions FIN-001 three times, the citations list should show it:
A. Once (deduplicate, keeping first mention position)  
B. Three times (each mention becomes a citation)  
C. Once, with a count indicator  
D. Other (please describe)

**Recommended:** A  
**Reason:** The function returns a list of rule IDs, not a list of mentions. The order is "the order the reply first names them", which implies deduplication.

[Answer]: A

## Question 6: Handling edge cases in found_rule_ids
If the reply mentions "FIN-099" (not in passages) and "FIN-001" (in passages), we should:
A. Return only ["FIN-001"], silently dropping made-up IDs  
B. Return ["FIN-001"] and log a warning about FIN-099  
C. Return both and let the caller filter  
D. Other (please describe)

**Recommended:** A  
**Reason:** The prompt is clear: "An ID the search didn't find is never in the list" and "A rule ID the search didn't find (for example a made-up FIN-099) is never in the list." No logging is requested.

[Answer]: A

---

## Assumptions

Based on the given files and prompt, I am making these assumptions:

1. **The handbook format is stable:** Each rule starts with `### **{RULE_ID} {Title}**` or the cleaned version `### {RULE_ID} {Title}`, and the RULE_ID_PATTERN already accounts for this.

2. **Chroma distance is 0 to 2 for cosine:** Cosine distance ranges from 0 (identical) to 2 (opposite directions), so "1 minus distance" gives us 1 for perfect matches and negative for very dissimilar items. We clamp to [0, 1].

3. **TOP_K is already set:** The constant TOP_K=5 in handbook_search.py tells us how many passages to return, so we don't need to make it configurable.

4. **The collection query returns distances:** Chroma's query() returns distances in the 'distances' field when the collection uses cosine metric.

5. **No fuzzy ID matching:** We match rule IDs exactly with the regex pattern; "fin-001" (lowercase) or "FIN-01" (wrong format) are not matched.

6. **The search can return fewer than TOP_K:** If the handbook has fewer rules than TOP_K, or if Chroma's query returns fewer results, that's acceptable.

Please review the questions and provide your answers by filling in the [Answer]: lines. If all recommended options (A) are acceptable, simply reply "proceed" and I'll use them.
