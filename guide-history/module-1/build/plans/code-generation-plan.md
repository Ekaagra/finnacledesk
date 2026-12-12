# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Define the retry-wrapped helper function
- [x] Create an inner function `_call_with_retry(client, model, contents, config)` inside `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=2))`
- [x] Inside this helper, call `client.models.generate_content(model=model, contents=contents, config=config)`
- [x] Return the response object from Gemini

**Why separate function:** Tenacity's `@retry` decorator needs to wrap the actual API call. By putting it in an inner function, the outer function can measure total duration and handle the final exception.

**What this looks like:** The retry logic is isolated - if `generate_content()` raises any exception, tenacity automatically retries with exponential backoff (1s, then 2s) up to 3 total attempts.

### Step 2: Set up duration timing
- [x] At the very start of `call_gemini()`, record `start_time = time.time()`
- [x] This captures the moment before we create the client, so duration includes everything

**Why at the start:** FR5 requires "total time taken, from the start of the first attempt to the end", including retries and waits. Recording time before the client creation ensures we count everything.

### Step 3: Create the Gemini client
- [x] Call `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This uses the key from the environment (loaded by `load_dotenv()` at module level)

**Why this pattern:** The task rules specify exactly this call signature. The `genai.Client` reads the key and sets up the connection to Gemini's API.

### Step 4: Prepare the config and call with retry
- [x] Create `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the retry helper: `response = _call_with_retry(client, MODEL_NAME, message_text, config)`
- [x] Wrap this in a try-except block to catch tenacity's final exception if all retries fail

**Why use GenerateContentConfig:** This is how the google-genai library passes the system instruction (the prompt that tells Gemini "you are FinnacleDesk"). The test `test_it_sends_the_question_and_the_instruction` verifies we use this exact pattern.

**What happens on retry:** If the call fails, tenacity waits (1s or 2s) then tries again, up to 3 times total. If all 3 fail, tenacity raises `RetryError`.

### Step 5: Extract the reply text
- [x] Get `reply_text = response.text if response.text else ""`
- [x] This handles both normal responses and empty/None text without failing

**Why the if-else:** Gemini might return a response with no text (empty answer). FR2 says return `""` rather than failing. Using `if response.text else ""` ensures we always have a string.

### Step 6: Extract and map token counts
- [x] Read `usage = response.usage_metadata`
- [x] Create the token dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why map the names:** Gemini uses `prompt_token_count` but LangSmith and our API expect `input_tokens`. FR3 specifies this exact mapping. These counts must come directly from Gemini - never calculated or estimated - because they're the real billing numbers.

### Step 7: Calculate duration and return result
- [x] Calculate `duration = time.time() - start_time`
- [x] Build the result dict with keys `reply`, `usage_metadata`, and `duration`
- [x] Return this dict

**Why calculate here:** We want the total time including all retries and waits. By subtracting start_time (from step 2) from the current time, we get the full operation duration.

### Step 8: Handle retry exhaustion
- [x] In the except block (catching tenacity's `RetryError`), raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`
- [x] This converts tenacity's exception to our custom error that `handler.py` knows how to handle

**Why catch and re-raise:** The handler expects `GeminiAPIError`, not tenacity's `RetryError`. FR6 says raise our error "with a short, clear message". The handler then shows the employee a friendly version.

## Code Structure Summary

The final `call_gemini()` body will look like:

```
def call_gemini(message_text, system_instruction):
    # Step 1: Define retry helper (nested function with @retry)
    # Step 2: start_time = time.time()
    # Step 3: client = genai.Client(...)
    # Step 4: config = types.GenerateContentConfig(...)
    # Step 4: try: response = _call_with_retry(...)
    # Step 5: reply_text = response.text if response.text else ""
    # Step 6: usage_metadata = {...}
    # Step 7: duration = time.time() - start_time
    # Step 7: return {reply, usage_metadata, duration}
    # Step 8: except RetryError: raise GeminiAPIError(...)
```

This structure keeps the retry logic separate (inner function), measures total time (start to finish), and returns exactly what the tests and handler expect.

## What the Code Will NOT Do

- **No logging of keys or settings:** Per G1, no print or logger statements that show the API key or config values
- **No additional retry logging:** The `@traceable` decorator already logs to LangSmith; no extra logging needed
- **No token calculation:** Token counts come directly from `usage_metadata`, never computed
- **No fallback handling:** If `usage_metadata` is missing, let it fail naturally (Gemini should always provide this on success)
- **No changes to imports or decorators:** Keep the given `@traceable` line and all imports exactly as they are

## Validation After Each Step

After completing all steps:
1. Run `uv run pytest tests/test_module1.py -v` to see which tests pass
2. If any test fails, read the failure message and fix that specific issue
3. Once all tests pass, run the full success criteria validation (ask.py and check.py)
