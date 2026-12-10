# Day 2 interview questions

1. **Where should validation happen in a training pipeline?** At ingestion to detect broken data contracts, with downstream checks for assumptions specific to feature generation or model inputs.
2. **Why report structured error codes?** Automation can group issues by field and rule, count failures, and attach pointers to records independently of human-readable wording.
3. **Why validate schema definitions first?** A typo such as `minimum` should fail when loading the contract. Otherwise data might appear valid because the intended check never ran.
4. **What does uniqueness cost?** A set gives average constant-time membership checks and uses space proportional to distinct values. A database uniqueness constraint can transfer that state out of the validator.
