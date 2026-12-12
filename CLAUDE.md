# Knowledge Base

Personal knowledge base on using Claude and building agentic systems that work across multiple LLMs. Plain markdown, no build step.

## Layout
- `concepts/` – one note per idea (tool use, agent loop, context management, evals, ...)
- `patterns/` – reusable designs (routing, fallbacks, sub-agents, provider adapters, ...)
- `snippets/` – small tested code examples, named `<topic>.<ext>`
- `projects/` – notes and code for things being built
- `journal/` – dated log of what was learned, `YYYY-MM-DD.md`
- `_templates/` – note templates
- `README.md` – index; keep it current

## Conventions
- One idea per note; filename is lowercase-kebab-case (`tool-use-loop.md`).
- Start each note with a one-line summary, then details, then a `Related:` line with relative links.
- Mark claims about specific models, prices, or APIs with the date checked, since they go stale.
- Note provider differences explicitly (Claude vs OpenAI vs Gemini vs local) where they exist.
- Record what was learned and why, not just what to do. Include mistakes and dead ends.
- When adding a note, add it to the `README.md` index.
- Don't put API keys or secrets anywhere in this directory.
