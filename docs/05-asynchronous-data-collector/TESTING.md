# Day 05 · Testing

Run `python3 -m unittest discover -s tests -p test_collector.py -v`. The suite uses injected transports to cover retries, permanent errors, and ordered output. A barrier verifies two requests overlap without relying on timing comparisons. Separate parser tests cover malformed JSON, nonfinite values, and oversized responses. The local HTTP demo exercises real transport.

[Back to Day 05](README.md)
