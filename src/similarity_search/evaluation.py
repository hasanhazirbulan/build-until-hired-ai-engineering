"""Set-based recall at k for binary relevance judgments."""


def recall_at_k(ranked_ids, relevant_ids, k):
    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer.")
    relevant = set(relevant_ids)
    if not relevant:
        raise ValueError("At least one relevant ID is required.")
    return len(set(ranked_ids[:k]) & relevant) / len(relevant)
