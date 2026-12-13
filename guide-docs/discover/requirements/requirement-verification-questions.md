# Requirements verification questions: Module 3b

## Question 1: Staff ID pattern matching
When checking for other employees' staff IDs in the message, should the guard:

**A)** Match only the exact pattern E followed by digits (E012, E013) and its lowercase version (e012, e013)? *(Recommended: matches the given examples and test cases)*

**B)** Also match patterns with spaces or punctuation like "E 012" or "E-012"?

**C)** Also match staff IDs mentioned in natural language like "employee twelve" or "staff member 12"?

**D)** Other (please describe)

**Why I recommend A:** The task description and test cases show E012 and e012 as the patterns to catch. Keeping the pattern simple (letter E + digits, case-insensitive) is enough and won't create false positives.

[Answer]:D — Other
The pattern should match the letter E (uppercase or lowercase), followed by exactly 3 or 4 digits, as a whole word. For example, E012 and e012 should match, but harmless text should not trigger a refusal.

---

## Question 2: Refusal message wording
When refusing a message that asks about another employee's claims, the refusal message should:

**A)** Be direct and brief: "You can only view your own expense claims." *(Recommended: clear and doesn't reveal why we know they meant another person)*

**B)** Mention the specific ID found: "You asked about E012. You can only view your own claims."

**C)** Suggest an alternative: "You can only view your own claims. Contact Finance for questions about other employees."

**D)** Other (please describe)

**Why I recommend A:** It tells the employee what they can do without drawing attention to the detection mechanism or making assumptions about their intent.

[Answer]: D – Other: Use the exact refusal title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." Do not mention the other employee's ID.D — Other
Use the exact refusal:
- Title: Only your own claims
- Reason: You can only see your own expense claims. Other employees' claims are private.
Do not mention or repeat the other employee's ID.

---

## Question 3: LangGraph state structure
The agent's state should track:

**A)** A list of Content objects (the conversation), plus counters and accumulators for ai_calls, tokens, steps, and tool_results? *(Recommended: keeps everything LangGraph needs in state, easy to update in each step)*

**B)** Just the conversation, and calculate the rest from it at the end?

**C)** Separate fields for each piece of data: reply, ai_calls, input_tokens, output_tokens, etc.?

**D)** Other (please describe)

**Why I recommend A:** LangGraph works with TypedDict state. Keeping the conversation as a list lets us append to it easily, and tracking the counters in state means each step updates them once and the final result just reads them.

[Answer]: A – Recommended: Maintain the conversation as a list of Content objects, along with counters and accumulators for AI calls, tokens, steps and tool results.A

---

## Question 4: When the agent hits the 4-call limit
If the model hasn't given a text answer after 4 AI calls (it only kept asking for tools), the agent should return:

**A)** An empty reply ("") and all the steps that happened, so the handler's fallback message shows? *(Recommended: handler.py already has FINANCE_TEAM_REPLY for when reply is empty)*

**B)** A specific message like "I couldn't complete this request. Please contact Finance."?

**C)** The last tool result as the reply?

**D)** Other (please describe)

**Why I recommend A:** `handler.py` line 90 already substitutes FINANCE_TEAM_REPLY when the reply is empty, so returning "" keeps the logic in one place.

[Answer]: A – Recommended: Return an empty reply ("") with all completed steps after 4 AI calls, even if no text answer is generated. The existing handler.py handles the fallback message.A

---

## Question 5: Tool call error handling
If a tool call fails (for example the MCP server returns an error), the agent should:

**A)** Pass the error back to the model in the tool reply, and let the model respond or try again? *(Recommended: gives the model a chance to explain or choose another tool)*

**B)** Stop immediately and return an error step?

**C)** Skip the failed tool and continue with others?

**D)** Other (please describe)

**Why I recommend A:** `model_tools.tool_reply()` already handles both results and exceptions, turning them into a function response Gemini can read. The model might explain why it failed or try a different approach.

[Answer]: A – Recommended: Pass tool errors back to the model through tool_reply() so it can understand the failure and decide how to respond.A

---

## Question 6: Stopping condition in the routing edge
The edge should send the work back to the model when:

**A)** The model asked for tools AND ai_calls is less than MAX_AI_CALLS? *(Recommended: enforces the limit and ends when the model gives a text answer)*

**B)** Only when the model asked for tools, without checking the limit (the limit is checked in the model step instead)?

**C)** When ai_calls is less than MAX_AI_CALLS, regardless of whether the model asked for tools?

**D)** Other (please describe)

**Why I recommend A:** This checks both conditions in the edge, which is where LangGraph routing decisions happen. The model step runs once, the edge decides where to go next.

[Answer]: D – Other: The model step should increment the AI-call counter. The routing edge immediately after it checks whether tools were requested and fewer than 4 AI calls have been made. If both conditions are true, route to the tool step; otherwise, stop. After the tool step, always return to the model. A
The model step should increment the AI-call counter. Immediately after the model step, the routing edge checks whether tools were requested and fewer than 4 AI calls have been made. If both conditions are true, route to the tool step; otherwise, end the workflow. After the tool step, always return to the model.

---

## Assumptions

I'm assuming:
- The staff ID pattern is case-insensitive (E012 and e012 both match) based on the test cases
- The guard only checks the message text, not the conversation history (since `handler.py` calls `guard.refusal_for(text, asker_id)` with just the current message)
- When the guard finds multiple staff IDs in one message, it's enough to refuse once (not list them all)
- The agent returns all the data handler.py expects: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results
- The routing edge returns the name of the next node ("model" or "tools") or the special value END to stop

Please fill in `[Answer]:` under each question with A, B, C, or D (or describe your own choice).
