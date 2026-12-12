# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1 : Architecture: I created an inner function using @retry to manage Gemini API calls and retries. The outer function handles the overall execution time and raises GeminiAPIError if all retry attempts fail.

2. Module 2: I implemented RAG over the finance handbook. split_into_rules() extracts exactly 12 rules, search() retrieves the five most relevant passages using cosine distance, and found_rule_ids() uses plain Python to ensure that only rule IDs returned by the search can appear as citations. I tested this using FIN-099, a made-up rule, and verified that it produces no citation.

3.

4. Module 1 : On failure/limits: I used Tenacity to automatically retry failed API calls up to 3 times, with exponential backoff (1s and 2s waits). If all attempts fail, GeminiAPIError is raised, which handler.py converts into a friendly message.

5. Module 1 : Data to model: Gemini receives only the user's current message and the system instruction. Employee IDs, names and conversation history are not passed to the model in this module.

6. Module 2: The handbook search uses vector embeddings and cosine distance through ChromaDB to perform semantic search. It retrieves the TOP_K = 5 closest passages, calculating similarity as 1 - cosine_distance, clamped between 0 and 1. It also uses a Python set in found_rule_ids() to efficiently check whether a rule ID was actually returned by the search, while preserving first-mention order.

7. Module 1 : Cost and speed: I tracked token usage directly from Gemini's response: 44 input tokens and 38 output tokens, making 82 tokens in total. I also measured the overall execution time which lies between 1-2 seconds, including API calls and retry delays.

8. Module 1 : I implemented call_gemini() by following the G.U.I.D.E. workflow. I completed 6 requirement-verification questions, documented 5 functional requirements and 2 guardrails, planned changes across 1 file and 7 steps, ran 6 unit tests, CLI and 7 integration checks, documented decisions in audit.md, and committed the work after checking for exposed API keys.
Module 2: I implemented three functions for RAG: regex-based handbook parsing, semantic vector search using ChromaDB, and citation validation using plain Python. I followed the G.U.I.D.E. workflow, starting with requirements verification and execution planning, followed by implementation, automated testing, end-to-end verification and Git commit.
