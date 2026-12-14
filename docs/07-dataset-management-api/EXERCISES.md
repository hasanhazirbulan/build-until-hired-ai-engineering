# Exercises

1. Upload a CSV containing a quoted newline and a second CSV with an unfinished quote. Predict status and stored row counts before testing.
2. Send a contract that requires `age` and sets its minimum to 18. Use a three-row dataset containing 17, a blank, and 21. Predict the response, then send the same contract with maximum 15.
3. Rank `a=[1,0]`, `b=[0,1]`, and `c=[2,0]` against `[1,0]` by both metrics. Check k=3 and explain tie-breaking.
4. Sketch a recovery test for an exception after the staged file has its final name but before SQLite metadata commits.
5. Fetch two offset pages while inserting a new row between requests. Propose what a cursor would encode.

[Worked solutions](SOLUTIONS.md)
