# Day 3 interview questions

1. **Why does sample variance divide by n−1?** Estimating the mean from the sample uses one degree of freedom. Under independent, identically distributed sampling from a population with finite variance, dividing by n−1 makes the usual sample variance unbiased.
2. **How does cosine compare with Euclidean distance?** Cosine compares directions. Euclidean distance measures coordinate separation and changes when the magnitude of either vector changes. For unit vectors, squared Euclidean distance equals twice one minus cosine similarity.
3. **When is feature scaling particularly important?** Distance-based models such as k-nearest neighbors are sensitive to feature units. A large-scale feature can dominate distance even if it carries relatively little signal.
4. **How do you test floating-point results?** Use tolerances for rounded quantities and test invariants such as symmetry and zero self-distance. Add specific cases for invalid inputs and zero-variance features.
