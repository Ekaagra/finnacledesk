# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**Current state:** The file has all imports, `MODEL_NAME`, `GeminiAPIError` class, and the `@traceable` decorator above `call_gemini()`. The function signature and docstring are complete, but the body only raises `NotImplementedError`.

**Changes needed:** 
- Replace the `NotImplementedError` line with the implementation
- Add a retry-wrapped helper function that calls Gemini
- Add timing logic to measure total duration including retries
- Extract and map token counts from `usage_metadata`
- Return the dict with `reply`, `usage_metadata`, and `duration`

**Why this file:** This is the only application file that needs changes per the module scope. The function is called by `handler.py` which already handles the response correctly.

## Tests to Write

**No new test files:** The locked test file `tests/test_module1.py` contains all required tests. It uses a fake Gemini client so tests run without an API key. The tests verify:
- Answer extraction
- Real token count mapping
- Question and instruction passing
- Duration reporting
- Retry on failure (1 failure → retry succeeds)
- Give up after 3 attempts
- Live Gemini call (skipped unless `RUN_LIVE=1`)

**Optional:** If I discover edge cases during implementation, I can add supplementary tests in a new file like `tests/test_module1_extra.py`, but this is not required for the module to pass.

## Implementation Order

1. **Create inner retry function** - Write a small function decorated with `@retry` from tenacity that takes the client and calls `generate_content()`. This isolates the retry logic.

2. **Set up timing** - Record start time before creating the client, so duration includes all attempts and waits.

3. **Create Gemini client** - Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.

4. **Call with retry** - Invoke the retry-wrapped function with the model name, message text, and config containing the system instruction.

5. **Extract response data** - Get `response.text` (or empty string), map the three token counts from `usage_metadata`, calculate duration.

6. **Return result dict** - Build and return the dict with keys `reply`, `usage_metadata` (nested dict), and `duration`.

7. **Handle exhausted retries** - If all 3 attempts fail, tenacity will raise an exception. Catch it and raise `GeminiAPIError` with a short message.

## What This Plan Will NOT Do

- **Not changing given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` stay exactly as they are.
- **Not adding logging:** The existing `@traceable` decorator already sends data to LangSmith. No additional logging is needed or wanted (per G1, to avoid exposing keys/settings).
- **Not validating the API key:** If the key is missing or invalid, Gemini will fail and the retry logic will exhaust, then raise `GeminiAPIError`. This is the correct behavior.
- **Not handling image input:** Module 1 is text-only. `handler.py` already rejects image attachments before calling `call_gemini()`.
- **Not using conversation history:** Module 1 passes only the current message. History handling comes in a later module.
- **Not changing library versions:** `pyproject.toml` stays as given per G3.

## Validation Steps

After implementation, I will run:
1. `uv run pytest tests/test_module1.py` - all tests must pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - must print a reply with real token counts > 0
3. `uv run check.py` - all checks must show PASS

These match the success criteria in requirements.md and the module prompt.
