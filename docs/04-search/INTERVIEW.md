# Day 4 interview questions

1. **When would you pick cosine over Euclidean distance?** Pick cosine when direction is meaningful across magnitudes. Euclidean measures distance in feature units and works when coordinate separation expresses relevance.
2. **What does the heap save?** It limits ranking state and reduces selection work when k is small. Exact search still computes a score for each candidate.
3. **Why retain exact search alongside approximate search?** Exact results provide a reference set for measuring how many relevant nearest neighbors the approximate method retrieves at a chosen k.
4. **Why does feature order matter?** A vector's coordinates have positional meaning. Switching two coordinates can score unlike features against each other even if the vector length passes validation.
5. **What is one way to speed up repeat cosine queries?** Precompute normalized candidate vectors, normalize each query once, and rank by dot product. Define a zero-vector policy before indexing.
