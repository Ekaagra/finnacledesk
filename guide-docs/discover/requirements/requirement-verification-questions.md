# Requirements Verification Questions: Module 3a

## Question 1: Error response format
When the tool is called without an asker_id in the request meta (which should never happen in production), what kind of error should it raise?

**Options:**
A. Return an empty list of claims
B. Raise a ValueError with a clear message about the missing asker
C. Raise a RuntimeError with a clear message about the missing asker
D. Log a warning and return all claims (not recommended for security)

**Recommended:** C (RuntimeError is typically used for runtime configuration issues)

**[Answer]:** C - Following the test requirement and standard error handling patternsC

## Question 2: Date field sorting
The claims should come "newest first". Should this be sorted by expense_date (when the expense happened) or submitted_on (when the claim was filed)?

**Options:**
A. Sort by expense_date (newest first)
B. Sort by submitted_on (newest first)
C. Sort by claim_id (assuming higher numbers are newer)
D. Other (please describe)

**Recommended:** A (expense_date seems more meaningful to employees looking for recent expenses)

**[Answer]:** A - Sort by expense_date, newest firstA

## Question 3: Amount field format
The claims amounts are in rupees. Should the tool return them as:

**Options:**
A. Integers (e.g., 4200)
B. Float numbers (e.g., 4200.0)
C. Strings with currency symbol (e.g., "₹4200")
D. Keep the format exactly as it appears in the CSV

**Recommended:** A or D (the tests expect numeric values; integers are cleaner for whole rupee amounts)

**[Answer]:** A - Return as integers (the CSV has whole numbers, keep them as integers)A

## Question 4: Field selection
Should the tool return all fields from expense_claims.csv, or only a subset?

**Options:**
A. All fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
B. All fields except decided_by (may be internal)
C. All fields except employee_id (redundant since the user knows their own ID)
D. Other (please describe)

**Recommended:** A (the tests check for all eight fields explicitly, including employee_id)

**[Answer]:** A - Return all fields from the CSVA

## Question 5: Unknown employee handling
When an employee_id exists in employees.csv but has no claims, should the tool:

**Options:**
A. Return an empty list
B. Raise an error saying "No claims found"
C. Return a message in JSON format
D. Other (please describe)

**Recommended:** A (test_an_unknown_employee_gets_no_claims expects an empty list)

**[Answer]:** A - Return an empty listA

## Question 6: CSV file location
The expense_claims.csv file is in the data/ folder. Should the tool:

**Options:**
A. Use a hardcoded relative path like "data/expense_claims.csv"
B. Use Path(__file__).parent.parent / "data" / "expense_claims.csv" to be more robust
C. Load the path from an environment variable
D. Other (please describe)

**Recommended:** B (more reliable across different working directories)

**[Answer]:** B - Use Path(__file__).parent.parent to find the data folder reliablyB

---

## Assumptions

Based on the existing code and tests, I'm making these assumptions:

1. **CSV parsing:** The tool will use Python's standard `csv` module or pandas to read expense_claims.csv
2. **Logging:** Any logging will use `logger.error()` or similar to write to stderr, never print() to stdout
3. **Empty input model:** The Pydantic model for inputs will be an empty BaseModel with no fields
4. **Context parameter:** The tool will follow the search_handbook pattern with `ctx: Context` as the last parameter
5. **JSON response:** The tool returns a JSON string (not a Python dict), since `call_tool` in mcp_runtime.py parses it with json.loads()
6. **Data directory access:** The finnacle_mcp_server package can access ../data/ relative to its location
