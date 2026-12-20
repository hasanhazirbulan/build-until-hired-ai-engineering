# Common mistakes

- Treating JSON as truthful. Validate types and source evidence separately.
- Normalizing unknown to an empty string. Use null so downstream consumers can distinguish missing.
- Retrying forever. Bound attempts and request duration.
- Claiming a local model was verified when only a mock ran. Record backend and actual evidence.
- Measuring a label parser on labels it was designed to read and extrapolating accuracy. Add a held-out corpus.
- Logging private vacancies or personal data. Keep fixtures synthetic and redact sensitive traces.
