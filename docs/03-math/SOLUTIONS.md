# Day 3 explained solutions

1. The mean is 4 and squared deviations sum to 8. Divide by 3 for population variance 8/3, or divide by 2 for sample variance 4. The population standard deviation is √(8/3), about 1.633.
2. Min–max returns `(0, 0.5, 1)`. The mean is 20 and the population standard deviation is √(200/3), giving z-scores approximately `(-1.225, 0, 1.225)`. A constant feature has zero range and zero standard deviation. Both implementations explicitly return zeros for it.
3. The dot product is 0, Euclidean distance is √5, and cosine similarity is 0. Scaling the second vector by 4 changes its length and the Euclidean distance becomes √65. Its direction is unchanged, so cosine similarity is still 0.
4. Using training bounds gives `(50 - 10) / (30 - 10) = 2`. The test value lies above the training range. Refitting on test data uses information unavailable in production. If clipping is part of the intended transform, define and test that behavior explicitly.
