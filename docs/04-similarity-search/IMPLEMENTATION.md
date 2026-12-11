# Day 4 · Implementation walkthrough

1. Trace numeric retrieval in [search.py](../../ai_engineering/search.py). Compare the ranking key for distance with the negated key for cosine.
2. Inspect [the synthetic banking dataset](../../data/banking_documents.json). Compute the count for the word card in one document.
3. Follow [the vectorizer](../../src/similarity_search/vectorizer.py) and [document engine](../../src/similarity_search/engine.py) to see how corpus-fit coordinates are reused.
4. Run `python3 -m examples.similarity_search_demo` and trace the two results against [recall evaluation](../../src/similarity_search/evaluation.py).

[Back to Day 4](README.md)
