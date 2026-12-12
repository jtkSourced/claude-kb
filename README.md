# Knowledge Base: Claude & Multi-LLM Agentic Systems

Goal: learn to use Claude and build agents that operate across different LLMs.

## Learning path
1. Single API call (messages, system prompts, streaming, stop reasons)
2. Tool use and the hand-written agent loop
3. Provider-neutral interface with one adapter per LLM
4. Orchestration: routing, fallbacks, sub-agents
5. Evals: knowing whether a change helped

## Index
### Concepts
- [Token usage and limits](concepts/token-usage-and-limits.md): token types, where usage data lives, calibrating a budget
- [API vs subscription](concepts/api-vs-subscription.md): separate accounts and billing, `ant auth login` vs API key, the low-credit error
- [Invoking scripts and MCP](concepts/invoking-scripts-and-mcp.md): shell mode, skills, hooks, headless, `claude mcp add`, scopes, permissions
- [Memory](concepts/memory.md): conversation, CLAUDE.md, auto memory, the API memory tool, compaction
- [Tasks](concepts/tasks.md): background commands and subagents, built-in task list, `/loop`, cron, `/schedule`, CI
- [Agent loop](concepts/agent-loop.md): the tool-use cycle, rules, manual loop vs tool runner
- [Prompt caching](concepts/prompt-caching.md): keeping the prefix stable, what breaks the cache, verifying hits

### Patterns
_(none yet)_

### Snippets
- [agent_loop.py](snippets/agent_loop.py): minimal hand-written agent loop with a calculator and clock tool
- [claude_usage.py](snippets/claude_usage.py): local token totals by window and model, optional budget %

### Projects
_(none yet)_

### Journal
_(none yet)_
