#!/usr/bin/env python3
"""A minimal hand-written agent loop on the Claude API.

Setup:   pip install anthropic
Auth:    `ant auth login`, or export ANTHROPIC_API_KEY (the client picks either up)
Run:     python3 agent_loop.py "What is 17.5% of 2340, and what time is it in UTC?"

Tools are deliberately harmless (a calculator and a clock). No shell, no files.
"""
import ast, datetime as dt, operator, sys

import anthropic

MODEL = "claude-opus-5-5"
MAX_ITERATIONS = 10          # hard cap so a confused agent can't loop forever

TOOLS = [
    {
        "name": "calculator",
        "description": "Evaluate an arithmetic expression such as '0.175 * 2340'. "
                       "Supports + - * / ** % and parentheses.",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
        },
    },
    {
        "name": "current_time_utc",
        "description": "Return the current date and time in UTC (ISO 8601).",
        "input_schema": {"type": "object", "properties": {}},
    },
]

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
        ast.USub: operator.neg}


def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("unsupported expression")


def run_tool(name, tool_input):
    """Your code runs the tool; the model only asks for it. Returns (text, is_error)."""
    try:
        if name == "calculator":
            return str(_eval(ast.parse(tool_input["expression"], mode="eval").body)), False
        if name == "current_time_utc":
            return dt.datetime.now(dt.timezone.utc).isoformat(), False
        return f"unknown tool: {name}", True
    except Exception as e:  # report failures to the model instead of crashing
        return f"error: {e}", True


def run_agent(client, task):
    messages = [{"role": "user", "content": task}]
    totals = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}

    for i in range(1, MAX_ITERATIONS + 1):
        response = client.messages.create(
            model=MODEL, max_tokens=16000, tools=TOOLS, messages=messages,
        )
        u = response.usage
        totals["input"] += u.input_tokens
        totals["output"] += u.output_tokens
        totals["cache_read"] += u.cache_read_input_tokens or 0
        totals["cache_write"] += u.cache_creation_input_tokens or 0
        print(f"[turn {i}] stop_reason={response.stop_reason}")

        if response.stop_reason == "refusal":
            return "(request declined)", totals
        if response.stop_reason != "tool_use":
            # end_turn (or max_tokens): the model is done
            text = "".join(b.text for b in response.content if b.type == "text")
            return text, totals

        # Keep the full assistant turn (including tool_use blocks) in history.
        messages.append({"role": "assistant", "content": response.content})

        # Run every requested tool; ALL results go back in ONE user message.
        results = []
        for block in response.content:
            if block.type == "tool_use":
                out, is_error = run_tool(block.name, block.input)
                print(f"  tool {block.name}({block.input}) -> {out}")
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": out, "is_error": is_error})
        messages.append({"role": "user", "content": results})

    return "(stopped: hit MAX_ITERATIONS)", totals


if __name__ == "__main__":
    task = " ".join(sys.argv[1:]) or "What is 17.5% of 2340, and what time is it in UTC?"
    answer, totals = run_agent(anthropic.Anthropic(), task)
    print("\nANSWER:", answer)
    print("TOKENS:", totals)
