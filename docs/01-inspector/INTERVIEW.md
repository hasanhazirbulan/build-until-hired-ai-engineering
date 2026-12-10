# Day 1 interview questions

1. **Why parse CSV with a library?** Quoting can protect delimiters and preserve line breaks inside fields. Splitting on commas loses that information.
2. **When might inferred integer types be misleading?** Postal codes and customer IDs can contain only digits while representing categories. Converting them can erase leading zeros and impose a meaningless numerical order.
3. **How would you handle a 100 GB file?** Stream records and aggregate what fits in memory. For exact distinct counts, use partitioning or a disk-backed store. Use a sketch if a bounded approximation meets the requirements.
4. **What can hide behind 99% accuracy?** If 99% of examples are negative, always predicting negative reaches 99% accuracy with zero positive recall. Compare against that baseline and inspect the confusion matrix.
