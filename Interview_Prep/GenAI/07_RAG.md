# Retrieval-Augmented Generation (RAG)

**Subject:** GenAI and LLM Fundamentals · **Status:** Draft · **Asked by:** product

## One-Minute Answer

RAG answers questions from **your** data by retrieving relevant passages at query time and putting them in the prompt,
instead of relying on what the model memorized. **Ingestion:** parse documents, split them into **chunks** (a few
hundred tokens with some overlap, respecting structure such as headings and pages), embed the chunks, and store vectors
plus text and metadata. **Query:** optionally rewrite the question, **retrieve** candidates with vector search plus
keyword search (**hybrid**), **rerank** them with a stronger model, build a prompt that tells the model to answer only
from the passages and **cite** them, then generate. RAG keeps answers current, grounded and attributable without
retraining. Most failures are retrieval failures, so you evaluate retrieval (did the right chunk come back?) separately
from generation (was the answer faithful to it?).

## Core Idea

```mermaid
flowchart LR
    subgraph Ingest["Ingestion (offline)"]
        D["Documents"] --> P["Parse"] --> C["Chunk"] --> E["Embed"] --> V[("Vector + keyword index, metadata")]
    end
    subgraph Query["Query (online)"]
        Q["Question"] --> R["Retrieve: vector + BM25"] --> F["Fuse + rerank top k"] --> G["Prompt: answer only from passages, cite"] --> A["Answer + citations"]
    end
    V --> R
```

## Details

### Chunking, fusion, refusal and retrieval metrics, checked

```python
def chunk(words, size, overlap):
    """Fixed-size chunks with overlap, so a fact spanning a boundary appears whole in some chunk."""
    step, out = size - overlap, []
    for start in range(0, max(len(words) - overlap, 1), step):
        out.append(words[start:start + size])
    return out


text = [f"w{i}" for i in range(10)]
chunks = chunk(text, size=4, overlap=1)
assert chunks == [["w0", "w1", "w2", "w3"], ["w3", "w4", "w5", "w6"], ["w6", "w7", "w8", "w9"]]


def reciprocal_rank_fusion(*rankings, k=60):
    """Merge ranked lists from different retrievers using ranks only (scores are not comparable)."""
    scores = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            scores[doc] = scores.get(doc, 0) + 1 / (k + rank)
    return sorted(scores, key=lambda d: -scores[d])


vector_hits = ["refund-policy", "returns-faq", "shipping"]
keyword_hits = ["order-A17-refund", "refund-policy", "returns-faq"]   # BM25 finds the exact order id
fused = reciprocal_rank_fusion(vector_hits, keyword_hits)
assert fused[0] == "refund-policy"                       # ranked well by both retrievers
assert "order-A17-refund" in fused[:3]                   # the keyword-only hit survives fusion


def answer_or_refuse(passages, min_score=0.5):
    """Refuse before calling the LLM when retrieval found nothing relevant enough."""
    good = [p for p in passages if p["score"] >= min_score]
    return {"action": "generate", "context": good} if good else {"action": "refuse", "reply": "I don't know."}


assert answer_or_refuse([{"id": 1, "score": 0.31}])["action"] == "refuse"
assert answer_or_refuse([{"id": 1, "score": 0.82}])["action"] == "generate"


def hit_at_k(results, relevant, k):
    return sum(any(doc in rel for doc in res[:k]) for res, rel in zip(results, relevant)) / len(results)


def mrr(results, relevant):
    total = 0.0
    for res, rel in zip(results, relevant):
        total += next((1 / i for i, doc in enumerate(res, start=1) if doc in rel), 0.0)
    return total / len(results)


results = [["a", "b"], ["c", "d"], ["e", "f"]]           # what the retriever returned for three test questions
relevant = [{"a"}, {"d"}, {"x"}]                          # what it should have returned
assert round(hit_at_k(results, relevant, 1), 2) == 0.33 and round(hit_at_k(results, relevant, 2), 2) == 0.67
assert mrr(results, relevant) == (1 + 0.5 + 0) / 3
```

### Where RAG systems fail, and the fixes

| Failure | Symptom | Fix |
|---|---|---|
| Bad chunking | Answers miss context split across chunks; tables broken | Structure-aware chunking (headings, pages), overlap, keep tables whole, add titles to chunks |
| Semantic-only retrieval | Exact codes, names or numbers not found | Hybrid search (BM25 + vectors) with rank fusion |
| Too many weak passages | Model distracted, cost up | Rerank (cross-encoder) and keep a small top k |
| Nothing relevant retrieved | Confident invented answer | Score threshold and refusal before generation |
| Answer not supported by passages | Hallucinated details, wrong citations | Instruct "only from passages", require citations, check faithfulness in evals |
| Stale or duplicate data | Contradictory answers | Incremental re-ingestion, dedup, document versions in metadata |
| Access control | Users see documents they should not | Filter by user permissions at retrieval time, never only in the prompt |

### Beyond the basic pipeline

* **Query rewriting:** expand abbreviations, resolve "it" from chat history, or split multi-part questions.
* **Parent-child retrieval:** match on small chunks, send the surrounding larger section to the model.
* **Citations:** pass chunk ids and page numbers, ask the model to cite them, and verify cited ids exist.
* **Long context vs RAG:** stuffing whole documents into a long context works for small, stable corpora; RAG scales,
  costs less per query, supports permissions and stays current.
* **Agentic retrieval:** let the model issue several searches as tool calls when one query is not enough.

## Interview Questions

### Q: Explain RAG and why you would use it instead of fine-tuning.

RAG retrieves relevant passages from your data at query time and gives them to the model as context, so answers reflect
current, private information and can cite their sources. Fine-tuning changes model weights; it is good for behaviour
and style but poor at injecting facts, expensive to update, and cannot cite. For knowledge that changes or must be
traceable, RAG is the default; fine-tuning complements it for format or tone.

*Follow-ups:* what does RAG not fix (reasoning errors, or questions whose answers are not in the corpus).

### Q: How do you choose a chunking strategy?

Match chunks to how answers appear in the documents: a few hundred tokens with 10-20% overlap is a starting point;
respect structure (sections, headings, pages, list items) instead of cutting mid-sentence; keep tables and code blocks
intact; prepend the document title or section path so each chunk stands alone. Then measure retrieval hit rate on real
questions and adjust.

*Follow-ups:* why not one chunk per document (embeddings average everything and retrieval gets imprecise; the context
fills with irrelevant text).

### Q: What is hybrid search, and why rerank?

Hybrid search combines vector search (meaning) with keyword search such as BM25 (exact terms like error codes and names)
and merges the lists, commonly with reciprocal rank fusion, which uses ranks because the two scores are not comparable.
A reranker (a cross-encoder reading the query and each candidate together) then reorders the top candidates far more
accurately than embedding similarity, so only the best few go to the LLM.

*Follow-ups:* why not rerank everything (cross-encoders are slow; rerank only the top 20-100 from cheap retrieval).

### Q: How do you evaluate a RAG system?

Separately for each stage. Retrieval: a labelled set of questions with their relevant chunks, measured with hit rate at
k, recall at k and MRR. Generation: faithfulness (is every claim supported by the retrieved passages), answer
correctness and relevance, citation accuracy, and correct refusals when the answer is absent, judged by people or an
LLM judge calibrated against people. Run the set on every change.

*Follow-ups:* see [Evaluating LLM Systems](09_Evaluation.md).

## Gotchas

* Putting permission rules in the prompt instead of filtering retrieval leaks documents.
* Retrieval quality capped at "top 3" hides that the right chunk was ranked 4th; measure recall at larger k too.
* Embedding PDFs without cleaning headers, footers and hyphenation pollutes every chunk.
* An LLM will happily answer from irrelevant passages unless told to refuse, and checked.

## Where I Used It

Citewise, my "answers from your PDFs, with the page to prove it" project, is a full RAG pipeline:
* sentence-based chunking that never crosses a page;
* hybrid search with embeddings and BM25 merged by rank, then a cross-encoder reranker;
* refusal decided before the LLM call;
* evaluation with hit@1, MRR and faithfulness.

## Related

* [GenAI index](README.md)
* Previous: [Embeddings and Vector Search](06_Embeddings_and_Vector_Search.md)
* Next: [Agents](08_Agents.md)

## Sources

Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (2020). Cormack, Clarke and Büttcher,
"Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods" (2009). Robertson and Zaragoza, "The
Probabilistic Relevance Framework: BM25 and Beyond" (2009). Anthropic, "Introducing Contextual Retrieval" (2024).
