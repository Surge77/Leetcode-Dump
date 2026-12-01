# Sampling: Temperature, Top-p and Determinism

**Subject:** GenAI and LLM Fundamentals · **Status:** Draft · **Asked by:** both

## One-Minute Answer

At each step the model outputs a score (**logit**) for every vocabulary token; **softmax** turns them into
probabilities, and a **decoding strategy** picks the next token. **Greedy** decoding always takes the most likely
token: repeatable but prone to bland or repetitive text. **Sampling** draws from the distribution, shaped by
**temperature** (divide logits by T before softmax: below 1 sharpens toward the top token, above 1 flattens toward
randomness, 0 means greedy), **top-k** (sample only from the k most likely tokens) and **top-p / nucleus** (sample from
the smallest set whose probabilities add up to p). Other knobs: **max tokens** (a hard output cap), **stop sequences**,
and frequency or presence **penalties** against repetition. Use low temperature for extraction, classification, code and
tool calls; higher for brainstorming and creative writing. Even at temperature 0, outputs are not guaranteed identical
across runs or versions.

## Core Idea

```text
logits:        sat 2.0   ran 1.0   flew 0.1
T = 0.5  ->    sat 0.86  ran 0.12  flew 0.02     (sharper: almost always "sat")
T = 1.0  ->    sat 0.66  ran 0.24  flew 0.10
T = 2.0  ->    sat 0.50  ran 0.30  flew 0.19     (flatter: more variety, more nonsense)
top-p 0.9 at T = 1: keep {sat, ran} (0.66 + 0.24 = 0.90), renormalize, sample
```

## Details

### Temperature, top-k and top-p, checked

```python
import math
import random


def softmax(logits, temperature=1.0):
    scaled = [x / temperature for x in logits]
    m = max(scaled)
    exps = [math.exp(x - m) for x in scaled]
    total = sum(exps)
    return [e / total for e in exps]


tokens, logits = ["sat", "ran", "flew"], [2.0, 1.0, 0.1]
cold, normal, hot = softmax(logits, 0.5), softmax(logits, 1.0), softmax(logits, 2.0)
assert round(cold[0], 2) == 0.86 and round(normal[0], 2) == 0.66 and round(hot[0], 2) == 0.50
assert cold[0] > normal[0] > hot[0]                          # lower temperature concentrates probability
assert all(abs(sum(p) - 1) < 1e-9 for p in (cold, normal, hot))


def top_k(probs, k):
    keep = sorted(range(len(probs)), key=lambda i: -probs[i])[:k]
    total = sum(probs[i] for i in keep)
    return {i: probs[i] / total for i in keep}


def top_p(probs, p):
    order = sorted(range(len(probs)), key=lambda i: -probs[i])
    keep, cumulative = [], 0.0
    for i in order:
        keep.append(i)
        cumulative += probs[i]
        if cumulative >= p - 1e-12:
            break
    total = sum(probs[i] for i in keep)
    return {i: probs[i] / total for i in keep}


assert set(top_k(normal, 2)) == {0, 1}                       # "flew" can never be chosen
assert set(top_p(normal, 0.9)) == {0, 1}                     # the nucleus is sat + ran
assert set(top_p(cold, 0.8)) == {0}                          # a confident distribution leaves one candidate


def sample(dist, rng):
    r, acc = rng.random(), 0.0
    for i, p in dist.items():
        acc += p
        if r < acc:
            return i
    return i


rng = random.Random(42)
draws = [tokens[sample(dict(enumerate(normal)), rng)] for _ in range(1_000)]
assert 600 < draws.count("sat") < 720                        # ~66% "sat", as the probabilities say
greedy = tokens[max(range(3), key=lambda i: normal[i])]
assert greedy == "sat"                                       # greedy = temperature -> 0
```

### Choosing settings

| Task | Temperature | Notes |
|---|---|---|
| Extraction, classification, routing | 0 to 0.2 | Pair with structured output and validation |
| Code generation, tool calls | 0 to 0.3 | Correctness over variety |
| Summaries, Q&A over documents | 0.2 to 0.5 | Some fluency, low invention |
| Brainstorming, marketing copy, fiction | 0.7 to 1.0+ | Variety wanted; review outputs |

Adjust either temperature or top-p, not both at once; providers document recommended defaults, and some newer reasoning
models fix these parameters. Always set **max tokens** to bound cost and latency, and use **stop sequences** when output
must end at a delimiter.

### Determinism

Greedy decoding removes sampling randomness but not all variation: parallel floating-point arithmetic on GPUs, batching
with other requests, and silent model updates can change outputs. For reproducibility: pin the exact model version, set
temperature to 0 (and a seed where supported), log full prompts and outputs, and design evaluations around tolerances
rather than exact string matches.

## Interview Questions

### Q: What does temperature do?

It rescales the logits before softmax: dividing by a temperature below 1 makes the distribution sharper, so the top token
dominates and output is more focused and repeatable; above 1 makes it flatter, so less likely tokens get chosen more
often, increasing diversity and the risk of errors. Temperature 0 is treated as greedy decoding.

*Follow-ups:* what temperature for a SQL-generating assistant (low, near 0, plus validation of the SQL before running
it).

### Q: Top-k vs top-p sampling?

Top-k keeps a fixed number of the most likely tokens and samples among them, regardless of how probability is spread.
Top-p (nucleus) keeps the smallest set of tokens whose cumulative probability reaches p, so it adapts: when the model
is confident, the set is tiny; when uncertain, it widens. Top-p is usually preferred because a fixed k is too narrow in
some steps and too wide in others.

*Follow-ups:* how do they interact with temperature (temperature reshapes the distribution first; the truncation then
applies to the reshaped probabilities).

### Q: Why can an LLM give different answers to the same prompt, and how do you make it repeatable?

Sampling draws randomly from the distribution, so different runs pick different tokens, and one early difference
changes everything after it. Even greedy decoding can vary due to non-deterministic GPU arithmetic, batching and model
updates. For repeatability: temperature 0 or a seed, a pinned model version, identical prompts, and tests that check
properties (valid JSON, correct fields, key facts) rather than exact text.

*Follow-ups:* when is variation useful (generating several candidates and picking the best by a verifier or vote, as in
self-consistency).

## Gotchas

* High temperature on a structured-output task produces invalid JSON and invented fields.
* Temperature 0 does not make a model correct, only less random.
* A low max-tokens limit truncates mid-sentence or mid-JSON; detect the "length" stop reason.
* Repetition penalties can break code and data formats that legitimately repeat tokens.

## Where I Used It

evalgate, my LLM evaluation tool, runs its judge at temperature 0 with JSON mode and pinned models. That keeps scores
comparable between runs, so a CI quality gate is meaningful.

## Related

* [GenAI index](README.md)
* Previous: [Tokens, Context Windows and Cost](02_Tokens_Context_and_Cost.md)
* Next: [Prompt Engineering](04_Prompt_Engineering.md)

## Sources

Holtzman et al., "The Curious Case of Neural Text Degeneration" (nucleus sampling, 2020). Hugging Face blog, "How to
generate text: using different decoding methods". Provider API documentation for sampling parameters (temperature,
top_p, max tokens, stop sequences).
