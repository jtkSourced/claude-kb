# Invoking scripts and MCP from Claude Code

Ways to run scripts from the Claude Code CLI, and to connect and call MCP servers. The model only asks; the harness or your shell runs the code.

## Running scripts
| Way | How | Runs it |
|---|---|---|
| Shell mode | Type `! <command>` at the prompt. Output goes into the session and Claude responds to it (`respondToBashCommands: false` adds it to context silently). Ctrl+B backgrounds a long command. | You |
| Bash tool | Ask Claude to run it; gated by permission rules | Claude, with approval |
| Skills / slash commands | `.claude/skills/<name>/SKILL.md` becomes `/name` | Claude, triggered by you |
| Hooks | Shell commands in `settings.json` fired on events | The harness |
| Headless | `claude -p "prompt"` for scripts, CI, cron | You or a scheduler |

### Permission rules for the Bash tool (`settings.json`)
```json
{ "permissions": {
    "allow": ["Bash(npm run *)", "Bash(./scripts/deploy.sh *)"],
    "deny":  ["Bash(git push *)"] } }
```
- Precedence: deny beats ask beats allow.
- The space before `*` matters: `Bash(ls *)` matches `ls` but not `lsof`. `Bash(ls:*)` is an equivalent form.
- Compound commands (`&&`, `||`, `;`, `|`) need every part allowed.
- The docs show no script-specific example; `Bash(./scripts/deploy.sh *)` is the same pattern applied.

### Skills (and legacy commands)
- Location: `.claude/skills/<name>/SKILL.md` (project) or `~/.claude/skills/<name>/SKILL.md` (personal). YAML frontmatter (`description` recommended; also `allowed-tools`, `context: fork`, `disable-model-invocation`, and more), then Markdown instructions. `$ARGUMENTS` receives what you type after the command.
- Three ways to run scripts: inline injection with ``!`cmd` `` (runs before Claude sees the skill; a failing command aborts it, append `|| true` to tolerate), bundled scripts in the skill folder referenced via `${CLAUDE_SKILL_DIR}`, or `context: fork` to run it as a subagent.
- Old `.claude/commands/x.md` files still work; skills are preferred and win on a name clash.

### Hooks
```json
{ "hooks": { "PostToolUse": [ { "matcher": "Write|Edit",
    "hooks": [ { "type": "command",
      "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/format.sh", "timeout": 30 } ] } ] } }
```
- Files: `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json`.
- Events include SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, Stop, SubagentStop, PreCompact, Notification and more.
- Command hooks receive JSON on stdin (session id, `tool_name`, `tool_input`, ...). Exit 0 = success, exit 2 = block (stderr shown), other = non-blocking error.

### Headless (`claude -p`)
- `cat err.txt | claude -p 'explain the root cause'`; stdin capped at 10 MB.
- `--output-format text|json|stream-json`; `json` includes `result`, `session_id`, `total_cost_usd` (a client-side estimate).
- `--allowedTools "Read,Edit,Bash(git commit *)"`, `--permission-mode`, and `--permission-prompts none` (deny instead of waiting) for unattended jobs.
- `--continue` / `--resume <session_id>` continue a session. A prompt starting with `/skill-name` runs a skill.
- `--bare` skips hooks, skills, MCP from `.mcp.json`, memory and CLAUDE.md, and needs `ANTHROPIC_API_KEY` (no subscription login).
- Docs give no cron example; they link GitHub Actions and GitLab CI pages.

## MCP
**Add servers**
- Remote HTTP (recommended): `claude mcp add --transport http <name> <url>` (`--header "Authorization: Bearer <token>"` for auth).
- Local process: `claude mcp add --transport stdio <name> -- <command> [args...]` (`--env KEY=value`; the `--` separates Claude's options from the server command).
- SSE is deprecated. WebSocket only via `claude mcp add-json <name> '<json>'`.
- Manage: `claude mcp list`, `get <name>`, `remove <name>`, `login`/`logout <name>` for OAuth. `/mcp` inside a session shows status.

**Scopes**: `local` (default, private to this project, in `~/.claude.json`), `project` (shared via `.mcp.json` in the repo root; needs one-time approval), `user` (all your projects). On a name clash: local > project > user > plugin > claude.ai connectors.

**`.mcp.json`**
```json
{ "mcpServers": { "shared-server": { "type": "http", "url": "https://example.com/mcp" } } }
```
`${VAR}` and `${VAR:-default}` expand in `command`, `args`, `env`, `url`, `headers`. Never put secrets in a committed file.

**Using it**
- Tools are named `mcp__<server>__<tool>`. Permission rules: `mcp__server` or `mcp__server__*` (all its tools), `mcp__server__tool` (one), `mcp__github__get_*` (glob). Allow globs need a literal `mcp__<server>__` prefix.
- Resources: type `@`, then `@server:protocol://path`. Not expanded in `-p` mode.
- Prompts appear as `/servername:promptname` or `/mcp__server__prompt args`.
- `claude mcp serve` runs Claude Code itself as a stdio MCP server for other clients.

## Tested: a skill run headlessly (2026-12-12)
- Skill: `.claude/skills/usage-report/SKILL.md` injects the output of `snippets/claude_usage.py` with ``!`python3 -I snippets/claude_usage.py $ARGUMENTS` `` and asks for a three-bullet summary.
- Run: `claude -p "/usage-report" --output-format json` worked on the subscription login (no API key; I unset `ANTHROPIC_API_KEY` for the run). One turn, about 5 seconds, `total_cost_usd` reported 0.05 (a client-side estimate).
- This confirms explicit `/skill-name` calls and inline script injection work under `-p`. Auto-selection of a skill from a plain prompt in `-p` mode is still unverified.

## Outside the CLI
- Your own code can use MCP through the Claude API's MCP connector or SDK helpers; that is the API path and needs credit (see [API vs subscription](api-vs-subscription.md)).
- The `ant` CLI is for the Claude API, not for running scripts through Claude Code.

## Open questions
- Cron setup for `claude -p`: not documented; verify before relying on it.
- Exact semantics of the `ask` permission list beyond the precedence rule.

Related: [agent loop](agent-loop.md), [API vs subscription](api-vs-subscription.md)
Sources (code.claude.com/docs/en/): interactive-mode, permissions, skills, hooks, headless, mcp
Checked: 2026-12-12
