# Evaluating LLM Systems

**Subject:** GenAI and LLM Fundamentals · **Status:** Draft · **Asked by:** product

## One-Minute Answer

You cannot improve an LLM feature you do not measure, and spot-checking a few outputs misleads. Build an **evaluation
set** (a "golden" dataset) of realistic inputs covering normal cases, edge cases and known failures, each with an
expected answer or grading criteria. Score outputs with **code checks** where possible (valid JSON, required fields,
exact match, regex, did it call the right tool), and with an **LLM-as-judge** for qualities code cannot check
(faithfulness to sources, helpfulness, tone), using a rubric and validated against **human labels**. Run the set on
every prompt, model or retrieval change and **gate** releases on not regressing against a baseline. In production, add
online signals: user feedback, edits, escalations, and sampled human review.

## Core Idea

```mermaid
flowchart LR
    D["Eval set: inputs + expectations (by category)"] --> S["System under test (prompt, model, retrieval)"]
    S --> O["Outputs"]
    O --> C["Code checks: format, exact fields, tool choice"]
    O --> J["LLM judge with rubric (calibrated on human labels)"]
    C & J --> R["Scores per category"] --> G{"Better than baseline?"}
    G -->|yes| Ship["Promote as new baseline"]
    G -->|no| Block["Block the change"]
```

## Details

### Judge calibration and a regression gate, checked

```python
def agreement(judge, human, tolerance=0):
    """Share of items where the judge's score is within `tolerance` of the human score."""
    return sum(abs(j - h) <= tolerance for j, h in zip(judge, human)) / len(human)


def cohens_kappa(a, b):
    """Agreement corrected for chance, for categorical labels."""
    labels = set(a) | set(b)
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    expected = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return (observed - expected) / (1 - expected)


human = [5, 4, 2, 5, 3, 1, 4, 4, 2, 5]           # 1-5 faithfulness scores from a person
judge = [5, 5, 2, 4, 3, 2, 4, 3, 1, 5]           # the LLM judge on the same outputs
assert agreement(judge, human) == 0.5            # exact matches only
assert agreement(judge, human, tolerance=1) == 1.0

pass_fail_human = ["pass", "pass", "fail", "pass", "fail", "fail", "pass", "pass", "fail", "pass"]
pass_fail_judge = ["pass", "pass", "fail", "pass", "pass", "fail", "pass", "pass", "fail", "pass"]
assert round(cohens_kappa(pass_fail_human, pass_fail_judge), 2) == 0.78   # 90% raw agreement, 0.78 beyond chance


def gate(candidate, baseline, max_drop=0.02):
    """Block a change if any category regresses by more than max_drop."""
    regressions = {c: baseline[c] - candidate.get(c, 0) for c in baseline if baseline[c] - candidate.get(c, 0) > max_drop}
    return ("pass", {}) if not regressions else ("fail", regressions)


baseline = {"refunds": 0.92, "shipping": 0.88, "out_of_scope": 0.95}
better_overall = {"refunds": 0.99, "shipping": 0.97, "out_of_scope": 0.85}   # average up, refusals broken
assert sum(better_overall.values()) / 3 > sum(baseline.values()) / 3
assert gate(better_overall, baseline)[0] == "fail"                            # per-category gating catches it
assert gate({"refunds": 0.93, "shipping": 0.88, "out_of_scope": 0.94}, baseline) == ("pass", {})
```

The last example is why averages are not enough: a prompt change can lift the overall score while breaking a category
(here, correctly refusing out-of-scope questions).

### Building the evaluation set

* Start from **real traffic** (anonymized) and add **edge cases** (empty input, long input, other languages, ambiguous
  questions, injection attempts, questions with no answer in the data).
* Group cases into **categories** and report per category.
* For each case store the input, the expected output or a rubric, and why it is in the set.
* Grow it every time a production failure is found: a bug becomes a test case, as in ordinary software.
* Keep a **held-out** portion that is not used while tuning prompts, to detect overfitting to the set.

### Metrics by task

| Task | Metrics |
|---|---|
| Classification, extraction | Accuracy, precision, recall, F1 per class; exact field match |
| Structured output | Schema validity rate, field-level accuracy |
| RAG retrieval | Hit rate at k, recall at k, MRR |
| RAG answers | Faithfulness (claims supported by context), answer correctness, citation accuracy, correct refusal |
| Open-ended generation | Rubric scores from calibrated judges, pairwise preference (A vs B) |
| Agents | Task success rate, steps taken, tool-call accuracy, cost and latency per task |
| Production | Latency p95, cost per request, user ratings, escalation and retry rates |

### Using an LLM as a judge well

* Give the judge a **rubric** with defined score levels and examples, the input, the reference or sources, and the
  output; ask for reasoning before the score, and structured output.
* Prefer **pairwise comparisons** or **pass/fail with criteria** over vague 1-10 scores.
* **Calibrate:** label a sample by hand and measure judge-human agreement before trusting it.
* Watch for judge biases: favouring longer answers, the first option shown, or its own model family's style; randomize
  order and use a different model for judging where possible.
* Run judges at temperature 0 with pinned versions so scores are comparable over time.

## Interview Questions

### Q: How would you evaluate a new LLM feature before launch?

Collect a representative set of inputs, including edge cases and adversarial ones, define what a good output is for
each, and score outputs with automated checks for anything objective plus a calibrated LLM judge or human review for
subjective qualities. Report per category, compare against the current system or a simple baseline, and make it a
gate in CI so every later prompt or model change is measured. After launch, monitor real usage and feed failures back
into the set.

*Follow-ups:* how big should the set be (start with 50-100 well-chosen cases; enough per category to see a regression).

### Q: What is LLM-as-a-judge, and how do you trust it?

Using a model with a rubric to grade another model's outputs on criteria such as faithfulness or helpfulness, because
these do not reduce to string matching. Trust comes from calibration: humans label a sample, you measure agreement (or
kappa) between judge and humans, refine the rubric where they disagree, and recheck periodically. Mitigate known biases
by randomizing order, using pairwise or pass/fail formats and a different model family.

*Follow-ups:* when should you not use a judge (when a deterministic check exists, such as schema validity or exact
answers).

### Q: How do you catch regressions when you change a prompt or model?

Treat prompts and model versions as code: version them, and run the evaluation set in CI on every change, comparing each
category against the stored baseline with tolerances; block merges that regress, and promote the new scores as the
baseline when they improve. Also track cost and latency, since a "better" model can be too slow or expensive.

*Follow-ups:* why per category and not the average (an average can rise while one important behaviour breaks).

## Gotchas

* Testing on the examples you tuned the prompt with overstates quality.
* A judge that shares the generator's blind spots will miss its errors.
* Exact-match metrics punish correct answers worded differently; use normalized or semantic matching where fair.
* Non-determinism: score several samples or use temperature 0, or small differences are noise.

## Where I Used It

evalgate, my "pytest for AI quality" project, is this workflow as a tool:
* a 60-case golden dataset in 5 categories;
* rule checks plus an LLM judge;
* a CI gate against a promoted baseline.

Its judge agreed with human labels 92.2% of the time over 90 labels, within a tolerance of 1 point. Four seeded flaws
were caught only by the judge, not by rule checks.

## Related

* [GenAI index](README.md)
* Previous: [Agents](08_Agents.md)
* Next: [Hallucination, Safety and Production Concerns](10_Production_and_Safety.md)
* [Retrieval-Augmented Generation (RAG)](07_RAG.md) for retrieval metrics.

## Sources

Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena" (2023): judge biases and agreement with humans.
Es et al., "RAGAS: Automated Evaluation of Retrieval Augmented Generation" (2023). Anthropic documentation, "Define
success criteria" and "Create strong empirical evaluations". Cohen, "A Coefficient of Agreement for Nominal Scales"
(1960).
