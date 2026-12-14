import io
import unittest
from threading import Barrier, Lock
from unittest.mock import patch
from urllib.error import HTTPError

from ai_engineering.collector import MAX_BYTES, collect, fetch_json


class CollectorTests(unittest.IsolatedAsyncioTestCase):
    async def test_order_retry_and_partial_success(self):
        urls = ["https://example.test/one", "https://example.test/two",
                "https://example.test/three"]
        attempts = {}

        def fake_fetch(url, timeout):
            attempts[url] = attempts.get(url, 0) + 1
            if url == urls[0] and attempts[url] == 1:
                raise TimeoutError("timed out")
            if url == urls[1]:
                raise HTTPError(url, 404, "missing", {}, None)
            return {"url": url}

        results = await collect(urls, fetch=fake_fetch, backoff=0, concurrency=2)
        self.assertEqual([item.url for item in results], urls)
        self.assertEqual([item.attempts for item in results], [2, 1, 1])
        self.assertEqual(results[1].error, "HTTP 404")
        self.assertEqual(results[0].data, {"url": urls[0]})
        self.assertIsNone(results[2].error)

    async def test_parallelism_is_bounded(self):
        barrier = Barrier(2)
        lock = Lock()
        active = peak = 0

        def fetch(url, timeout):
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(peak, active)
            try:
                barrier.wait(timeout=3)
                return {"url": url}
            finally:
                with lock:
                    active -= 1

        urls = [f"https://example.test/{index}" for index in range(4)]
        results = await collect(urls, concurrency=2, fetch=fetch)
        self.assertEqual(peak, 2)
        self.assertEqual([result.data["url"] for result in results], urls)

    async def test_retry_exhaustion(self):
        def unavailable(url, timeout):
            raise HTTPError(url, 503, "unavailable", {}, None)

        result, = await collect(["https://example.test"], fetch=unavailable, backoff=0)
        self.assertEqual((result.attempts, result.error), (3, "HTTP 503"))

    async def test_empty_and_invalid_arguments(self):
        self.assertEqual(await collect([]), [])
        for urls, options in ((["file:///tmp/sample"], []), ([], [("concurrency", 0)]),
                              ([], [("timeout", 0)]), ([], [("retries", -1)])):
            with self.subTest(urls=urls, options=options), self.assertRaises(ValueError):
                await collect(urls, **dict(options))

    def test_invalid_json_and_size_limit(self):
        for data in (b"not JSON", b"NaN", b"1e400", b" " * (MAX_BYTES + 1)):
            with self.subTest(size=len(data)), patch(
                "ai_engineering.collector.urlopen", return_value=io.BytesIO(data)
            ), self.assertRaises(ValueError):
                fetch_json("https://example.test", 1)
