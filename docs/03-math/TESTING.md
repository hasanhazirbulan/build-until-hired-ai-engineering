# Day 3 · Testing guide

Run `python3 -m unittest discover -s tests -p test_projects.py -v`. The math cases cover population and sample convention, constant vectors, finite inputs, unequal dimensions, orthogonality, and extreme cosine magnitudes.

Run `python3 -m ai_engineering math 10 20 30`. Verify mean 20, variance about 66.667, min–max `[0, 0.5, 1]`, and z-scores centered on zero. Compare rounded floating-point values with a tolerance.

[Back to Day 3](README.md)
