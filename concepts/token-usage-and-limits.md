# Token usage and limits

How to measure the tokens you use with Claude, and why your remaining plan capacity can only be read from Anthropic's side.

## Token types (each API response has a `usage` block)
- `input_tokens`: fresh, uncached input.
- `output_tokens`: what the model generated (including thinking).
- `cache_read_input_tokens`: input served from the prompt cache. Billed at a much lower rate and weighs far less against limits.
- `cache_creation_input_tokens`: input written to the cache on this call.

In long agent sessions most volume is cache reads, because the same prefix is re-sent every turn. Example from my own logs: 18M cache-read tokens against 109K output over 89 calls.

## Where usage data lives
| Source | What it shows | How |
|---|---|---|
| Local transcripts | Per-call tokens for Claude Code on this machine only | `~/.claude/projects/<dir>/*.jsonl`, one JSON record per line; read with `snippets/claude_usage.py` |
| `/usage` in Claude Code | Subscription session and weekly limits and reset times (server-side) | Type it in Claude Code |
| claude.ai Settings, Usage | Same subscription limits, in the browser | Web |
| API Console (Usage, Cost, Limits) | API spend, rate limits, spend caps | Needs a Console account |
| `anthropic-ratelimit-*` response headers | Remaining requests and tokens per request, for API calls | Read from API responses |
| Usage and Cost Analytics API | Organization usage and cost programmatically | Needs an admin credential |

## Key points
- Remaining plan capacity is enforced server-side. Nothing local can tell you the exact figure; `/usage` is the source of truth.
- Local totals miss claude.ai chat, other machines, and API calls made outside Claude Code.
- Plans do not count raw tokens one-for-one, so a local token count is a yardstick, not your limit.
- Transcripts include full conversation and tool output, so treat them as private and never commit them.

## Calibrating a personal budget
1. Run `/usage` and note the session or weekly percentage.
2. Run `python3 -I snippets/claude_usage.py` and note the counted tokens (input + output + cache writes) for the matching window (5h or 7d).
3. Repeat at a few points. Counted tokens divided by percent used approximates a budget for that window.
4. Pass it as `--budget-5h` or `--budget-7d` to get percent used and tokens left.

The ratio is rough: it varies with model mix and how the plan weighs each token type.

## Provider differences
- Claude: prompt caching reports separate read and write counts, as above.
- Others: not yet checked. Add OpenAI, Gemini and local-model usage fields here when covered, since field names and cache accounting differ.

## Open questions
- Exact weighting of each token type and model against subscription limits (not published as a formula that I've confirmed).

Related: [usage script](../snippets/claude_usage.py)
Checked: 2026-12-12
