# Module 4: Requirements Verification Questions

## Question 1: Check order when multiple rules fail
When a claim fails both FIN-003 (deadline) and FIN-008 (duplicate), which rule should be reported as the `decided_by`?

**Options:**
- A. FIN-003 (deadline checked first)
- B. FIN-008 (duplicate checked first)
- C. Either one is fine
- D. Other (please describe)

**Recommended:** B - The docstring says duplicates win over the deadline, and the test `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 should be reported.

[Answer]:FIN-008 (duplicate) takes priority over FIN-003 (deadline). If both fail, report FIN-008 as the refusal reason.

---

## Question 2: Vendor normalization
When comparing vendors for duplicates, should we normalize by:

**Options:**
- A. Convert to uppercase and collapse multiple spaces to one
- B. Convert to lowercase and collapse multiple spaces to one
- C. Remove all spaces entirely
- D. Other (please describe)

**Recommended:** A - The docstring example shows "Cafe  Aroma" matching "CAFE AROMA", suggesting uppercase conversion and space normalization.

[Answer]:Convert vendor names to uppercase and collapse extra spaces before comparison. Build a set of (vendor, date) pairs once from earlier claims and use it to identify duplicates.

---

## Question 3: Date comparison for deadline
For FIN-003, a claim that is exactly 30 days old should:

**Options:**
- A. Pass (30 days is within the limit)
- B. Fail (30 days is too old)
- C. Go to manager review
- D. Other (please describe)

**Recommended:** A - The docstring says "at most max_age_days old passes (30 days passes, 31 fails)" and the test confirms this.

[Answer]:Calculate age using APP_NOW (course date) minus expense_date. Exactly 30 days passes; 31 days fails and is refused under FIN-003.

---

## Question 4: Check structure in result
Each check in the `checks` list must include:

**Options:**
- A. Only rule_id, name, and passed
- B. rule_id, name, checked (what was compared), and passed
- C. rule_id, name, checked, passed, and expected_value
- D. Other (please describe)

**Recommended:** B - The docstring specifies these four fields, and the test `test_each_check_says_what_was_compared` verifies this.

[Answer]:Each check must contain rule_id, name, checked, and passed. The checked field should explain what was compared in plain language, with amounts formatted as whole rupees with commas.

---

## Question 5: Grade not in rule card
When an employee's grade has no meal_limit entry in the rules dict:

**Options:**
- A. Refuse the claim (FIN-001)
- B. Approve the claim (no limit means unlimited)
- C. Send to manager_review with decided_by ""
- D. Other (please describe)

**Recommended:** C - The docstring says "anything not clearly fine goes to manager_review" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]:Send the claim to manager_review. Never automatically approve a claim when its grade has no known meal limit. An empty grade is treated the same way.

---

## Question 6: Check order in result
The three checks should appear in the result in this order:

**Options:**
- A. FIN-001, FIN-003, FIN-008
- B. FIN-008, FIN-003, FIN-001 (order they're evaluated)
- C. Any order is fine
- D. Other (please describe)

**Recommended:** A - The test `test_a_claim_that_passes_all_three_rules_is_approved` verifies the check order is ["FIN-001", "FIN-003", "FIN-008"].

[Answer]:Return checks in this order: FIN-001, FIN-003, FIN-008, regardless of evaluation priority.

---

## Assumptions

1. **Date format in claims:** The `expense_date` in both the claim and earlier_claims is a string in "YYYY-MM-DD" format that needs to be parsed to datetime.date for comparison.

2. **Vendor field presence:** All claims (current and earlier) have a "vendor" field that is a string (possibly with extra spaces or different capitalization).

3. **Amount comparison:** The meal limit check uses a simple numeric comparison (amount <= limit for pass).

4. **Empty grade handling:** An empty grade string ("") should be treated the same as a grade not found in the meal_limit dict (manager review).

5. **Check names:** The "name" field in each check can be a human-readable description of what the rule does (not specified in tests, so we have flexibility here).

6. **Pure function guarantee:** The function truly receives everything it needs as arguments - no need to access any global state, files, or databases.
