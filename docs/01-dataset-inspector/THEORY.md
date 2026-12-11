# Day 1 · Theory

CSV cells arrive as text. Type inference asks which conversions succeed across the observed values. The inspector tries booleans, integers, and finite numbers before falling back to strings. Blank cells do not vote for a type.

A missing rate divides missing cells by all records. A class fraction divides a label count by the number of observed labels. For labels `yes, blank, no`, the missing rate is 1/3 and each observed class fraction is 1/2.

For exact duplicate counting, represent each normalized row as a tuple and subtract the number of distinct tuples from the number of records. A row repeated three times contributes two duplicates.

[Back to Day 1](README.md)
