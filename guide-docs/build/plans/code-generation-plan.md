# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all matches of `RULE_ID_PATTERN` in the input text using `re.finditer()`
- [x] Skip any sections that do not have a valid rule ID matching the given `RULE_ID_PATTERN`
- [x] Store match positions (start and end) along with rule_id and title from groups
- [x] Loop through matches and extract text between each heading and the next (or end of text)
- [x] For each rule, strip whitespace from text and construct the dict with rule_id, title, text, and full_content
- [x] Return the list of rule dicts

**Why this order:** Finding all matches first lets us know where each rule starts and where the next begins, making text extraction straightforward. Only sections with valid rule IDs become rules.

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to retrieve matches
- [x] Extract distances and metadatas from the query result
- [x] Build a list of passage dicts, iterating through results and calculating score = max(0.0, min(1.0, 1.0 - distance))
- [x] Return the list of passages (in ChromaDB's order)

**Why this order:** Embedding and collection opening must happen before the query. Building the result list after the query ensures we have all data.

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`

**This function ensures made-up rule IDs are never shown as sources.**

Implementation steps:
- [x] Use plain Python only - **no AI calls**
- [x] Extract all IDs mentioned in reply using `RULE_ID.findall(reply)`
  - Example: "Per FIN-099 and FIN-001, meals are covered (FIN-001)." → `["FIN-099", "FIN-001", "FIN-001"]`
- [x] Build a set of valid IDs from the retrieved passages: `valid_ids = {p["rule_id"] for p in passages}`
  - Example: `passages = [{"rule_id": "FIN-001", ...}, {"rule_id": "FIN-003", ...}]` → `{"FIN-001", "FIN-003"}`
- [x] Filter mentioned IDs to keep only those present in `valid_ids`
  - This is where made-up IDs get rejected: FIN-099 is not in `{"FIN-001", "FIN-003"}` so it's filtered out
- [x] Deduplicate while preserving first-mention order (use a seen set during iteration)
  - Track seen IDs to avoid adding duplicates, but keep first occurrence order
- [x] Return the filtered list
  - Example result: `["FIN-001"]` (FIN-099 removed, FIN-001 deduplicated)

**Why this works:** The `passages` parameter contains only rules that the semantic search actually found in the indexed handbook. If a rule ID doesn't exist in the handbook, it was never indexed, so it never appears in `passages`, so it gets filtered out here. This guarantees that made-up rule IDs like FIN-099 can never become sources.

**Why this order:** We need both the reply's IDs and the passages' IDs before filtering. Deduplication happens during the filtering loop to preserve order efficiently.

### Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py` - all non-live tests must pass
- [x] Check output for any failures and fix issues

**Result:** ✅ 6 passed, 1 skipped in 3.29s

### Step 5: Build the index
- [x] Run `uv run build_index.py` to build the real index with the saved handbook
- [x] Verify the output ends with "Rules indexed: 12"

**Result:** ✅ "Rules indexed: 12"

### Step 6: Test with ask.py
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify FIN-001 appears in citations
- [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Verify FIN-099 does NOT appear in citations

### Step 7: Run check.py
- [ ] Run `uv run check.py` and verify all lines pass
- [ ] Fix any linting or type issues

### Step 8: Test through web UI route
- [ ] Start the server if needed
- [ ] Send a POST request to `/api/chat` with a Finance question
- [ ] Verify the response includes citations with verified rule IDs

## Protected Files - DO NOT MODIFY

- `tests/test_module2.py` - locked test file
- `handler.py` - already implements the RAG flow
- `main.py` - server entry point
- `ui/` - web interface
- `.env` - API keys
- Protected sections in `build_index.py`: everything except `split_into_rules()` body
- Protected sections in `handbook_search.py`: `open_collection()`, `embed_question()`, constants

## Success Criteria

All steps complete when:
- All unit tests in `tests/test_module2.py` pass (except skipped live test)
- `build_index.py` outputs "Rules indexed: 12"
- `ask.py` queries cite correct rules and filter out made-up IDs
- `check.py` passes all checks
- Web UI test shows citations with verified rule IDs
