# Day 4 · Testing guide

Run `python3 -m unittest discover -s tests -v`. [Day 4 tests](../../tests/test_similarity_search/) exercise vector rankings, ties, invalid coordinates, empty numeric input, tokenization, unknown query tokens, invalid corpora, and recall.

Run the numeric examples in the README to verify that the leading ID changes with the metric. Run the banking demo to verify `card-freeze` and `card-replace` appear in the top two and recall at 2 is 1.0 for that single labeled query.

[Back to Day 4](README.md)
