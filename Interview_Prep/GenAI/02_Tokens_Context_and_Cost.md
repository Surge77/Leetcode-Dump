# Tokens, Context Windows and Cost

**Subject:** GenAI and LLM Fundamentals · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Models read and write **tokens**, not characters or words: chunks produced by a subword tokenizer such as **byte-pair
encoding (BPE)**, which merges frequent character sequences into single tokens. Common English words are one token,
rare words, code and many non-English scripts split into several; roughly four characters of English per token is a
useful estimate. The **context window** is the maximum number of tokens a request can hold: system prompt,
conversation history, retrieved documents, tool definitions *and* the output combined. Usage is billed per token, with
output tokens typically costing several times more than input tokens, and latency is roughly the time to first token
plus output tokens divided by generation speed. So token budgets drive cost, latency and design: trim history,
retrieve only relevant chunks, cap output length, and cache repeated prompt prefixes where the provider supports it.

## Core Idea

```text
context window (shared budget)
+-----------------+----------------------+---------------------+---------------+----------------+
| system prompt   | tool definitions     | retrieved documents | chat history  | output (max)   |
| fixed, cacheable| fixed, cacheable     | varies per query    | grows; trim   | reserve it     |
+-----------------+----------------------+---------------------+---------------+----------------+
```

Everything in the window is re-read on every call; the model has no other memory.

## Details

### How BPE builds tokens

```python
from collections import Counter


def bpe_merges(words, rounds):
    """Learn merges: repeatedly join the most frequent adjacent pair of symbols."""
    vocab = Counter(tuple(w) for w in words)                 # each word as a tuple of characters
    merges = []
    for _ in range(rounds):
        pairs = Counter()
        for symbols, freq in vocab.items():
            for a, b in zip(symbols, symbols[1:]):
                pairs[(a, b)] += freq
        if not pairs:
            break
        best = max(pairs, key=lambda p: (pairs[p], p))      # most frequent pair (ties broken deterministically)
        merges.append("".join(best))
        new_vocab = Counter()
        for symbols, freq in vocab.items():
            out, i = [], 0
            while i < len(symbols):
                if i + 1 < len(symbols) and (symbols[i], symbols[i + 1]) == best:
                    out.append(symbols[i] + symbols[i + 1])
                    i += 2
                else:
                    out.append(symbols[i])
                    i += 1
            new_vocab[tuple(out)] += freq
        vocab = new_vocab
    return merges, vocab


words = ["lower"] * 5 + ["lowest"] * 2 + ["newer"] * 6 + ["wider"] * 3
merges, vocab = bpe_merges(words, rounds=4)
assert merges == ["er", "wer", "lo", "ne"]                   # "er" is the most common pair in the corpus
assert vocab[("ne", "wer")] == 6 and vocab[("lo", "wer")] == 5  # frequent words shrink to 2 tokens
assert vocab[("w", "i", "d", "er")] == 3                       # a rarer word stays in 4 pieces
```

Frequent words end up as one token; a rare word falls back to several pieces, down to single bytes, so any text can be
encoded. Consequences: token counts vary by language and content type, and models are weak at character-level tasks
(counting letters, reversing strings) because they never see individual characters.

### Estimating cost and latency

```python
def request_cost(input_tokens, output_tokens, in_price_per_m, out_price_per_m, cached_tokens=0, cache_discount=0.9):
    billable_input = (input_tokens - cached_tokens) + cached_tokens * (1 - cache_discount)
    return (billable_input * in_price_per_m + output_tokens * out_price_per_m) / 1_000_000


# Hypothetical prices (not any real vendor's): 3 per million input tokens, 15 per million output tokens.
per_call = request_cost(6_000, 500, 3, 15)
assert round(per_call, 4) == 0.0255                          # 0.018 input + 0.0075 output
monthly = per_call * 50_000 * 30                             # 50k calls a day
assert round(monthly) == 38_250

cached = request_cost(6_000, 500, 3, 15, cached_tokens=5_000)   # a 5k-token system prompt reused every call
assert cached < per_call / 2                                 # caching the stable prefix halves the bill here


def latency_s(output_tokens, ttft_s=0.6, tokens_per_s=60):
    return ttft_s + output_tokens / tokens_per_s


assert latency_s(120) == 2.6 and latency_s(1_200) == 20.6    # output length dominates latency
```

The numbers in that block are made up for the arithmetic; real prices, limits and speeds differ by model and change
often, so check the provider's current pricing page before quoting any.

### Managing the window

* **Trim history:** keep the last N turns verbatim and summarize older ones; drop tool outputs once used.
* **Retrieve, don't stuff:** put the few most relevant chunks in context instead of whole documents
  ([RAG](07_RAG.md)).
* **Cap output:** set a maximum output length and ask for concise formats; output tokens cost more and take longer.
* **Order for caching:** put stable content (system prompt, tool definitions, reference docs) first and variable
  content last, so providers that cache prompt prefixes can reuse it.
* **Count, don't guess:** use the provider's tokenizer or token-counting endpoint for budgets and limits.
* **Long-context caveat:** recall of facts buried in the middle of very long prompts is weaker than at the start and
  end, so put key instructions and the question near the end.

## Interview Questions

### Q: What is a token, and why does it matter to an engineer?

A token is the unit a model reads and writes: a subword piece from the tokenizer's vocabulary, about four characters of
English on average. It matters because context limits, pricing, rate limits and latency are all measured in tokens,
and because tokenization explains odd behaviour: poor letter counting, different costs for different languages, and
code being more token-heavy than prose.

*Follow-ups:* how many tokens is 1,000 English words (roughly 1,300-1,500; measure with the actual tokenizer).

### Q: What is the context window, and what happens when you exceed it?

It is the maximum total tokens per request, input and output combined. Exceeding it makes the API reject the request
or truncate content, depending on the provider and settings; silently cutting history can drop the instructions that
mattered. Design for it: budget tokens per part of the prompt, trim or summarize history, and retrieve only what is
needed.

*Follow-ups:* is a larger window always better (no: cost and latency grow with tokens sent, and accuracy on details in
very long contexts can drop).

### Q: How would you reduce the cost of an LLM feature?

Measure tokens per call first. Then shrink input (shorter prompts, fewer and smaller retrieved chunks, summarized
history), cap and tighten output, cache stable prompt prefixes and cache whole responses for repeated questions, route
easy requests to a smaller, cheaper model, batch offline work through batch APIs, and avoid unnecessary agent loops.
Track cost per request and per user in production.

*Follow-ups:* how do you keep quality while cutting cost (an evaluation set run before and after each change; see
[Evaluating LLM Systems](09_Evaluation.md)).

### Q: What determines the latency of an LLM call?

Time to first token (network, queueing, processing the input prompt) plus the number of output tokens divided by the
generation speed. Output length usually dominates. Reduce it with shorter outputs, streaming (users see tokens as they
arrive), smaller models for simple steps, parallel calls for independent subtasks, and prompt caching for long prefixes.

*Follow-ups:* why stream (perceived latency drops to the time to first token, even if total time is unchanged).

## Gotchas

* Character or word limits in a prompt ("under 50 words") are followed only approximately; enforce hard limits in code.
* Tool definitions and system prompts count toward the context and the bill on every call.
* Non-English text can cost several times more tokens for the same meaning.
* Quoting prices or limits from memory in an interview is risky; describe how you would check them.

## Where I Used It

[DevTrends](https://github.com/Surge77/DevTrends) rotates API keys and falls back across 7 endpoints and 3 vendors, which
is partly about staying within each provider's rate and token limits.

## Related

* [GenAI index](README.md)
* Previous: [How LLMs Work](01_How_LLMs_Work.md)
* Next: [Sampling: Temperature, Top-p and Determinism](03_Sampling_and_Parameters.md)

## Sources

Sennrich, Haddow and Birch, "Neural Machine Translation of Rare Words with Subword Units" (BPE, 2016). Liu et al.,
"Lost in the Middle: How Language Models Use Long Contexts" (2023). Provider documentation on tokenization, context
windows, pricing and prompt caching (for example Anthropic's and OpenAI's API docs), checked at the time of use.
