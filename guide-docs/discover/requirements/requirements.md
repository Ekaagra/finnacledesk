# Requirements - Module 1: The Gemini Call

## Goal

Implement the `call_gemini(message_text, system_instruction)` function in `gemini_client.py` so FinnacleDesk can send employee questions to Google's Gemini AI and return reliable answers with accurate token usage data for cost tracking.

## Functional Requirements

### FR1: Send question to Gemini
The function must call Google's Gemini API using the `google-genai` library. It passes the user's message text as the content and the system instruction (which tells Gemini it's FinnacleDesk) through the config parameter. The API key comes from the `GEMINI_API_KEY` environment variable (loaded from `.env`).

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the call uses the correct model name and passes both the message text and system instruction.

### FR2: Return the AI's answer
The function must extract Gemini's reply text directly from `response.text` and return it in a dict with key `reply`. If Gemini returns no text (empty response or None), the function returns an empty string `""` rather than failing or retrying.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's text.

### FR3: Return real token counts
The function must read token usage directly from Gemini's response `usage_metadata`. The following fields must be mapped exactly:

- `prompt_token_count` → `input_tokens`
- `candidates_token_count` → `output_tokens`
- `total_token_count` → `total_tokens`

Return these values in the dict under `usage_metadata` with keys `input_tokens`, `output_tokens`, and `total_tokens`.

Token counts must always come directly from Gemini's response. Never estimate, manually calculate, or invent token counts. These are the actual token counts Gemini uses for billing, and LangSmith needs the real values to calculate and display accurate call costs.

If `usage_metadata` is missing, do not implement special fallback handling or estimate token counts.

**Test:** `test_it_returns_the_real_token_counts` verifies all three counts match the response exactly.

### FR4: Retry on failure
If the Gemini API call fails, regardless of the exception type, the function must retry the call.

It must make at most 3 attempts in total, with exponential backoff:
- After the first failure, wait 1 second.
- After the second failure, wait 2 seconds.
- Do not wait after the third and final failure.

Use tenacity with:
- `stop_after_attempt(3)`
- `wait_exponential(multiplier=1, min=1, max=2)`

Do not use a 4-second wait. The increasing waits give a temporarily busy Gemini API time to recover while ensuring the employee receives a response within seconds.

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts` verifies that after 3 failures the function raises `GeminiAPIError` and does not try a fourth time.

### FR5: Report operation duration
The function must measure and return the total time taken, in seconds, from the start of the first attempt to the end of the successful call (or the final failure). This duration includes all retry attempts and waiting times. The returned dict includes a `duration` key with a number (int or float) of seconds.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number and is non-negative.

### FR6: Raise error after exhausting retries
If all 3 attempts fail, the function must raise a `GeminiAPIError` exception (already defined in the file) with a short, clear message such as `"Failed to reach Gemini after 3 attempts"`.

The existing handler in `handler.py` catches this exception and converts it into a friendly employee-facing message. Do not expose sensitive API details in the error message.

**Test:** `test_it_gives_up_after_three_attempts` verifies that a `GeminiAPIError` is raised after exactly 3 attempts.

## Guardrails

### G1: API key and settings security
The API key must stay in the `.env` file. The code reads it using `os.getenv("GEMINI_API_KEY")` but must never print, log, expose, or write the key value to any file, including logs, test output, or committed code.

Configuration settings must also never be logged or exposed.

No API key or configuration settings should appear in additional retry logs or error messages.

**Enforcement:** The function uses `os.getenv()` to read the key. No print, logger call, or file write statement references the key or sensitive settings. The Finish stage runs a key-check command on staged files to confirm no key appears in the commit.

### G2: Preserve tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. It sends each call to LangSmith with the model name, token counts, and cost. Removing or modifying it would break cost tracking.

No additional retry logging is required because the existing `@traceable` decorator already traces calls.

**Enforcement:** The code adds the function body only - the decorator line stays as given. The `uv run check.py` validation includes a LangSmith tracing check.

### G3: Use specified libraries and versions
The code must use the exact libraries and call patterns from the task rules: `genai.Client(api_key=...)`, `client.models.generate_content(...)`, `types.GenerateContentConfig(system_instruction=...)`, and tenacity retry with the specified parameters (`stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=2)`).

The library versions in `pyproject.toml` must not change.

**Enforcement:** Code review confirms the call structure matches the rules. Tests pass using these exact libraries. No changes to `pyproject.toml`.

## Success Criteria Summary

The implementation is complete when:

1. All tests in `test_module1.py` pass (fake Gemini tests only; live test is skipped).
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a real reply with token counts greater than 0.
3. `uv run check.py` shows PASS for every check including the Gemini API test.
4. Token counts match Gemini's actual `usage_metadata` values exactly.
5. Retry behaviour is limited to 3 attempts with 1-second and 2-second waits.
6. No API key or configuration settings are exposed in logs, output, or error messages.