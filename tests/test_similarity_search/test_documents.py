import unittest

from src.similarity_search import Document, DocumentSearch
from src.similarity_search.evaluation import recall_at_k
from src.similarity_search.vectorizer import fit, transform


class DocumentSearchTests(unittest.TestCase):
    def test_vectorization(self):
        vocabulary = fit(["Debit card", "card transfer"])
        self.assertEqual(vocabulary, ("card", "debit", "transfer"))
        self.assertEqual(transform("CARD, card unknown!", vocabulary), (2, 0, 0))

    def test_ranking_and_unknown_query(self):
        engine = DocumentSearch([Document("b", "card debit"),
                                 Document("a", "card debit"), Document("c", "transfer")])
        self.assertEqual([item.id for item in engine.search("card", 2)], ["a", "b"])
        self.assertEqual(engine.search("unknown"), [])
        with self.assertRaises(ValueError):
            engine.search("card", 0)

    def test_invalid_corpus(self):
        for documents in ([], [Document("a", "...")],
                          [Document("a", "card"), Document("a", "transfer")]):
            with self.subTest(documents=documents), self.assertRaises(ValueError):
                DocumentSearch(documents)

    def test_recall(self):
        self.assertEqual(recall_at_k(["a", "c", "b"], {"a", "b"}, 2), 0.5)
        with self.assertRaises(ValueError):
            recall_at_k(["a"], set(), 1)
