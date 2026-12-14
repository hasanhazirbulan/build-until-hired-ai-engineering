"""Bounded asynchronous collection of JSON documents from configured URLs."""

import argparse
import asyncio
import http.client
import json
import math
import sys
from dataclasses import asdict, dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

MAX_BYTES = 1_000_000
RETRY_STATUSES = {408, 429, 500, 502, 503, 504}


@dataclass(frozen=True)
class Result:
    url: str
    attempts: int
    data: object = None
    error: str | None = None


def reject_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")


def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("JSON number exceeds the finite numeric range.")
    return number


def fetch_json(url, timeout):
    """Read one bounded response with a socket timeout."""
    with urlopen(Request(url, headers={"Accept": "application/json"}), timeout=timeout) as response:
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("Response exceeds 1 MB.")
    return json.loads(body, parse_constant=reject_constant, parse_float=finite_float)


async def collect(urls, *, concurrency=4, retries=2, timeout=5, backoff=0.2, fetch=None):
    """Return one result per input URL, retaining input order and partial successes."""
    if type(concurrency) is not int or concurrency < 1:
        raise ValueError("concurrency must be a positive integer.")
    if type(retries) is not int or retries < 0:
        raise ValueError("retries must be a nonnegative integer.")
    if not math.isfinite(timeout) or timeout <= 0 or not math.isfinite(backoff) or backoff < 0:
        raise ValueError("timeout must be finite and positive, and backoff finite and nonnegative.")
    urls = tuple(urls)
    for url in urls:
        parsed = urlsplit(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError(f"Expected an HTTP(S) URL: {url!r}")
    fetch = fetch_json if fetch is None else fetch
    results = [None] * len(urls)
    pending = iter(enumerate(urls))

    async def worker():
        for index, url in pending:
            delay = min(backoff, 30)
            for attempt in range(1, retries + 2):
                try:
                    data = await asyncio.to_thread(fetch, url, timeout)
                except HTTPError as error:
                    error.close()
                    message, retry = f"HTTP {error.code}", error.code in RETRY_STATUSES
                except (URLError, TimeoutError, ConnectionError, http.client.HTTPException) as error:
                    message, retry = str(error), True
                except ValueError as error:
                    message, retry = str(error), False
                else:
                    results[index] = Result(url, attempt, data=data)
                    break
                if not retry or attempt > retries:
                    results[index] = Result(url, attempt, error=message or "Request failed.")
                    break
                await asyncio.sleep(delay)
                delay = min(delay * 2, 30)

    await asyncio.gather(*(worker() for _ in range(min(concurrency, len(urls)))))
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--timeout", type=float, default=5)
    args = parser.parse_args(argv)
    try:
        results = asyncio.run(collect(args.urls, concurrency=args.concurrency,
                                      retries=args.retries, timeout=args.timeout))
        print(json.dumps([asdict(result) for result in results], indent=2, allow_nan=False))
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return int(any(result.error is not None for result in results))


if __name__ == "__main__":
    sys.exit(main())
