# Execution Plan - Module 2: RAG over the Handbook

## Overview

This module adds retrieval-augmented generation (RAG) to FinnacleDesk by implementing three functions that enable semantic search over the Finance handbook. The work is focused and self-contained: only three functions in two files need to be filled in.

## Files to Change

### 1. `build_index.py` - Add rule splitting logic
**Function:** `split_into_rules(text: str) -> list[dict]`

**Current state:** Raises `NotImplementedError`

**What to add:**
- Use the given `RULE_ID_PATTERN` regex to find all rule headings (e.g., "### FIN-001 Meals")
- Skip any sections that don't have a valid rule ID matching `RULE_ID_PATTERN`
- For each valid match, extract:
  - `rule_id`: group 1 from the regex (e.g., "FIN-001")
  - `title`: group 2 from the regex (e.g., "Meals")
  - `text`: content from after the heading to the start of the next heading (or to end of handbook if this is the final rule), with leading/trailing whitespace stripped
  - `full_content`: f"{rule_id} {title}\n\n{text}" (the text that gets embedded)
- Return a list of dicts in handbook order

**Implementation details:**
- The final rule's text extends to the end of the handbook text if there is no following rule heading
- Only sections with headings matching `RULE_ID_PATTERN` become rules

**Lines affected:** Approximately 10-15 lines to implement the function

### 2. `handbook_search.py` - Add semantic search
**Function:** `search(question: str) -> List[dict]`

**Current state:** Raises `NotImplementedError`

**What to add:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to access the ChromaDB index
- Use `collection.query(query_embeddings=[...], n_results=TOP_K)` to find matches
- Build result list from ChromaDB's response:
  - Extract metadata (rule_id, title, text, source) for each result
  - Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
  - Return passages in ChromaDB's order (best first)

**Implementation details:**
- Trust ChromaDB's ordering; do not re-sort results
- Let errors from missing index propagate (don't catch or convert to empty list)

**Lines affected:** Approximately 15-20 lines to implement the function

### 3. `handbook_search.py` - Add citation filtering
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**Current state:** Raises `NotImplementedError`

**What to add:**
- Use the given `RULE_ID` regex pattern to find all rule IDs mentioned in the reply
- Build a set of rule IDs from the passages parameter (the IDs that search actually found)
- Filter the reply's IDs to keep only those in the passages set
- Return in first-mention order, deduplicated

**Implementation details:**
- Plain Python only - no AI calls
- Return only IDs present in the retrieved passages
- Deduplicate while preserving first-mention order

**Lines affected:** Approximately 8-12 lines to implement the function

## Tests to Write

No new test files are needed. All requirements are covered by the existing `tests/test_module2.py`:
- `test_the_handbook_splits_into_its_12_rules()` - validates FR1 (splitting)
- `test_each_rule_has_its_id_title_and_text()` - validates FR1 (boundaries)
- `test_the_closest_rule_comes_first()` - validates FR2 (search accuracy)
- `test_passages_are_best_first_with_all_their_fields()` - validates FR2 (ordering and structure)
- `test_only_rule_ids_the_search_found_are_kept()` - validates FR3 (filtering)
- `test_a_made_up_rule_is_never_shown_as_a_source()` - validates FR3 (end-to-end)
- `test_live_the_meal_question_finds_fin_001()` - integration check (skipped by default)

## What Will NOT Change

**Protected files** (must not be modified):
- `tests/test_module2.py` - locked test file
- `handler.py` - already implements RAG flow using our functions
- `main.py` - server entry point
- `ui/` - web interface
- `.env` - API keys

**Protected sections in files we're editing:**
- `build_index.py`: download, cleaning, embedding, ChromaDB storage logic
- `handbook_search.py`: `open_collection()`, `embed_question()`, constants

## Verification Steps

After implementing the three functions:

1. **Run unit tests:** `uv run pytest tests/test_module2.py`
   - Expected: All tests pass except the `@pytest.mark.live` test (skipped)

2. **Build the index:** `uv run build_index.py`
   - Expected: Final line shows "Rules indexed: 12"

3. **Test real search:** `uv run ask.py "What is my meal limit?" --as E012`
   - Expected: Reply cites FIN-001, citations list includes FIN-001

4. **Test made-up IDs are filtered:** `uv run ask.py "What does rule FIN-099 say?" --as E012`
   - Expected: No citation for FIN-099 appears in the response

5. **Code quality:** `uv run check.py`
   - Expected: All checks pass

6. **Web UI test:** Send a Finance question via `POST /api/chat`
   - Expected: Response includes citations with verified rule IDs

## Estimated Effort

- Total implementation: ~40 lines of code across 3 functions
- Testing and verification: ~15 minutes after implementation
- Low complexity: straightforward data processing, no new dependencies or architecture changes
