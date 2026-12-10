# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting each rule's text, should we include the rule heading itself (e.g., "### FIN-001 Meals") in the `text` field, or only the content that follows the heading?

**Options:**
- A. Include the heading in the `text` field
- B. Exclude the heading from the `text` field (only content after heading) ✓ **Recommended**
- C. Other (please describe)

**Reason:** The task specifies `full_content = f"{rule_id} {title}\n\n{text}"`, which reconstructs the heading separately, suggesting `text` holds only the paragraph content. This also matches the test assertion that FIN-001's text should contain "2,500" (the limit) but not "FIN-003" (the next rule's ID).

[Answer]: **B. Exclude the heading from the `text` field.** Extract the text starting immediately after the rule heading identified by `RULE_ID_PATTERN` and continue until the next valid rule heading or the end of the handbook. This ensures that a rule never includes the content of the next rule. Sections without a valid rule ID should be skipped.

---

## Question 2: Whitespace handling in rule text
How should we handle whitespace and blank lines in the extracted rule text?

**Options:**
- A. Keep all original whitespace and blank lines exactly as they appear
- B. Strip leading/trailing whitespace but preserve internal structure ✓ **Recommended**
- C. Normalize all whitespace to single spaces
- D. Other (please describe)

**Reason:** The docstring says "with spaces trimmed," suggesting we clean up the boundaries but preserve the internal structure of the text for readability.

[Answer]: **B. Strip leading/trailing whitespace but preserve internal structure.** Remove leading and trailing whitespace from the extracted rule text while preserving internal paragraphs, blank lines, and formatting. Do not normalize all whitespace into single spaces.

---

## Question 3: ChromaDB distance to score conversion
The ChromaDB query returns cosine distances. Should we clamp the score calculation to ensure it stays strictly within [0, 1] even if distance values are unexpected?

**Options:**
- A. Trust ChromaDB distances are always in [0, 1], so score = 1 - distance
- B. Clamp the result: score = max(0, min(1, 1 - distance)) ✓ **Recommended**
- C. Raise an error if distance is outside [0, 1]
- D. Other (please describe)

**Reason:** The task says "score from 0 to 1" and "kept between 0 and 1," suggesting defensive programming. The test checks `0.0 <= s <= 1.0`, which a clamped value will always pass.

[Answer]: **B. Clamp the result between 0 and 1.** Calculate the score as `1 - cosine_distance`, using the distance returned by ChromaDB. Use `score = max(0.0, min(1.0, 1.0 - distance))`. A higher score must always represent a closer match.

---

## Question 4: Rule ID extraction in found_rule_ids()
When scanning the reply for rule IDs, should we match case-sensitively?

**Options:**
- A. Case-sensitive matching only (FIN-001 matches, fin-001 does not) ✓ **Recommended**
- B. Case-insensitive matching (fin-001 would match FIN-001)
- C. Other (please describe)

**Reason:** The handbook uses uppercase rule IDs consistently, the given RULE_ID pattern matches uppercase letters `[A-Z]+`, and Gemini's system instruction asks it to cite IDs like "FIN-001," suggesting case-sensitive matching is expected.

[Answer]: **A. Case-sensitive matching only.** Rule IDs should match exactly as defined by the given `RULE_ID_PATTERN` in `handbook_search.py`. For example, `FIN-001` should match, but `fin-001` should not.

---

## Question 5: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "Per FIN-001, meals are covered (FIN-001)"), should we include it once or multiple times in the returned list?

**Options:**
- A. Include each ID only once (deduplicated list) ✓ **Recommended**
- B. Include each ID every time it appears (preserving duplicates)
- C. Other (please describe)

**Reason:** "In the order the reply first names them" means we track the first position of each unique ID.

[Answer]: **A. Include each ID only once, at its first occurrence.** Implement `found_rule_ids()` using plain Python, without making any AI calls. Return unique rule IDs in the order they first appear in the reply, and include only IDs that were returned by the search. This ensures that made-up rule IDs cannot become sources and makes citation extraction deterministic.

---

## Question 6: Order of passages in search results
ChromaDB returns results in best-match order. Should we trust this order or re-sort by score ourselves?

**Options:**
- A. Trust ChromaDB's order and use it directly ✓ **Recommended**
- B. Re-sort the results by score descending to guarantee best-first order
- C. Other (please describe)

**Reason:** ChromaDB already returns results in best-match order, so preserving its order meets the "best first" requirement without unnecessary re-sorting.

[Answer]: **A. Trust ChromaDB's order and use it directly.** Return passages in the order provided by ChromaDB, with the best matches first. Do not re-sort the results yourself. If the index has not been built, the provided `open_collection()` should raise a clear error asking the user to run `build_index.py`. The `search()` function should not catch or hide this error. Return an empty list only when the search finds no results, not when the index is missing.

---

## Assumptions

1. **The handbook structure is consistent:** Every rule follows the pattern `### **RULE-ID Title**` or `### RULE-ID Title` (after cleaning), and there are no rules without IDs.

2. **ChromaDB setup is correct:** The index built by `build_index.py` uses the same embedding model (`gemini-embedding-2`) and distance metric (cosine) that `search()` expects.

3. **No special rule IDs:** Rule IDs follow the pattern `[A-Z]+-\d{3}` (letters, hyphen, three digits) consistently across the handbook. No edge cases like `FIN-1` or `FIN-0001`.

4. **Gemini mentions rule IDs in standard format:** When Gemini cites a rule, it uses the exact format "FIN-001" (not "fin-001" or "FIN 001").

5. **The handbook has exactly 12 rules:** Based on the test expectations and the saved handbook content, there are 12 rules to extract.

6. **Empty or malformed replies are okay:** `found_rule_ids()` should return an empty list if the reply contains no rule IDs or if none of the mentioned IDs were returned by the search. However, if the index has not been built, the clear error from `open_collection()` must propagate rather than being converted into an empty list.