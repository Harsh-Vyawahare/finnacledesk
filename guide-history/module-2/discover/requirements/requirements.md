# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The system must retrieve relevant handbook rules, provide them as context to Gemini, and show only verified sources—never citing rule IDs that weren't actually found in the handbook.

## Functional Requirements

### FR1: Split handbook into searchable rules
**What:** Parse the handbook markdown into individual rules, each with its rule ID (e.g., FIN-001), title (e.g., "Meals"), text content, and full_content for embedding.

**How:** Implement `split_into_rules(text)` in `build_index.py` using the given `RULE_ID_PATTERN` to find headings. Extract text from after each heading to the start of the next heading, strip leading/trailing whitespace, and construct `full_content` as `f"{rule_id} {title}\n\n{text}"`.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify that all 12 rules are extracted with correct boundaries—FIN-001's text contains "2,500" but not "FIN-003".

### FR2: Search handbook by semantic similarity
**What:** Given a question, return the TOP_K (5) most relevant handbook passages ranked by semantic similarity, each with a score from 0 to 1 where higher is better.

**How:** Implement `search(question)` in `handbook_search.py`. Use `embed_question()` to convert the question to a vector, `open_collection()` to access the index, and ChromaDB's `query()` method to find matches. Calculate score as `max(0.0, min(1.0, 1.0 - distance))` where distance is the cosine distance ChromaDB returns. Trust ChromaDB's ordering (best matches first).

**Test:** `test_the_closest_rule_comes_first()` checks that the best match has the highest score (> 0.99 for near-identical vectors). `test_passages_are_best_first_with_all_their_fields()` verifies descending score order and that all required fields (rule_id, title, text, source, score) are present with valid values.

### FR3: Extract only verified citations
**What:** Return rule IDs that the AI reply mentions AND that the search actually found, in the order the reply first mentions them, so made-up IDs like FIN-099 never become sources.

**How:** Implement `found_rule_ids(reply, passages)` in `handbook_search.py` as plain Python (no AI calls). Use the given `RULE_ID` regex pattern to find all rule IDs mentioned in the reply, deduplicate them while preserving first-mention order, and filter to keep only IDs present in the passages list.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies that FIN-099 is excluded when passages contain only FIN-001 and FIN-003. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms end-to-end that handler.py's citations list excludes made-up FIN-099 even when Gemini mentions it.

## Guardrails

**G1: No hallucinated sources**
- **Risk:** Gemini might cite plausible-sounding rule IDs (e.g., FIN-099) that don't exist in the handbook, misleading users.
- **Enforcement:** `found_rule_ids()` acts as a filter: only IDs present in the search results can become citations. This is enforced in `handler.py` where `cited_ids = handbook_search.found_rule_ids(reply, passages)` determines which passages appear in the response's `citations` field.
- **Test:** Success criteria #4 and `test_a_made_up_rule_is_never_shown_as_a_source()` verify no citation for FIN-099.

**G2: Rules never bleed into each other**
- **Risk:** If rule text extraction is wrong, FIN-001 might include FIN-003's content, causing incorrect search results.
- **Enforcement:** `split_into_rules()` stops each rule's text at the next heading (identified by `RULE_ID_PATTERN`), never at an arbitrary point.
- **Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text excludes "FIN-003".

**G3: Score range is always valid**
- **Risk:** Unexpected distance values from ChromaDB could produce scores outside [0, 1], breaking confidence calculations.
- **Enforcement:** Clamping with `max(0.0, min(1.0, 1.0 - distance))` ensures the score stays in bounds.
- **Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `0.0 <= s <= 1.0` for all scores.

**G4: No secrets in code or logs**
- **Risk:** API keys could leak into version control or terminal output.
- **Enforcement:** Keys remain in `.env`. The finish checklist includes a grep check on staged files. Logging never prints the full reply text that might contain key-like strings.
- **Test:** Success criteria #5 runs the key check command; it must find nothing.

## Testing Strategy

**Unit tests** (`tests/test_module2.py`): Use a fake embedder and throwaway ChromaDB collection to test splitting, searching, and citation filtering without requiring an API key or real index.

**Integration tests** (success criteria #2-4):
- Build the real index and confirm 12 rules are stored
- Search via `ask.py` and verify correct citations appear and made-up IDs don't

**Validation**: `uv run check.py` ensures code quality, and manual testing through the web UI (`POST /api/chat`) confirms the full flow works as users will see it.
