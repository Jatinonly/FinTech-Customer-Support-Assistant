import json
import re
import sys
from pathlib import Path
from statistics import mean

from app.config import RERANK_THRESHOLD, TOP_K
from app.services.retriever import HybridRetriever
from app.services.vector_store import KnowledgeStore

DATASET = Path(__file__).with_name("test_questions.json")


def matches_evidence(chunk, group):
    section = re.match(r"Section (\d+(?:\.\d+)*)", chunk["section"], re.IGNORECASE)
    text = chunk["text"].lower()
    return (
        chunk["source"] == group["source"]
        and section is not None
        and section[1] in group["sections"]
        and all(term.lower() in text for term in group["terms"])
    )


def score_question(chunks, evidence, k):
    relevant_chunks = 0
    found_groups = set()
    reciprocal_rank = 0.0

    for rank, chunk in enumerate(chunks, start=1):
        matches = [index for index, group in enumerate(evidence) if matches_evidence(chunk, group)]
        if matches:
            relevant_chunks += 1
            if rank <= k:
                found_groups.update(matches)
                if reciprocal_rank == 0:
                    reciprocal_rank = 1 / rank

    returned_precision = relevant_chunks / len(chunks) if chunks else 0.0
    return returned_precision, len(found_groups) / len(evidence), reciprocal_rank


def main():
    questions = json.loads(DATASET.read_text(encoding="utf-8"))
    retriever = HybridRetriever(KnowledgeStore())
    scores = []

    print(f"FinBase retrieval evaluation (retrieval K={TOP_K}, reranker cutoff={RERANK_THRESHOLD:g})")
    print("  Returned-chunk precision = matching chunks / chunks returned (0 if none)")
    for number, case in enumerate(questions, start=1):
        chunks = retriever.search(case["question"])
        print(f"\n{number}. {case['question']}")
        if case["answerable"]:
            returned_precision, recall, reciprocal_rank = score_question(
                chunks, case["evidence"], TOP_K
            )
            scores.append((returned_precision, recall, reciprocal_rank))
            print(
                f"   Returned-chunk precision {returned_precision:.2%} | "
                f"Evidence-group recall@{TOP_K} {recall:.2%} | Reciprocal rank {reciprocal_rank:.4f}"
            )
        else:
            print("   Unsupported question. Excluded from retrieval scores.")

        if not chunks:
            print("   No chunks retrieved.")
        for rank, chunk in enumerate(chunks, start=1):
            print(f"   {rank}. {chunk['source']}, page {chunk['page']}, {chunk['section']}")

    returned_precisions, recall_scores, reciprocal_ranks = zip(*scores)
    print(f"\nAggregate over {len(scores)} answerable questions ({len(questions)} total)")
    print(f"  Returned-chunk precision: {mean(returned_precisions):.2%}")
    print(f"  Evidence-group recall@{TOP_K}:  {mean(recall_scores):.2%}")
    print(f"  MRR@{TOP_K}:                    {mean(reciprocal_ranks):.4f}")


if __name__ == "__main__":
    # keep rupee symbols printable in redirected windows output
    sys.stdout.reconfigure(errors="backslashreplace")
    main()
