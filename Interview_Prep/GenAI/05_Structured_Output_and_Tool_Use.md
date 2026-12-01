# Structured Output and Tool Use

**Subject:** GenAI and LLM Fundamentals · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Applications need machine-readable output, so instead of parsing prose you ask for **structured output**: JSON that
matches a **schema**, ideally enforced by the API (JSON mode, schema-constrained decoding, or a tool definition), and
always **validated** in code, with a retry or fallback when it fails. **Tool use** (function calling) extends this: you
describe tools (name, description, JSON-schema parameters); the model replies either with text or with a **tool call**
(a tool name plus arguments); **your code** runs the tool, sends the result back, and the model continues until it gives
a final answer. The model never executes anything itself. Engineering concerns: clear tool descriptions, validating
arguments, permissions and confirmation for side effects, timeouts, a cap on loop iterations, and idempotent tools.

## Core Idea

```mermaid
sequenceDiagram
    participant App
    participant LLM
    participant Tool as get_order_status (your code)
    App->>LLM: user message + tool definitions (JSON schema)
    LLM-->>App: tool_call get_order_status {"order_id": "A17"}
    App->>App: validate args, check permissions
    App->>Tool: get_order_status("A17")
    Tool-->>App: {"status": "shipped", "eta": "2026-12-04"}
    App->>LLM: tool_result
    LLM-->>App: "Your order A17 has shipped and should arrive on 4 December."
```

## Details

### Validation and a tool loop, simulated offline

```python
import json

ORDER_SCHEMA = {"order_id": str}
ORDERS = {"A17": {"status": "shipped", "eta": "2026-12-04"}}


def validate(args, schema):
    if set(args) != set(schema):
        return f"expected fields {sorted(schema)}, got {sorted(args)}"
    for name, typ in schema.items():
        if not isinstance(args[name], typ):
            return f"{name} must be {typ.__name__}"
    return None


TOOLS = {"get_order_status": (ORDER_SCHEMA, lambda a: ORDERS.get(a["order_id"], {"error": "not found"}))}


def fake_model(messages):
    """Stands in for the API: asks for the tool once, then answers from the tool result."""
    last = messages[-1]
    if last["role"] == "user":
        return {"type": "tool_call", "name": "get_order_status", "arguments": json.dumps({"order_id": "A17"})}
    result = json.loads(last["content"])
    return {"type": "text", "text": f"Order A17 is {result['status']}, arriving {result['eta']}."}


def run(user_text, model, max_steps=5):
    messages = [{"role": "user", "content": user_text}]
    for _ in range(max_steps):                                   # always bound the loop
        reply = model(messages)
        if reply["type"] == "text":
            return reply["text"], messages
        name = reply["name"]
        try:
            args = json.loads(reply["arguments"])
        except json.JSONDecodeError:
            result = {"error": "arguments were not valid JSON"}  # feed the error back so the model can retry
        else:
            schema, fn = TOOLS[name]
            problem = validate(args, schema)
            result = {"error": problem} if problem else fn(args)
        messages.append({"role": "tool", "name": name, "content": json.dumps(result)})
    raise RuntimeError("tool loop did not finish")


answer, trace = run("Where is my order A17?", fake_model)
assert answer == "Order A17 is shipped, arriving 2026-12-04."
assert [m["role"] for m in trace] == ["user", "tool"]
assert validate({"order_id": 17}, ORDER_SCHEMA) == "order_id must be str"
assert validate({}, ORDER_SCHEMA).startswith("expected fields")

looping = lambda messages: {"type": "tool_call", "name": "get_order_status", "arguments": '{"order_id": "A17"}'}
try:
    run("loop forever", looping)
    raise AssertionError("loop was not bounded")
except RuntimeError:
    pass
```

### Getting reliable structured output

* **Enforce at the API** where available (schema-constrained output or a single forced tool call), then still
  **validate** with a schema library (Pydantic, Zod, JSON Schema) because constraints and models change.
* Keep schemas **small and flat**, with descriptive field names, enums for closed sets, and explicit "unknown" values so
  the model is not forced to invent data.
* On validation failure: retry once with the error message, fall back to a simpler path, or return a clear error. Never
  `eval` model output.
* Low temperature for structured tasks.

### Designing tools

* **Descriptions are prompts:** say what the tool does, when to use it, what each parameter means, and what it returns.
* **Few, well-scoped tools** beat many overlapping ones; each extra definition costs tokens and confuses selection.
* **Return useful errors** ("order not found", "date must be YYYY-MM-DD") as tool results so the model can correct
  itself.
* **Side effects need guardrails:** read-only by default, explicit user confirmation for payments, emails or deletions,
  per-user authorization in your code (never trust the model to enforce it), idempotency keys for retries.
* **Bound everything:** timeouts per tool, a maximum number of steps, and total token budgets.
* Standard protocols such as the **Model Context Protocol (MCP)** let one tool server be used by many AI clients.

## Interview Questions

### Q: How do you get reliable JSON out of an LLM?

Use the API's structured-output feature (a JSON schema or a forced tool call) rather than asking politely in the
prompt, keep the schema simple with enums and nullable fields for unknowns, set a low temperature, and validate every
response in code. If validation fails, retry once with the validation error, then fall back or fail clearly.

*Follow-ups:* why validate if the API enforces the schema (schemas cannot express every business rule, such as a date
being in the future, and enforcement varies by model and version).

### Q: Explain how function calling / tool use works end to end.

You send the conversation with tool definitions. The model decides whether a tool is needed and, if so, returns a
structured tool call with arguments matching the schema. Your application validates the arguments, checks permissions,
executes the function, and sends the result back as a tool result message. The model then either calls another tool or
writes the final answer. The loop runs in your code, bounded by a step limit.

*Follow-ups:* can the model call several tools at once (many APIs allow parallel tool calls in one turn; run independent
ones concurrently).

### Q: What can go wrong with tool use, and how do you guard against it?

The model can pick the wrong tool, pass invalid or hallucinated arguments, loop, or be manipulated by injected text into
calling a harmful tool. Guard with clear descriptions, argument validation, authorization in code, confirmation for
irreversible actions, step and time limits, idempotent tools, and logging of every call for audit.

*Follow-ups:* who is responsible if the model sends money to the wrong account (the application: the model only
proposes; your code decides and must enforce the rules).

## Gotchas

* "Respond only with JSON" still produces code fences, comments or trailing text sometimes; parse defensively.
* A schema with too many optional fields gets half-filled with guesses.
* Tool results flow back into the context: large results blow the token budget and can carry injection payloads.
* An unbounded agent loop is a cost and availability incident waiting to happen.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) asks for structured JSON output from config-swappable
LLM providers and records results in a PostgreSQL audit trail. [CollabBoard](https://github.com/Surge77/collabboard)
maps structured LLM output onto editable whiteboard shapes.

## Related

* [GenAI index](README.md)
* Previous: [Prompt Engineering](04_Prompt_Engineering.md)
* Next: [Embeddings and Vector Search](06_Embeddings_and_Vector_Search.md)
* [Agents](08_Agents.md) are tool loops with planning.

## Sources

Anthropic documentation, "Tool use with Claude" (tool definitions, the tool-use loop, tool results). OpenAI
documentation, "Function calling" and "Structured Outputs". Model Context Protocol specification
(modelcontextprotocol.io). JSON Schema specification (json-schema.org).
