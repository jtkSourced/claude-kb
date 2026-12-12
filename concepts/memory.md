# Memory

The model remembers nothing between requests. Everything that looks like memory is text put back into its context. There are four layers.

## 1. The conversation (short-term)
- The API is stateless: you resend the full history every request.
- Limited by the context window. Compaction (summarizing older turns) and context editing (clearing old tool results) keep long sessions inside it.

## 2. Claude Code: CLAUDE.md files (instructions you write)
All discovered files are concatenated (not overridden), broadest first:
- Managed policy (Linux: `/etc/claude-code/CLAUDE.md`), then user `~/.claude/CLAUDE.md`, then project `./CLAUDE.md` or `./.claude/CLAUDE.md`, then `./CLAUDE.local.md` (add to `.gitignore`).
- `CLAUDE.md` in the working directory and its parents loads at launch. Subdirectory ones load on demand, once Claude touches a file there.
- Imports: `@path/to/file` (relative to the importing file, max 4 hops; not expanded inside code blocks). Imports don't reduce context cost.
- `AGENTS.md` is read as project instructions only when no `CLAUDE.md` exists; a `CLAUDE.md` containing `@AGENTS.md` shares one file.
- HTML block comments are stripped. Exclude files with `claudeMdExcludes`.
- Delivered as a user message, not the system prompt: guidance, not enforced config. Use hooks for must-run behavior. Aim for under 200 lines per file.
- `.claude/rules/*.md`: one topic per file. Without `paths:` frontmatter they load at launch; with `paths:` (globs) they load when a matching file is touched. User-level rules in `~/.claude/rules/`.
- Survives `/compact`: project-root `CLAUDE.md` is re-read from disk. Instructions given only in conversation are lost, so put lasting ones in a file.
- Useful: `/memory` (lists files, opens them, toggles auto memory), `/context all` (shows loaded memory), `/doctor prompt-audit`.

## 3. Claude Code: auto memory (notes Claude writes)
- On by default in local sessions. Stored in `~/.claude/projects/<project>/memory/` (project key from the git repo, so worktrees share it). Machine-local.
- `MEMORY.md` is a one-line-per-memory index; topic files (for example `user_role.md`, `feedback_testing.md`) hold the content. Four types in frontmatter: user, feedback, project, reference.
- At session start the first 200 lines or 25 KB of `MEMORY.md` load. Topic files are read on demand.
- Control: `/memory` toggle, `"autoMemoryEnabled": false` in settings, or `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`. Relocate with `autoMemoryDirectory`. Subagents can keep their own memory.
- Not documented: a `#` quick-add shortcut. Ask in plain language ("remember that ...").

## 4. Claude API: the memory tool
- Declare `{"type": "memory_20250818", "name": "memory"}` (the name must be `memory`; no schema). No beta header for the tool itself. Stable on Claude 4+ models; Claude API, Bedrock, Google Cloud, Foundry; ZDR eligible.
- Client-side: Claude emits `tool_use`, your code performs the operation and returns a `tool_result` (`is_error: true` on failure). All paths live under `/memories`, which Claude checks before starting work. You decide the real storage (disk, database).
- Commands:
  - `view` (`path`, optional `view_range`; directories list 2 levels deep)
  - `create` (`path`, `file_text`)
  - `str_replace` (`path`, `old_str`, optional `new_str`)
  - `insert` (`path`, `insert_line`, `insert_text`; 0 = top)
  - `delete` (`path`; recursive; reject deleting the root)
  - `rename` (`old_path`, `new_path`; don't overwrite; reject renaming the root)
- Security (the main risk is path traversal): require every path to start with `/memories`, resolve to a canonical path and confirm it stays inside the root, reject `../`, `..\` and URL-encoded forms such as `%2e%2e%2f` (attack example: `/memories/../../secrets.env`). Python: `pathlib.Path.resolve()` plus `relative_to()`. Also avoid storing sensitive data, cap file sizes and view output, and expire stale files.
- SDK helpers: Python `BetaLocalFilesystemMemoryTool` via `client.beta.messages.tool_runner` (or subclass `BetaAbstractMemoryTool`); TypeScript `BetaLocalFilesystemMemoryTool` and `betaMemoryTool`; C# subclass `BetaAbstractMemoryTool`; Java `BetaMemoryToolHandler`; Go and Ruby loop manually; PHP wraps a closure in `BetaRunnableTool`.

## Related context management (API)
- Context editing (beta header `context-management-2025-06-27`): `context_management.edits` with `clear_tool_uses_20250919` (default trigger 100,000 input tokens, keeps 3) and `clear_thinking_20251015`. Applied edits are reported in `context_management.applied_edits`.
- Pairing with memory is documented: near the clearing threshold Claude is warned to save important information to memory first.
- Compaction (server-side summarization): beta header `compact-2026-09-04` for on-demand compaction per the docs page read; my earlier skill reference said `compact-2026-01-12`. The headers conflict, so check the docs page before using either. Threshold compaction header not confirmed.
- Rule of thumb: compaction summarizes, context editing clears, memory preserves what must survive both.

## Design notes
- Memory goes stale: a note records what was true when written. Verify before acting on it.
- Never store secrets; everything saved is loaded into prompts.
- Anything that can write to memory can influence future behavior (prompt-injection risk).
- Edits near the front of the prompt invalidate the cache after that point.
- Provider-neutral memory (database or vector store, retrieve and insert into the prompt) is what carries across LLMs.

## Provider differences
- Claude: the layers above. Others: not yet checked.

## Open questions
- Compaction beta header discrepancy (above).
- `compact_20260112` reference in the context-editing page could not be reconciled.

Related: [agent loop](agent-loop.md), [prompt caching](prompt-caching.md), [invoking scripts and MCP](invoking-scripts-and-mcp.md)
Sources: code.claude.com/docs/en/memory, context-window; platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool, build-with-claude/context-editing, compaction
Checked: 2026-12-12
