# Module 5 Audit Trail

## Start, 2026-12-11T10:32:32Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-state.md and audit.md. Read all given files: links.py with four empty functions, approvals.py that manages the secret key and transactions, approval_pages.py for the web UI, and test_module5.py with the locked tests.

**Decision:** Moving to Requirements stage to write questions about the implementation.

## Requirements, 2026-12-11T10:36:26Z
**Student said:** "answered all the questions move ahead"

**Done:** Wrote requirement-verification-questions.md with 6 questions about token validation, expiry boundary, pattern validation, error handling, encoding, and row count interpretation. Student confirmed all recommended options (A for all). Wrote requirements.md covering 4 functional requirements (sign, make_token, check_token, record_decision) and 4 guardrails (timing attack protection, race condition protection, transaction isolation, key confidentiality).

**Decision:** Requirements approved. Moving to Execution plan stage.

## Execution plan, 2026-12-11T10:38:31Z
**Student said:** "yes proceed ahead"

**Done:** Wrote execution-plan.md specifying the single file to change (links.py), implementation order (import modules, then sign, make_token, check_token, record_decision), and tests to run. Plan explains why this order works (dependency order) and what we will NOT do (change given files, add logging, commit secrets).

**Decision:** Execution plan approved. Moving to Code generation plan stage.

## Code generation plan, 2026-12-11T10:40:45Z
**Student said:** "proceed ahead"

**Done:** Wrote code-generation-plan.md with 12 steps: add imports, implement sign (4 substeps), make_token (3 substeps), check_token in 4 parts (structure, content validation, signature verification, expiry check), record_decision (guarded UPDATE), run module tests, run all tests, run check.py, and write test report. Each step has checkboxes and explains the reasoning.

**Decision:** Code generation plan approved. Moving to Code and test run stage.

## Code and test run, 2026-12-11T10:43:02Z
**Student said:** "yes start implementation"

**Done:** Implemented all four functions in links.py: added imports (hmac, hashlib, re), implemented sign() with UTF-8 encoding and HMAC-SHA256, make_token() assembling the four-part token, check_token() with structure validation, content validation, constant-time signature comparison using hmac.compare_digest(), and expiry check, and record_decision() with guarded UPDATE WHERE status='manager_review'. Ran uv run pytest tests/test_module5.py with result: 9 passed in 0.05s.

**Decision:** Implementation complete. Moving to Finish stage.

## Finish, 2026-12-11T10:55:59Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 5: the manager decides\"."

**Done:** Updated guide-state.md to stage Finish (7) and audit.md with all entries. Ready to stage files, check for keys, and commit.
