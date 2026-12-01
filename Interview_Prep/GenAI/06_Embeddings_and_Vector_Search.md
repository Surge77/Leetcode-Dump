# Embeddings and Vector Search

**Subject:** GenAI and LLM Fundamentals · **Status:** Draft · **Asked by:** product

## One-Minute Answer

An **embedding** is a fixed-length vector of numbers (often a few hundred to a few thousand dimensions) produced by an
embedding model so that texts with similar **meaning** end up close together: "refund policy" and "how do I get my money
back" are near each other even with no words in common. Similarity is usually **cosine similarity** (the angle between
vectors; equal to the dot product when vectors are normalized). **Vector search** finds the stored vectors nearest to a
query vector. Exact search compares against everything (fine for thousands of vectors); at millions, **approximate
nearest neighbour (ANN)** indexes such as **HNSW** (a navigable graph) or **IVF** (clustered lists) trade a little recall
for huge speedups. Vector databases (pgvector, Pinecone, Qdrant, Weaviate, Chroma) store vectors with metadata for
filtering. Embeddings power semantic search, RAG, deduplication, clustering and recommendations.

## Core Idea

```text
"How do I get my money back?"  --embed-->  [0.12, -0.40, 0.88, ...]   query vector
                                                  |
                    nearest neighbours by cosine similarity (illustrative scores)
                                                  v
   0.91  "Refunds are issued within 7 days of a return."
   0.47  "Orders ship within 2 business days."
   0.08  "Our office is in Pune."
```

## Details

### Cosine similarity and exact k-NN, checked

```python
import math


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def normalize(v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]


# Hand-made 3-d "embeddings": dimensions loosely mean (money, shipping, location).
docs = {
    "Refunds are issued within 7 days of a return.": [0.9, 0.2, 0.0],
    "Orders ship within 2 business days.": [0.1, 0.9, 0.1],
    "Our office is in Pune.": [0.0, 0.1, 0.95],
}
query = [0.85, 0.1, 0.05]                                    # "How do I get my money back?"

ranked = sorted(docs, key=lambda d: cosine(query, docs[d]), reverse=True)
assert ranked[0].startswith("Refunds") and ranked[-1].startswith("Our office")

a, b = [3.0, 4.0], [6.0, 8.0]
assert abs(cosine(a, b) - 1.0) < 1e-12                       # same direction, different length: identical meaning
na, nb = normalize(a), normalize(b)
assert abs(sum(x * y for x, y in zip(na, nb)) - cosine(a, b)) < 1e-12   # normalized: dot product == cosine


def top_k(query, vectors, k):
    """Exact nearest neighbours: O(n x d) per query, fine for thousands of vectors."""
    return sorted(vectors, key=lambda name: -cosine(query, vectors[name]))[:k]


assert len(top_k(query, docs, 2)) == 2
```

Real embeddings come from a model, have hundreds of dimensions, and are not individually interpretable; the toy axes
above only make the geometry visible.

### Choosing and using embeddings

* **Use the same model** for documents and queries; vectors from different models are not comparable. Re-embed
  everything when you change models.
* **What you embed matters:** chunks of a few hundred tokens with a little overlap, titles and headings included;
  whole documents blur into an average.
* **Dimensions and cost:** more dimensions can capture more nuance but cost storage and search time; some models allow
  shortening vectors.
* **Metrics:** cosine for most text models; dot product when vectors are normalized (equivalent); Euclidean distance
  for some models. Use what the model card recommends.

### Indexes at scale

| Approach | How | Trade-off |
|---|---|---|
| Flat (exact) | Compare the query with every vector | Perfect recall, O(n) per query |
| HNSW | Multi-layer proximity graph; greedy walk from a coarse layer down to the fine one | Very fast, high recall, more memory, slower inserts |
| IVF | Cluster vectors (k-means); search only the nearest clusters | Smaller memory, recall depends on how many clusters you probe |
| Product quantization | Compress vectors into short codes | Much less memory, some accuracy loss |

Combine vector search with **metadata filters** (tenant, language, date) and, for exact terms such as product codes or
names, with **keyword search** (BM25): hybrid retrieval, covered in [RAG](07_RAG.md).

## Interview Questions

### Q: What is an embedding, and why are similar texts close together?

A dense vector produced by a model trained so that semantically related inputs get nearby vectors (for example by
pulling matching question-answer pairs together and pushing unrelated pairs apart). Distance in that space reflects
meaning rather than shared words, which is why paraphrases match.

*Follow-ups:* can you embed images and text together (yes, multimodal models such as CLIP place images and captions in
one space).

### Q: Cosine similarity vs dot product vs Euclidean distance?

Cosine similarity measures the angle between vectors, ignoring length, which suits text embeddings. The dot product also
grows with vector length; for normalized vectors it equals cosine similarity and is cheaper. Euclidean distance measures
straight-line distance and, on normalized vectors, ranks the same as cosine. Use the metric the embedding model was
trained for.

*Follow-ups:* why normalize vectors at insert time (so a fast dot product can replace cosine at query time).

### Q: How does approximate nearest neighbour search work, and why is it needed?

Exact search compares the query with every stored vector, which is too slow for millions of vectors at low latency. ANN
indexes avoid most comparisons: HNSW builds a layered graph where each vector links to near neighbours and search greedily
walks toward the query; IVF clusters vectors and searches only nearby clusters. They return almost the true nearest
neighbours (recall around 95-99%) far faster, tuned by parameters that trade speed for recall.

*Follow-ups:* when is pgvector enough (millions of vectors with an HNSW index, plus the benefit of joins and transactions
next to your relational data).

## Gotchas

* Mixing embeddings from two models in one index silently ruins search quality.
* Semantic search misses exact identifiers (order numbers, error codes); add keyword search.
* Similarity is not relevance: a near-duplicate of the question is not necessarily the answer.
* Re-embedding a large corpus is a migration; plan for it when changing models.

## Where I Used It

Citewise, my document Q&A project, runs hybrid search: embeddings plus BM25 merged by rank, then a cross-encoder
reranker. Its documented scaling path is ANN indexes, metadata filters and asynchronous ingestion. Atelier uses local
Chroma with local embeddings.

## Related

* [GenAI index](README.md)
* Previous: [Structured Output and Tool Use](05_Structured_Output_and_Tool_Use.md)
* Next: [Retrieval-Augmented Generation (RAG)](07_RAG.md)
* [System Design: Blob Storage, CDNs and Search](../System_Design/09_Storage_CDN_Search.md) for inverted indexes.

## Sources

Mikolov et al., "Efficient Estimation of Word Representations in Vector Space" (word2vec, 2013). Reimers and Gurevych,
"Sentence-BERT" (2019). Malkov and Yashunin, "Efficient and robust approximate nearest neighbor search using Hierarchical
Navigable Small World graphs" (HNSW, 2016). pgvector documentation (index types and distance operators).
