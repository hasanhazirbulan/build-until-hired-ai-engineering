# Exercises and worked solutions

1. Find the mean and median of 22, 25, 28, and 30. **Solution:** The mean is 26.25 and the median is 26.5. Adding a very large observation moves the mean farther.
2. Predict what happens when the numeric conversion encounters `unknown`. **Solution:** It becomes missing. Conversion loss is recorded, and a later selected imputation may fill it.
3. Explain whether all exact duplicate records should be removed. **Solution:** Only remove them when the domain semantics allow it. Identical rows can represent separate events.
4. Explain why a type-preserving CSV loader keeps ID `001`. **Solution:** An identifier is read as a string, then converted only if the user selects a type conversion.
5. Interview practice: What does idempotency mean for this pipeline? **Answer:** Applying the same rules to its output leaves the resulting table unchanged. The engine checks stabilization before returning.
