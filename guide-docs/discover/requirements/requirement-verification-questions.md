# Requirements Verification Questions - Module 1

Before writing the formal requirements, I need to clarify a few details about how `call_gemini()` should behave.

---

## Question 1: Empty response handling
When Gemini returns a response but the text field is empty (which can happen), should `call_gemini()`:

**A)** Return an empty string `""` for the reply field (recommended)  
**B)** Treat it as an error and retry  
**C)** Return a default message like "No response"  
**D)** Other (please describe)

**Recommended:** A - Return empty string, let the handler decide what to do

**Reason:** The docstring says `reply: the answer's text ("" if there is none)`, so empty responses are expected and should not trigger retries.

[Answer]: A

---

## Question 2: Response field access
The Gemini response object has a `text` property. Should the code:

**A)** Access `response.text` directly (recommended)  
**B)** Access `response.candidates[0].content.parts[0].text`  
**C)** Use a try-except to handle missing text gracefully  
**D)** Other (please describe)

**Recommended:** A - Direct property access since the SDK provides it

**Reason:** The `google.genai` library provides a convenient `.text` property that handles the underlying structure.

[Answer]: A

---

## Question 3: Which exceptions should trigger a retry?
When a call to `generate_content()` fails, should the retry logic catch:

**A)** All exceptions (any `Exception`) (recommended)  
**B)** Only network/API errors (like `RuntimeError`, `ConnectionError`)  
**C)** A specific list of Gemini exceptions  
**D)** Other (please describe)

**Recommended:** A - Catch all exceptions to handle any transient failure

**Reason:** The tests use `RuntimeError` to simulate failures. Gemini can fail in various ways (rate limits, timeouts, overload), and all should trigger retry.

[Answer]: A

---

## Question 4: Duration calculation
The duration field should include:

**A)** Only the successful call time (recommended)  
**B)** All attempts including failed retries and wait times  
**C)** Only the actual API call time, excluding retries  
**D)** Other (please describe)

**Recommended:** B - Total time including retries

**Reason:** The docstring says "the seconds the call took, including any retries", which means we measure from start to finish of the whole operation.

[Answer]: B

---

## Question 5: Final error message
When all 3 attempts fail, the `GeminiAPIError` message should be:

**A)** "Failed to get response from Gemini after 3 attempts" (recommended)  
**B)** Include the last exception's message  
**C)** A very short message like "Gemini unavailable"  
**D)** Other (please describe)

**Recommended:** A - Clear, concise message

**Reason:** The rule says "raise GeminiAPIError with a short message". The employee sees handler.py's friendly version, so this message is mainly for logs.

[Answer]: A

---

## Assumptions

Based on the given files and the task description, I'm making these assumptions:

1. **API key validation**: I assume the `.env` file has a valid `GEMINI_API_KEY`. The function doesn't need to validate the key format or check if it's missing (os.getenv returns None if missing, and Gemini will fail, triggering a retry then error).

2. **Model availability**: I assume `MODEL_NAME = "gemini-3.5-flash-lite"` is correct and available through the Google GenAI API.

3. **Token count presence**: I assume Gemini's `usage_metadata` always has `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields when a response succeeds.

4. **Tenacity decorator placement**: I'll use tenacity's `@retry` decorator on the actual Gemini call, not on the outer function, so the duration timer can wrap the whole operation.

5. **Response structure**: I assume a successful Gemini response has the structure shown in test_module1.py's FakeClient: a `text` property and a `usage_metadata` namespace with token counts.

If any of these assumptions are incorrect, please let me know!
