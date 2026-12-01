# Agents

**Subject:** GenAI and LLM Fundamentals · **Status:** Draft · **Asked by:** product

## One-Minute Answer

An **agent** is an LLM running in a loop: it looks at the goal and what has happened so far, decides the next action
(usually a tool call), your code executes it, the result goes back into the context, and the loop repeats until the
model decides the task is done or a limit is hit. Agents add **planning** (breaking a goal into steps), **memory**
(conversation and scratchpad in context; long-term facts in a store retrieved when needed), and **tools** (search, code
execution, APIs), increasingly exposed through standards such as the **Model Context Protocol (MCP)**. They suit
open-ended tasks where the steps cannot be fixed in advance. When the steps *can* be fixed, a deterministic
**workflow** (prompt chain, router, parallel calls) is cheaper, faster and more reliable. Production agents need step
and cost budgets, human approval for risky actions, sandboxing, observability, and evaluation of whole trajectories.

## Core Idea

```mermaid
flowchart LR
    G["Goal + context"] --> M["LLM decides next action"]
    M -->|tool call| T["Your code runs the tool (validated, permitted, sandboxed)"]
    T -->|result| C["Append to context"] --> M
    M -->|done| F["Final answer"]
    M -->|budget exceeded| S["Stop and report"]
```

## Details

### An agent loop with a budget and an approval gate, simulated

```python
def make_scripted_model(plan):
    """Stands in for the LLM: returns the next planned action, one per call."""
    steps = iter(plan)
    return lambda context: next(steps, {"action": "done", "answer": "gave up"})


TOOLS = {
    "search_orders": lambda a: {"orders": ["A17", "A18"]} if a["customer"] == "asha" else {"orders": []},
    "get_status": lambda a: {"A17": "delivered", "A18": "lost in transit"}[a["order_id"]],
    "issue_refund": lambda a: f"refunded {a['order_id']}",
}
DESTRUCTIVE = {"issue_refund"}


def run_agent(model, approve, max_steps=6):
    context, actions = [], []
    for _ in range(max_steps):
        step = model(context)
        if step["action"] == "done":
            return step["answer"], actions
        name, args = step["action"], step["args"]
        if name in DESTRUCTIVE and not approve(name, args):           # a human (or policy) gate
            result = "denied by reviewer"
        else:
            result = TOOLS[name](args)
        actions.append(name)
        context.append({"tool": name, "args": args, "result": result})
    return "stopped: step budget exhausted", actions


plan = [
    {"action": "search_orders", "args": {"customer": "asha"}},
    {"action": "get_status", "args": {"order_id": "A17"}},
    {"action": "get_status", "args": {"order_id": "A18"}},
    {"action": "issue_refund", "args": {"order_id": "A18"}},
    {"action": "done", "answer": "A18 was lost, so I refunded it."},
]
answer, actions = run_agent(make_scripted_model(plan), approve=lambda n, a: True)
assert answer == "A18 was lost, so I refunded it."
assert actions == ["search_orders", "get_status", "get_status", "issue_refund"]

_, denied = run_agent(make_scripted_model(plan), approve=lambda n, a: False)
assert denied[-1] == "issue_refund"                                   # attempted, but blocked by the gate

stuck = make_scripted_model([{"action": "get_status", "args": {"order_id": "A17"}}] * 50)
assert run_agent(stuck, approve=lambda n, a: True)[0] == "stopped: step budget exhausted"
```

### Workflow or agent?

| Pattern | Shape | Use when |
|---|---|---|
| Single call | One prompt, one answer | The task fits in one step |
| Prompt chain | Fixed sequence: extract → transform → write | Steps are known; each can be checked |
| Router | Classify, then send to a specialized prompt or model | Distinct request types |
| Parallelization | Several calls at once, then merge or vote | Independent subtasks, or confidence by voting |
| Orchestrator-workers | One model plans, others execute subtasks | Subtasks are not known in advance |
| Evaluator-optimizer | One model drafts, another critiques, repeat | Clear quality criteria, iterative refinement helps |
| Autonomous agent | Open-ended tool loop | Open-ended tasks with feedback from the environment (coding, research) |

Start with the simplest pattern that works and add autonomy only where it measurably helps.

### Making agents work in production

* **Tools:** few, well-described, with clear errors; read-only by default; idempotent writes.
* **Budgets:** maximum steps, tokens, wall time and money per task; stop and summarize when exceeded.
* **Human in the loop:** approval for irreversible or external actions (payments, emails, deletes, deploys).
* **Isolation:** run code and browsing in sandboxes with no access to secrets they do not need.
* **Memory:** keep the context small (summarize old steps); store durable facts in a database and retrieve them.
* **Observability:** log every step (prompt, tool call, result, tokens, latency) as a trace you can replay.
* **Evaluation:** score final outcomes *and* trajectories (right tools, no unnecessary steps, no unsafe actions).
* **MCP:** an open protocol where tool and data servers describe their tools once and any compatible client (IDEs,
  chat apps, agents) can use them; the same security rules apply to every MCP server you connect.

## Interview Questions

### Q: What is an AI agent, and how is it different from a chatbot or a workflow?

A chatbot answers each message from the conversation; a workflow runs LLM calls in a fixed, code-defined order. An agent
lets the model choose its own next action in a loop, using tools and the results of earlier actions, until it decides the
goal is met. That flexibility handles open-ended tasks but costs predictability, latency and money, so you use it only
where fixed steps fall short.

*Follow-ups:* name a task better suited to a workflow (invoice extraction: parse, validate, store, always the same steps).

### Q: How do you stop an agent from looping or doing something harmful?

Hard limits on steps, tokens, time and spend; tools scoped to least privilege, validated arguments and authorization in
code; human approval for consequential actions; sandboxing for code execution; detection of repeated identical actions;
and monitoring with alerts. Injection-resistant design matters too: treat content the agent reads (web pages, emails,
tool output) as untrusted data.

*Follow-ups:* why is indirect prompt injection especially dangerous for agents (the agent acts on what it reads, so
injected instructions can become real tool calls).

### Q: How does an agent remember things?

Short-term memory is the context window: the task, recent steps and tool results, summarized as it grows. Long-term
memory is external: facts, preferences or past outcomes saved to a database or vector store and retrieved into context
when relevant. The model itself does not learn between calls.

*Follow-ups:* what goes wrong with memory (stale or wrong facts persisted and reused; store provenance and let users
correct it).

### Q: What is MCP, and why does it exist?

The Model Context Protocol is an open standard for connecting AI applications to tools and data: a server exposes tools,
resources and prompts with schemas, and any MCP client can discover and call them. It replaces one-off integrations per
app and model with a single interface, much like USB for peripherals. Each server still needs authentication, scoped
permissions and trust decisions.

*Follow-ups:* MCP vs plain function calling (function calling is the model capability; MCP standardizes how tools are
packaged and discovered across applications).

## Gotchas

* An agent that "works in the demo" often fails on the 20th step of a real task; evaluate long trajectories.
* More tools make tool selection worse; prune.
* Costs scale with steps x context size, and the context grows each step.
* Letting the model write and run code without a sandbox is remote code execution by design.

## Where I Used It

Atelier is a multi-agent DOCX/PPTX generator. Its content plan is the single source of truth, edits are operations on
that plan, and LLM output is kept inside a schema. This repository itself is maintained with an AI coding agent working
under hooks, tests and review gates.

## Related

* [GenAI index](README.md)
* Previous: [Retrieval-Augmented Generation (RAG)](07_RAG.md)
* Next: [Evaluating LLM Systems](09_Evaluation.md)
* [Structured Output and Tool Use](05_Structured_Output_and_Tool_Use.md)

## Sources

Anthropic, "Building effective agents" (2024): workflows vs agents, prompt chaining, routing, parallelization,
orchestrator-workers, evaluator-optimizer. Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models"
(2023). Model Context Protocol specification (modelcontextprotocol.io). OWASP, "Top 10 for Large Language Model
Applications" (excessive agency).
