# Hallucination, Safety and Production Concerns

**Subject:** GenAI and LLM Fundamentals · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Shipping an LLM feature is mostly ordinary engineering around an unreliable component. **Hallucination** (fluent but
false output) is reduced by grounding answers in retrieved sources, requiring citations and checking them, allowing "I
don't know", lowering temperature, and validating outputs against rules or a second check. **Security**: treat all model
input from users, documents and tools as untrusted (prompt injection), never let the model's output directly trigger
privileged actions without validation and authorization, and keep secrets out of prompts. **Privacy**: redact personal
data before it leaves your system, respect data-retention terms, and log carefully. **Reliability**: timeouts, retries
with backoff, fallbacks to another model or provider, rate-limit handling, and caching. **Operations**: pin model
versions, version prompts, evaluate before every change, and monitor quality, cost and latency per request.

## Core Idea

```mermaid
flowchart LR
    U["User input"] --> IN["Input guard: size limits, PII redaction, abuse filter"]
    IN --> CTX["Context: retrieval with permission filters"]
    CTX --> M["Model call: timeout, retries, fallback provider, budget"]
    M --> OUT["Output guard: schema validation, citation check, policy filter"]
    OUT --> ACT{"Action needed?"}
    ACT -->|read-only| R["Respond"]
    ACT -->|side effect| H["Authorize in code / human approval"] --> R
    M -.-> OBS["Logs, traces, cost, eval sampling"]
```

## Details

### Guards around the model, checked

```python
import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_IN = re.compile(r"(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}")


def redact(text):
    return PHONE_IN.sub("[PHONE]", EMAIL.sub("[EMAIL]", text))


assert redact("Call +91 98765 43210 or mail asha.k@example.com") == "Call [PHONE] or mail [EMAIL]"


def check_citations(answer, allowed_ids):
    """Every sentence must cite at least one retrieved passage, and only passages that were retrieved."""
    problems = []
    for sentence in [s.strip() for s in re.split(r"(?<=[.!?])\s+", answer) if s.strip()]:
        cited = set(re.findall(r"\[(\d+)\]", sentence))
        if not cited:
            problems.append(f"uncited: {sentence}")
        elif not cited <= allowed_ids:
            problems.append(f"invented source {sorted(cited - allowed_ids)}: {sentence}")
    return problems


ok = "Refunds take 7 days [12]. Returns need the original box [14]."
bad = "Refunds take 7 days [12]. You also get a free voucher [99]. Shipping is free."
assert check_citations(ok, {"12", "14"}) == []
assert len(check_citations(bad, {"12", "14"})) == 2            # one invented source, one uncited claim


class ProviderError(Exception):
    pass


def call_with_fallback(providers, prompt):
    """Try providers in order; skip ones that fail; record what happened for monitoring."""
    attempts = []
    for name, call in providers:
        try:
            result = call(prompt)
            attempts.append((name, "ok"))
            return result, attempts
        except ProviderError as err:
            attempts.append((name, f"failed: {err}"))
    raise ProviderError(f"all providers failed: {attempts}")


def primary(prompt):
    raise ProviderError("429 rate limited")


def secondary(prompt):
    return f"answer to {prompt!r}"


result, attempts = call_with_fallback([("primary", primary), ("secondary", secondary)], "refund time?")
assert result == "answer to 'refund time?'" and attempts == [("primary", "failed: 429 rate limited"), ("secondary", "ok")]
```

### Hallucination: causes and controls

| Control | Effect |
|---|---|
| Ground in retrieved sources, "answer only from the context" | Removes the need to recall facts from weights |
| Explicit permission to say "I don't know" + refusal when retrieval is empty | Stops forced guessing |
| Citations checked in code (ids exist, every claim cited) | Makes unsupported claims detectable |
| Low temperature for factual tasks | Less random invention |
| Structured output with enums and nullable fields | No invented values for unknowns |
| Verification step (rules, a second model, or tools such as a calculator or database lookup) | Catches errors before users see them |
| Evaluation of faithfulness on a test set | Measures the rate instead of guessing |

### Security threats specific to LLM apps

* **Prompt injection** (direct and indirect, through documents, web pages, emails and tool results).
* **Excessive agency:** a model with broad tools or credentials can be steered into harmful actions; apply least
  privilege and approvals.
* **Insecure output handling:** model output rendered as HTML, run as SQL or code, or passed to a shell without
  validation (XSS, injection, remote code execution).
* **Sensitive data disclosure:** secrets or other users' data in prompts, logs or retrieved documents; enforce access
  control at retrieval and redact before logging.
* **Denial of wallet:** huge inputs or runaway loops driving cost; limit input size, steps and per-user spend.

### Running it

* **Pin** exact model versions; upgrade deliberately behind an evaluation run.
* **Version prompts** in source control; log the prompt version with every request.
* **Timeouts, retries with jittered backoff, fallbacks** (another model or provider, a cached answer, or a graceful
  "try again"), and respect provider rate limits (429) with queues.
* **Cache** identical requests and stable prompt prefixes.
* **Stream** responses for perceived latency.
* **Observe:** per-request tokens, cost, latency, model, prompt version, tool calls, and sampled outputs for quality
  review; alert on spikes in cost, errors or refusals.
* **Data terms:** know whether the provider retains or trains on your data, and choose regions and settings accordingly.

## Interview Questions

### Q: How do you reduce hallucinations in a production system?

Ground the model in retrieved, permission-filtered sources and instruct it to answer only from them; let it say it does
not know and refuse when retrieval is empty; require citations and verify them in code; use low temperature and
structured outputs; add a verification step for high-stakes answers; and measure faithfulness on an evaluation set
so changes can be compared. Hallucination cannot be eliminated, so design the UX to show sources and allow correction.

*Follow-ups:* how do you detect hallucination at runtime (citation checks, comparing claims against sources with a judge
model, or consistency across several samples).

### Q: What are the main security risks of LLM applications?

Prompt injection, excessive agency (overpowered tools), insecure handling of model output (rendering or executing it),
leaking sensitive data through prompts, retrieval or logs, and abuse that drives cost. Mitigate with least privilege,
validation and authorization in code, human approval for consequential actions, output encoding, access control at
retrieval, redaction, rate limits and spend caps, and red-team testing.

*Follow-ups:* is a strong system prompt enough (no; prompts are guidance the model can be talked out of, so enforcement
must live in code).

### Q: How would you make an LLM feature reliable when the provider is slow or down?

Set timeouts, retry transient errors with exponential backoff and jitter, and use a circuit breaker so a failing provider
is skipped quickly; fall back to a second model or provider (with prompts tested on it), to a cached or simpler answer,
or to a clear error. Queue non-urgent work, respect rate limits, stream long outputs, and monitor error rates per
provider.

*Follow-ups:* what is the catch with multi-provider fallback (prompts and output formats behave differently per model, so
each fallback path needs its own evaluation).

### Q: How do you handle personal data in prompts?

Minimize it: send only what the task needs; redact or pseudonymize identifiers before the call and restore them after
if necessary; check the provider's retention and training terms and data region; keep personal data out of logs or
encrypt and expire them; and enforce per-user access control so retrieval never pulls another user's records.

*Follow-ups:* what about India specifically (the Digital Personal Data Protection Act, 2023 requires purpose limitation,
consent and safeguards for personal data).

## Gotchas

* Logging full prompts and responses "for debugging" quietly builds a store of personal data.
* Rendering model output as Markdown/HTML without sanitizing it is an XSS hole.
* A fallback model that was never evaluated is not a fallback, just a different failure.
* Upgrading the model version without re-running evaluations is an untested deploy.

## Where I Used It

[DevTrends](https://github.com/Surge77/DevTrends) runs a fault-tolerant LLM layer: a 7-endpoint fallback across 3
vendors (Gemini, Groq, Mistral) with circuit breakers and key rotation, feeding a scoring pipeline with 277 unit tests.
Citewise refuses before calling the LLM when retrieval finds nothing relevant.

## Related

* [GenAI index](README.md)
* Previous: [Evaluating LLM Systems](09_Evaluation.md)
* [System Design: Reliability](../System_Design/08_Reliability_and_Rate_Limiting.md)
* [Computer Networks: TLS and Web Security](../Computer_Networks/09_TLS_and_Web_Security.md) for XSS and injection.

## Sources

OWASP, "Top 10 for Large Language Model Applications" (2025 edition). NIST, "AI Risk Management Framework" (AI RMF
1.0) and its Generative AI profile. Anthropic documentation, "Reduce hallucinations" and "Mitigate jailbreaks and prompt
injections". Government of India, Digital Personal Data Protection Act, 2023.
