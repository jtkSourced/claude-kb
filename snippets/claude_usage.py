#!/usr/bin/env python3
"""Summarize local Claude Code token usage from ~/.claude/projects transcripts.

Usage:
  python3 -I claude_usage.py                       # totals by window and model
  python3 -I claude_usage.py --budget-5h 2000000   # % of a budget you choose
  python3 -I claude_usage.py --budget-7d 20000000

Limits: only counts Claude Code on this machine. Your plan's real remaining
capacity is server-side; run /usage in Claude Code for that. Budgets here are
your own yardstick (counted as input + output + cache-write tokens; cache reads
are excluded because they weigh far less against limits).
"""
import argparse, collections, datetime as dt, glob, json, os

def load(root):
    seen, rows = set(), []
    for f in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
        with open(f, errors="ignore") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                m = d.get("message")
                if not isinstance(m, dict) or "usage" not in m:
                    continue
                key = (m.get("id"), d.get("requestId"))
                if key[0] and key in seen:
                    continue
                seen.add(key)
                try:
                    ts = dt.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00"))
                except (KeyError, ValueError):
                    continue
                u = m["usage"]
                rows.append((ts, m.get("model", "?"),
                             u.get("input_tokens", 0), u.get("output_tokens", 0),
                             u.get("cache_read_input_tokens", 0),
                             u.get("cache_creation_input_tokens", 0)))
    return rows

def summarize(rows, since):
    t = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for ts, model, i, o, cr, cw in rows:
        if ts >= since and model != "<synthetic>":
            r = t[model]
            r[0] += i; r[1] += o; r[2] += cr; r[3] += cw; r[4] += 1
    return t

def report(name, rows, since, budget):
    t = summarize(rows, since)
    print(f"\n== {name} (since {since:%Y-%m-%d %H:%M} UTC) ==")
    if not t:
        print("  no usage")
        return
    print(f"  {'model':22}{'input':>9}{'output':>10}{'cache_rd':>12}{'cache_wr':>10}{'calls':>7}")
    tot = [0] * 5
    for model, r in sorted(t.items()):
        print(f"  {model:22}{r[0]:>9,}{r[1]:>10,}{r[2]:>12,}{r[3]:>10,}{r[4]:>7}")
        tot = [a + b for a, b in zip(tot, r)]
    counted = tot[0] + tot[1] + tot[3]
    print(f"  counted tokens (in+out+cache_wr): {counted:,}")
    if budget:
        pct = 100 * counted / budget
        print(f"  vs your budget {budget:,}: {pct:.1f}% used, {max(budget - counted, 0):,} left")

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", default=os.path.expanduser("~/.claude/projects"))
    p.add_argument("--budget-5h", type=int)
    p.add_argument("--budget-7d", type=int)
    a = p.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    rows = load(a.root)
    report("last 5 hours", rows, now - dt.timedelta(hours=5), a.budget_5h)
    report("last 7 days", rows, now - dt.timedelta(days=7), a.budget_7d)
    report("all local history", rows, dt.datetime.min.replace(tzinfo=dt.timezone.utc), None)
    print("\nPlan capacity remaining: run /usage in Claude Code (server-side, not available locally).")

if __name__ == "__main__":
    main()
