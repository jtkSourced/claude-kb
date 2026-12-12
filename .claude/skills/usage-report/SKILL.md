---
description: Summarize local Claude Code token usage using snippets/claude_usage.py. Use when asked about token usage or how much has been used.
allowed-tools: Bash(python3 -I snippets/claude_usage.py *)
---

Here is the current local usage output:

!`python3 -I snippets/claude_usage.py $ARGUMENTS`

Summarize it in three short bullets: usage in the last 5 hours, usage in the last 7 days, and which model used the most. If a budget percentage is shown, state it. End with one line reminding that plan capacity left comes from `/usage`, not from this report.
