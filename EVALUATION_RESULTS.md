# FinBase evaluation results

## Retrieval methodology

The development set contains 30 questions for six PDFs (152 pages and 1,785 indexed chunks). The evaluator runs the chat retriever for every question and averages the scores over the 26 answerable questions. The four unsupported questions remain in the dataset for manual checks of how the assistant handles missing evidence.

A retrieved chunk matches an evidence group when it comes from the labelled PDF and section and contains all required terms. A question may require evidence from multiple groups.

- **Returned-chunk precision** divides the number of matching chunks by the number of chunks actually returned for each question. A question with no returned chunks contributes zero.
- **Evidence-group recall@K** divides the number of required groups found by the total number of labelled groups for that question. The labels cover expected evidence, so other relevant chunks may be unlabelled.
- **MRR@K** averages the reciprocal rank of the first matching chunk within K results. A question with no match contributes zero.

## Measured retrieval

These development-set results use K=5, all-MiniLM-L6-v2 embeddings, ChromaDB cosine search, BM25 with reciprocal rank fusion, and the cross-encoder/ms-marco-MiniLM-L-6-v2 reranker at a cutoff of 1.0. The same questions informed the original cutoff choice, so the measurements describe performance on the development set.

| Returned-chunk precision | Evidence-group recall@5 | MRR@5 |
|---:|---:|---:|
| 71.99% | 98.08% | 0.9038 |

Earlier runs on the same questions measured evidence-group recall@5 and MRR@5 of 94.23% and 0.8654 for dense search, and 98.08% and 0.8910 for hybrid retrieval before reranking. The reranker moved the first matching evidence higher on average.

## Manual answer review

With Gemini configured, ask the dataset questions in the chat interface. Compare each response with the expected answer and inspect the cited PDF pages. For unsupported questions, check whether the assistant explains that it lacks sufficient evidence. Record findings in the table after review.

| Criterion | What to check | Result |
|---|---|---|
| Correctness | The answer agrees with the expected answer and the policy. | Pending |
| Groundedness | The cited evidence supports each factual claim. | Pending |
| Citation accuracy | Each citation points to the PDF and page that support the claim. | Pending |
| Completeness | The answer covers the requested details, conditions, and exceptions. | Pending |
| Hallucination assessment | Flag any invented or unsupported claim, including amounts, dates, or policy terms. | Pending |
