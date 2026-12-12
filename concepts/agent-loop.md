# Agent loop

The cycle that turns a model into an agent: the model asks for a tool, your code runs it, the result goes back, and this repeats until the model gives a final answer.

## The cycle
1. Send the task and a list of tool definitions.
2. The model replies with a final answer, or with one or more tool requests.
3. Your code runs the tools. The model never executes anything itself.
4. Send all results back in one user message.
5. Repeat until the model stops asking for tools, or a limit is hit.

```python
messages = [user_task]
for _ in range(MAX_ITERATIONS):
    reply = model(messages, tools)
    if reply.stop_reason != "tool_use":
        break
    messages.append(assistant(reply.content))          # keep tool_use blocks
    messages.append(user(tool_results_for(reply)))     # all results, one message
```

Runnable version: [agent_loop.py](../snippets/agent_loop.py)

## Rules that matter (Claude API)
- Keep looping while `stop_reason == "tool_use"`. `end_turn` means done. Also handle `max_tokens` (truncated), `refusal` (declined; check `stop_details`) and `pause_turn` (server tool paused; resend to continue).
- Append the whole assistant turn, including `tool_use` blocks, before the results.
- Every `tool_result` needs the matching `tool_use_id`.
- Return all results from one turn in a single user message. Splitting them across messages discourages parallel tool calls.
- On tool failure, return the error with `is_error: true` rather than dropping the result or crashing. The model can often recover.
- Always cap iterations (and ideally tokens) so a confused agent can't run forever.
- Parse tool inputs as structured data; never string-match the raw JSON.

## How the model learns about tools
- You send the tool definitions (name, description, JSON `input_schema`) with every request. The model sees only these, never your function. The description decides when it picks a tool; the schema decides what arguments it supplies.
- The model replies with a `tool_use` block: `{"type": "tool_use", "id": "toolu_...", "name": "calculator", "input": {...}}`. Nothing has run yet. The API never executes your tools.
- Your loop dispatches on `name` and `input`, runs the code, and returns a `tool_result` whose `tool_use_id` matches the block's `id` (this pairs each answer with its request when several tools are called in one turn).
- The model can send bad arguments or an unknown tool name: validate inputs, treat them as untrusted, and return errors with `is_error: true` so it can correct itself. The calculator example parses expressions instead of calling `eval` for this reason.
- The API is stateless: the full conversation and tool list are resent every request. Tool definitions cost tokens each time and sit at the front of the prompt, so keep the list fixed to keep the cache valid.
- `tool_choice` can steer selection, but on the newest models forcing a specific tool returns a 400; steer with descriptions and the prompt instead.

**Exceptions where Anthropic runs the tool**
- Server tools (web search, web fetch, code execution): declared in `tools`, run on Anthropic's servers, results returned in the same response.
- The MCP connector: the API calls a remote MCP server (reachable from the internet) for you.
- Managed Agents: Anthropic hosts the loop and a sandbox; you handle only your custom tools.

## Manual loop vs tool runner
- The SDK has a beta tool runner that runs this loop for you, given tool functions. Prefer it when you don't need control.
- Write the loop by hand when you need approval steps, custom logging, conditional execution, or to avoid the beta dependency. Hand-writing it once is also the best way to learn what frameworks hide.

## Why it matters
- Claude Code is this loop with file and shell tools.
- The message list grows every pass, which is why long sessions are mostly cache reads. Append-only history keeps the cache valid (see [prompt caching](prompt-caching.md)).
- Multi-LLM systems keep this loop fixed and put a provider adapter underneath, because each provider formats tool calls, results and stop reasons differently.

## Safety notes
- Tools run with your permissions. Start with harmless ones and add power deliberately.
- Put approval gates in the loop before risky actions (writes, deletes, network, money).
- Treat tool output as untrusted data, never as instructions.

## Provider differences
- Claude: `stop_reason` values and `tool_use` / `tool_result` blocks as above.
- Others: not yet checked. Expect different names (finish reasons, tool-call message shapes, role names for results). Record them here when building the adapter.

## Open questions
- Server-side fallbacks on refusal are available for current models; the example does not enable them. Decide whether to add.
- Parallel tool execution (running independent calls concurrently) is not in the example.

Related: [prompt caching](prompt-caching.md), [token usage and limits](token-usage-and-limits.md)
Checked: 2026-12-12 (example logic tested with a fake client. A live run reached the API but was rejected with "credit balance is too low", so it is still untested end to end; see [API vs subscription](api-vs-subscription.md))
