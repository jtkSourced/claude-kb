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
