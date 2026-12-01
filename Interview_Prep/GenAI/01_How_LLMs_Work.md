# How LLMs Work

**Subject:** GenAI and LLM Fundamentals · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A large language model is a neural network trained to **predict the next token** given the tokens before it. Text is
split into tokens, each token becomes a vector (an **embedding**), and a stack of **transformer** layers repeatedly
mixes information between positions with **self-attention** (each token computes how much to "look at" every earlier
token) and then transforms each position with a feed-forward network. The final layer produces a probability for every
token in the vocabulary; generation samples one token, appends it, and repeats (**autoregressive** decoding). Models
are first **pretrained** on huge text corpora (learning language and facts), then **fine-tuned** on instruction
examples and aligned with human or AI feedback (**RLHF**, preference optimization) so they follow instructions and
refuse harmful requests. They have no live memory or database: what they "know" is statistical patterns in weights,
plus whatever you put in the prompt.

## Core Idea

```mermaid
flowchart LR
    T["text"] --> K["tokens"] --> E["embeddings + positions"] --> L["N transformer layers: self-attention + feed-forward"]
    L --> P["probabilities over the vocabulary"] --> S["sample next token"] --> A["append, repeat"]
    A --> L
```

The model only ever answers one question: "given this sequence, what token is likely next?" Chat, summarization, code
and tool calls are all that question asked repeatedly with the right context.

## Details

### Next-token prediction and attention, in miniature

```python
import math
from collections import Counter, defaultdict

corpus = "the cat sat on the mat . the cat ate . the dog sat on the log .".split()
bigrams = defaultdict(Counter)
for prev, nxt in zip(corpus, corpus[1:]):
    bigrams[prev][nxt] += 1                                # "training": count what follows what


def next_token_probs(prev):
    counts = bigrams[prev]
    total = sum(counts.values())
    return {tok: c / total for tok, c in counts.items()}


probs = next_token_probs("the")
assert probs == {"cat": 0.4, "mat": 0.2, "dog": 0.2, "log": 0.2}   # "the" was followed by cat twice in 5
assert max(probs, key=probs.get) == "cat"                  # most likely continuation of "the"


def generate(start, steps):                                # greedy autoregressive decoding
    out = [start]
    for _ in range(steps):
        p = next_token_probs(out[-1])
        out.append(max(p, key=p.get))
    return " ".join(out)


assert generate("the", 3) == "the cat sat on"


def softmax(xs):
    m = max(xs)
    exps = [math.exp(x - m) for x in xs]
    return [e / sum(exps) for e in exps]


def attention(query, keys, values):
    """Scaled dot-product attention for one query: weights = softmax(q . k / sqrt(d)); output = sum(w * v)."""
    d = len(query)
    scores = [sum(q * k for q, k in zip(query, key)) / math.sqrt(d) for key in keys]
    weights = softmax(scores)
    return weights, [sum(w * v[i] for w, v in zip(weights, values)) for i in range(len(values[0]))]


keys = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]               # three earlier tokens
values = [[10.0, 0.0], [0.0, 10.0], [5.0, 5.0]]
weights, out = attention([2.0, 0.0], keys, values)         # a query that "matches" key 0 and key 2
assert abs(sum(weights) - 1) < 1e-9
assert weights[0] > weights[1] and weights[2] > weights[1] # attends to similar tokens, ignores the dissimilar one
assert out[0] > out[1]                                     # so the output leans toward their values
```

A real model replaces bigram counts with billions of learned parameters and a context of thousands of tokens, and
runs many attention "heads" in parallel in every layer, but the loop is the same: score every possible next token,
pick one, repeat.

### The transformer in a few sentences

* **Embeddings** map each token id to a vector; **positional information** (learned, sinusoidal or rotary encodings)
  tells the model where each token sits, because attention itself ignores order.
* **Self-attention:** each position produces a query, a key and a value; attention weights are softmax(query · key /
  √d) over the earlier positions (a **causal mask** hides future tokens), and the output is the weighted sum of
  values. This is how "it" can be linked to the noun three sentences back.
* **Multi-head attention** runs several attentions with different learned projections; **feed-forward** layers then
  transform each position independently; residual connections and layer normalization keep deep stacks trainable.
* Attention compares every token with every other, so its cost grows with the **square of the context length**,
  which is why long contexts are expensive.
* At inference, a **KV cache** stores the keys and values of previous tokens so each new token costs one step, not a
  full recomputation.

### How a chat model is made

1. **Pretraining:** next-token prediction on trillions of tokens of web pages, books and code. The result is a base
   model that continues text but does not reliably follow instructions.
2. **Supervised fine-tuning (SFT):** train on curated instruction-and-response examples, including chat formats and
   tool calls.
3. **Preference alignment:** RLHF (a reward model trained on human comparisons, then reinforcement learning), or newer
   methods such as direct preference optimization and AI-feedback approaches, to make answers helpful, honest and
   harmless.
4. **Inference:** the deployed model receives a system prompt plus the conversation, and generates token by token.

### What follows from this

* The model has a **knowledge cutoff**: nothing after its training data, unless you supply it (RAG, tools).
* It can be **fluent and wrong** (hallucination), because likelihood is not truth.
* It is **stateless** between API calls: "memory" is whatever you send again in the context.
* It is **non-deterministic** unless sampling is made greedy, and even then not guaranteed across hardware.

## Interview Questions

### Q: How does an LLM generate text?

It tokenizes the input, runs it through the transformer to get a probability distribution over the next token, picks
one (greedily or by sampling), appends it to the input, and repeats until it emits a stop token or hits a length limit.
Every output token is one forward pass; the KV cache avoids recomputing earlier positions.

*Follow-ups:* why is output slower than input (input tokens are processed in parallel in one pass; output tokens are
generated one at a time).

### Q: What is self-attention, and why did transformers replace RNNs?

Self-attention lets every token build its representation by weighing all other tokens, using similarity between learned
queries and keys, so relationships at any distance are captured in one step. RNNs processed tokens sequentially,
struggled with long-range dependencies and could not be parallelized across positions during training; transformers
train in parallel on GPUs, which is what made models this large feasible.

*Follow-ups:* what does the √d scaling do (keeps dot products from growing with dimension, which would push softmax
into near one-hot outputs and tiny gradients).

### Q: Pretraining vs fine-tuning vs RLHF?

Pretraining teaches general language, knowledge and reasoning patterns from massive unlabeled text by next-token
prediction. Supervised fine-tuning teaches a format and behaviour (follow instructions, chat, call tools) from curated
examples. RLHF or other preference optimization tunes the model toward answers people prefer and away from harmful
ones, using comparisons rather than fixed answers.

*Follow-ups:* when would you fine-tune instead of prompting (a consistent style or format at scale, or a narrow task
where prompting plateaus; try prompting and RAG first, since they are cheaper and easier to update).

### Q: Why do LLMs hallucinate?

They are trained to produce plausible continuations, not to verify facts, and they have no built-in signal for "I do
not know". When the training data is thin, contradictory or out of date, the most likely-looking answer can be
invented, stated just as fluently. Grounding with retrieved sources, asking for citations, allowing "I don't know", and
validating outputs reduce it.

*Follow-ups:* see [Hallucination, Safety and Production Concerns](10_Production_and_Safety.md).

## Gotchas

* "The model remembers our last conversation" is the application resending history, not the model.
* Bigger context does not mean better use of it: models attend less reliably to information buried in the middle of
  very long prompts.
* Parameters are not knowledge you can query; you cannot "look up" a fact in the weights.

## Where I Used It

Several of my projects are LLM applications. [DevTrends](https://github.com/Surge77/DevTrends) runs an LLM layer across
Gemini, Groq and Mistral. [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) uses an LLM to review pull
request diffs. Citewise is a RAG system that answers from PDFs with page citations.

## Related

* [GenAI index](README.md)
* Next: [Tokens, Context Windows and Cost](02_Tokens_Context_and_Cost.md)

## Sources

Vaswani et al., "Attention Is All You Need" (2017). Jay Alammar, "The Illustrated Transformer". Ouyang et al.,
"Training language models to follow instructions with human feedback" (InstructGPT, 2022). Rafailov et al., "Direct
Preference Optimization" (2023). Andrej Karpathy, "Let's build GPT: from scratch, in code, spelled out" (2023).
