# API vs subscription

The Claude API and a claude.ai subscription are separate accounts with separate billing. Code that calls the API needs its own credentials and credit.

## The difference
| | Subscription (claude.ai, Claude Code login) | API (Console) |
|---|---|---|
| Account | claude.ai plan (Pro, Max, Team, ...) | Console at platform.claude.com |
| Billing | Flat plan with usage limits | Pay per token from prepaid credit |
| Used by | claude.ai chat, Claude Code via `/login` | Your own scripts and apps using the SDK |
| Check usage | `/usage` in Claude Code | Console Usage, Cost and Limits pages |

API usage is never charged to a claude.ai plan.

## Why use the API
Subscription = Claude as a product. API = building your own software on Claude. For agents and multi-LLM systems you need the API.

**API strengths**
- Your own code calls the model; the subscription only covers claude.ai and Claude Code.
- Full control: model per call, thinking effort, your own tools, system prompt, cache breakpoints, exact token counts per request.
- Can be one model among several in a multi-LLM system (a chat subscription can't).
- Automation: scripts, scheduled jobs and servers run without you at the keyboard.
- Batch processing at half price, higher rate limits, parallel requests.
- Features beyond the chat apps: structured outputs, programmatic tool use, server-side tools (web search, code execution), Managed Agents.
- Exact accounting in tokens and dollars, with spend caps you set.

**Subscription strengths**
- Often much cheaper for heavy interactive use (flat price vs per-token).
- Zero setup, polished chat and Claude Code.
- No surprise bills: you hit a limit rather than running up a charge.

**Practical split:** keep the subscription for daily use and Claude Code; use the API for agent experiments. Small experiments cost cents; the iteration cap in `snippets/agent_loop.py` keeps a runaway loop bounded.

## Subscription-only options
Building with only a subscription is possible, but only through Claude Code. Your own code can't call the model with a subscription login.

**Covered**
- Interactive Claude Code: write and run agent code, orchestrate sub-agents, use hooks, skills, MCP servers and scheduled tasks.
- Headless Claude Code (`claude -p`) in scripts, authenticated by the stored `/login` credential. For unattended runs, `claude setup-token` makes a long-lived token for `CLAUDE_CODE_OAUTH_TOKEN` (needs a Pro, Max, Ultra, Team or Enterprise plan).
  - `--bare` mode ignores the subscription and needs `ANTHROPIC_API_KEY`.
  - An `ANTHROPIC_API_KEY` in the environment overrides the subscription (in `-p` mode it is always used when present).
  - The login expires eventually; `claude -p` warns on stderr within 10 days of expiry.

**Not covered**
- Your own programs using the `anthropic` SDK (such as `snippets/agent_loop.py`): these need the API.
- Being one model inside a multi-LLM system.
- Third-party products: the Agent SDK docs say Anthropic does not allow third-party developers to offer claude.ai login or rate limits in their products (unless previously approved) and direct them to API-key auth.

**Unconfirmed (checked 2026-12-12)**
- Whether `claude -p` usage counts against subscription limits: the pages read don't say. Check `/usage` after a run.
- Whether a personal claude.ai login works with the Agent SDK: still not stated. The SDK quickstart documents only API-key auth (`ANTHROPIC_API_KEY` from the Console) plus Bedrock, Claude Platform on AWS, Google Cloud and Foundry credentials, and its prerequisite is just "an Anthropic account". Treat it as needing an API key. The docs also say Anthropic doesn't allow third-party developers to offer claude.ai login or rate limits in products built on the SDK, and never address personal scripts, so don't rely on subscription login there.

## Claude Agent SDK
- Separate from the `anthropic` SDK: it is Claude Code packaged as a library (built-in file, shell and search tools, the full loop, hooks, subagents, sessions). You call `query(prompt, options)` and it drives the loop.
- Install: `pip install claude-agent-sdk` (a venv or `uv add claude-agent-sdk`).
- Auth: set `ANTHROPIC_API_KEY` in the process environment; it does not load `.env` files. Cloud routes are selected with `CLAUDE_CODE_USE_BEDROCK=1`, `CLAUDE_CODE_USE_VERTEX=1`, `CLAUDE_CODE_USE_FOUNDRY=1`, or `CLAUDE_CODE_USE_ANTHROPIC_AWS=1` plus that cloud's credentials.
- Minimal shape: `async for message in query(prompt=..., options=ClaudeAgentOptions(allowed_tools=[...], permission_mode=...))`, handling `AssistantMessage` and `ResultMessage`.
- Use it when you want a ready-made coding or filesystem agent; use the plain `anthropic` SDK (as in `agent_loop.py`) when you want to own the loop, which is the better fit for provider-neutral work.

Sources: https://code.claude.com/docs/en/authentication, https://code.claude.com/docs/en/headless, https://code.claude.com/docs/en/agent-sdk/overview, https://code.claude.com/docs/en/agent-sdk/quickstart

## Credentials for the API
- **`ant auth login` (preferred on your own machine):** browser sign-in to a Console account. No key to leak. The SDK finds it automatically. It expires after some weeks, so sign in again when it does. Adds no credits.
- **`ANTHROPIC_API_KEY`:** a secret key created in the Console. Works anywhere, but anyone holding it can spend your money. Never commit or paste it.
- Check state with `ant auth status` (read the `Credentials` block). `ant models list` is free and confirms the credential is accepted. It does not prove there is credit.
- An exported `ANTHROPIC_API_KEY` overrides the `ant` sign-in in that shell.
- Claude Code's own login is separate. If Claude Code warns its login is expiring, run `/login`, or it can fall back to the API sign-in and bill that organization.

## Setup on Linux (what I did)
1. Install `ant`: the release download from the CLI quickstart (needs `sudo` to place it in `/usr/local/bin`).
2. `pip install anthropic`.
3. `ant auth login`, approve in the browser, paste nothing into chat.
4. Verify with `ant auth status` and `ant models list`.

## Credits
- A new Console organization has no credit. A call then fails with:
  `400 invalid_request_error: Your credit balance is too low to access the Anthropic API`
  The sign-in is fine in that case. Do not sign in again or swap to a key; add credit instead.
- Add credit in the Console under Plans & Billing.
- Some plans (Max, Team; not Pro) include monthly API credits, claimed at claude.ai under Settings, Billing. A plan links to only one Console organization, and only support can change it. New subscribers can claim after about 7 days. Credits don't roll over and don't pay for Claude Code. Rules can change; check current docs.

## Open questions
- Whether this account can claim included API credits (depends on plan).

Related: [token usage and limits](token-usage-and-limits.md), [agent loop](agent-loop.md)
Checked: 2026-12-12
