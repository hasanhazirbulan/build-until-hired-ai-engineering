# Common mistakes

- Generating expected labels from the implementation under test.
- Discarding failed or timed-out cases and inflating accuracy.
- Treating undefined metrics as 100%.
- Mixing unrelated benchmark versions or backends.
- Reporting only an aggregate instead of safety and per-suite evidence.
- Choosing thresholds after seeing results to force a passing release.
- Treating synthetic regression scores or successful protocol calls as production security.
- Silently replacing a missing model with an offline fallback.
