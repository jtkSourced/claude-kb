# Tasks: background work and scheduling

"Tasks" in Claude Code means three things: work running in the background, a built-in to-do list, and scheduled runs.

## 1. Background tasks
**Background Bash**
- Set `run_in_background: true` on a Bash call and Claude keeps working. A foreground command that hits its timeout moves to the background instead of being killed (not if it starts with `sleep`). Default timeout 2 minutes, ceiling 10 (`BASH_DEFAULT_TIMEOUT_MS`, `BASH_MAX_TIMEOUT_MS`).
- Unattended sessions (`-p`, Agent SDK, CI, cloud) cap background commands at 30 minutes by default, 2 hours max (10 minutes for `-p` with a text prompt). Needs v2.1.285+.
- Output over about 30,000 characters goes to a file with a 2,000-character preview; a command whose output passes 5 GB is killed.
- Disable with `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` or `--bare`.
- `/resume` or `--continue` does not restart background commands; ask Claude to start them again.

**Background subagents** (the research agents used to verify notes in this repo)
- Custom subagents that Claude spawns from the main conversation start in the background by default. `CLAUDE_CODE_FORK_SUBAGENT=0` makes Claude wait. Launch by description match, by naming one in the prompt, by `@agent-<name>`, or `claude --agent <name>`. Frontmatter `background` or Ctrl+B also background one.
- The result arrives as a completion notification in a later turn, marked as an automated event, not a user message.
- Continue a finished subagent with `SendMessage` using its ID or name; it keeps its history. One you stopped with `x` in `/tasks` does not auto-resume.
- `/tasks` lists them (Enter opens the transcript, `x` stops one). The `TaskStop` tool stops one by ID.
- Limits: at least 20 concurrent (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`), nesting depth 3 (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`).
- Transcripts: `~/.claude/projects/<project>/<sessionId>/subagents/agent-<id>.jsonl`, deleted after `cleanupPeriodDays` (default 30). This is why old usage vanished from the [usage script](../snippets/claude_usage.py)'s totals.

**Headless:** `claude -p` waits for background commands, subagents and pending wakeups, up to 10 minutes (`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`; `0` = no cap). `--max-budget-usd` stops remaining background work.

## 2. Built-in task list
- Tools `TaskCreate`, `TaskGet`, `TaskList`, `TaskUpdate` track a to-do list during a session; `TodoWrite` is the older checklist, off by default where the Task tools exist (`CLAUDE_CODE_ENABLE_TASKS=0` brings it back).
- Hooks fire on it: `TaskCreated` and `TaskCompleted` (no matchers; exit 2 blocks the create or the completion, for example "tests must pass first"). Input: `task_id`, `task_subject`, `task_description`, `agent_id`, plus deprecated `teammate_name` and `team_name`.
- Subagent hooks: `SubagentStart` (matcher = agent type; adds context, cannot block) and `SubagentStop` (exit 2 blocks stopping; `last_assistant_message` has the final text).

## 3. Scheduled tasks
| Option | Where it runs | Lifetime |
|---|---|---|
| `/loop` | Inside this session | Session-scoped; expires after 30 days |
| Cron tools (`CronCreate`, `CronList`, `CronDelete`) | Inside this session | Session-scoped; max 50 per session |
| `/schedule` (cloud routines) | Anthropic cloud | Persistent, laptop can be closed |
| GitHub Actions | GitHub | Persistent |
| cron + `claude -p` | Your machine | Persistent (you wire it) |

**`/loop`**: `/loop 5m check the deploy` (fixed), `/loop check the deploy` (self-paced: Claude picks 1 minute to 1 hour between runs and ends it with `ScheduleWakeup` `stop: true`), `/loop` (maintenance prompt or `.claude/loop.md`), `/loop 20m /review-pr 1234` (a skill as the prompt). Units `s m h d`. Stop self-paced with Esc or Ctrl+C; stop fixed-interval by asking Claude to cancel it.
**Cron tools**: 5-field cron, local time, no `L`, `W`, `?` or name aliases. They fire only while Claude Code is running and idle; exiting stops them and missed fires are not caught up. Recurring tasks can start up to half the gap late (max 30 minutes). Off with `CLAUDE_CODE_DISABLE_CRON=1`.
**`/schedule` (cloud scheduled tasks, research preview; alias `/routines`)**:
- Triggers: schedule (presets, custom cron read as UTC, or one-time), API (HTTP POST to a `/fire` endpoint with a bearer token), or GitHub events. Minimum interval 1 hour. The API trigger needs the web UI (claude.ai/code/routines).
- Each run is a fresh clone of the repo's default branch in Anthropic's cloud; pushes go to `claude/`-prefixed branches. No local files and no local MCP servers.
- Runs as you, on your claude.ai subscription login (a Console API key is not supported), in auto permission mode. It draws down subscription usage like a normal session, with hourly caps (for example 100 scheduled runs per account). Tasks are not shared with teammates.
- Because it runs with your identity and permissions, scope the prompt and repo tightly.

**GitHub Actions**: `on: schedule` plus `anthropics/claude-code-action@v1` with a `prompt`; auth by `ANTHROPIC_API_KEY` or `claude_code_oauth_token` (`claude setup-token`). Public repos pause schedules after 60 days of inactivity. Limit cost with `--max-turns`.
**cron + `claude -p`**: use `--bare`, `--allowedTools` or `--permission-mode`, and `--permission-prompts none` for unattended runs (note `--bare` needs an API key). The docs give no crontab example. Without `--bare`, `-p` runs project hooks and MCP servers without a trust prompt.

## API-level "task" meanings
- Task budgets (beta): a token ceiling for an agent loop so it paces itself; advisory, unlike `max_tokens`.
- Managed Agents scheduled deployments: Anthropic starts sessions on a cron with no client-side scheduler.

## Open questions (checked, not documented as of 2026-12-12)
- Parameter schemas for `TaskStop`, `TaskCreate`/`TaskGet`/`TaskList`/`TaskUpdate`; a `/todos` command.
- `ScheduleWakeup` parameters other than `stop`.
- What happens to running background commands and subagents when an interactive session ends.
- A durable option for `CronCreate` (only session-scoped is documented).
- A `run_in_background` parameter on the Agent tool.

Related: [invoking scripts and MCP](invoking-scripts-and-mcp.md), [memory](memory.md), [token usage and limits](token-usage-and-limits.md)
Sources (code.claude.com/docs/en/): tools-reference, sub-agents, scheduled-tasks, routines, hooks, headless, github-actions
Checked: 2026-12-12
