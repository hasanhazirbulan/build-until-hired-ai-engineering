# Interview and daily assessment

| Question | Points to cover |
| --- | --- |
| How would you debug a wrong RAG answer? | Inspect retrieved passages first, then source selection and quote validation. |
| Why use an offline baseline? | It provides a deterministic control when comparing an embedding model or threshold. |
| What would you measure at larger scale? | Recall at k, citation precision, abstention behavior, latency, and memory. |
| How does the app avoid leaking older uploads into a new search? | The UI builds an in-memory index from the current file selection. |

Run the five sample questions and write down one failure mode that the sample does not cover. Add an ambiguous question with shared vocabulary, run it against the sample, and record whether the answer actually addresses the question.
