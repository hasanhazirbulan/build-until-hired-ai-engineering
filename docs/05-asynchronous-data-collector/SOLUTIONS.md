# Day 05 · Worked solutions

1. Three attempts. Two retries follow the initial request.
2. The worker records a one-attempt error, then takes its next URL. Other workers keep their own results.
3. The delays are 0.2, 0.4, 0.8, and 1.6 seconds. Each delay is capped at 30 seconds.
4. Return bytes such as `b'{'` from the local handler. JSON decoding fails and the collector records one failed attempt with an error.

[Back to Day 05](README.md)
