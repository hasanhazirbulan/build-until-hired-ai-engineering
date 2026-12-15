# Interview questions

| Question | Response to practice |
| --- | --- |
| Why parse identifiers as strings? | Preserve leading zeros and metadata until a user explicitly selects a conversion. |
| How can a quality score increase while missing cells increase? | The score combines percentages. A conversion can change an invalid value into a missing cell, while deduplication raises the uniqueness term. |
| When can forward fill be misleading? | When row order does not represent a valid sequence or crosses entity boundaries. |
| Where can cleaning leak information? | Global imputation and outlier statistics can use held-out records. Fit them on training data and apply the learned thresholds to other splits. |
