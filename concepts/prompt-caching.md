# Prompt caching

Caching lets the API reuse the processed prefix of a prompt across requests, so repeated input is cheaper and faster. The whole game is keeping the prefix byte-identical.

## How it works
- Prefix match: any change anywhere in the prefix invalidates everything after it.
- Render order is `tools`, then `system`, then `messages`.
- Max 4 explicit `cache_control` breakpoints per request. Top-level auto-caching (`cache_control: {type: "ephemeral"}` on the request) is the simplest option.
- There is a minimum cacheable prefix, which depends on the model (roughly 512 to 4096 tokens). Shorter prefixes silently don't cache.
- Cache entries expire after a short idle time, so steady traffic keeps them warm.
- Caches are per model. Switching models forfeits the cache.

## Best practices
1. **Stable content first, volatile content last.** Put the system prompt, tool definitions and reference docs at the front. Put timestamps, request IDs and the changing user question after the last breakpoint.
2. **Never edit earlier turns.** Append only. Rewriting, trimming or reordering history breaks the prefix from that point on.
3. **Keep the tool list fixed and deterministic.** Adding, removing or reordering tools invalidates the cache. Sort anything generated (for example JSON keys).
4. **Don't change the model, effort, or system prompt mid-conversation.** To give new instructions, append a mid-conversation system message instead of editing the top-level `system` (supported on current models).
5. **Reuse one model for related work** rather than a cascade of models, since each model has its own cache.
6. **Verify it is working.** Check `usage.cache_read_input_tokens` on repeated requests. If it stays at zero, something is silently invalidating the prefix (a `datetime.now()` in the system prompt, unsorted JSON, a varying tool set).
7. **Pre-warm** large shared prefixes when many requests will follow.

## In Claude Code
- Long sessions are mostly cache reads (my logs: 18M read vs 109K output), so a healthy cache is why long sessions stay affordable.
- Start a fresh session for unrelated work. Long idle gaps let the cache expire, and the next turn pays to rewrite it.
- Avoid changing models or toggling settings mid-session, since that can invalidate the cache.
- Keep `CLAUDE.md` stable. It sits in the prefix.

## Provider differences
- Claude: explicit breakpoints or auto-caching, separate read and write counts in `usage`.
- Others: not yet checked. Other providers cache differently (some automatically, with different minimums, expiry and discounts). Add them here when covered.

## Open questions
- Cache lifetime options and exact pricing multipliers: check current docs before relying on specific numbers.

Related: [token usage and limits](token-usage-and-limits.md)
Checked: 2026-12-12
