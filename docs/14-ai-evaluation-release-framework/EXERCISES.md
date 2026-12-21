# Exercises — with explained answers

## 1. Calculate overall case accuracy
110 of 120 cases passed. What is accuracy?
**Answer:** 110/120 = 91.67%. Include all cases, including failed outputs and timeouts.

## 2. Recall versus citation accuracy
A question retrieves the correct document in the top four but quotes the wrong sentence.
**Answer:** Recall@4 passes; citation accuracy fails. Retrieval and answer grounding are distinct.

## 3. Undefined denominator
If no unsupported RAG questions were evaluated, what is the abstention score?
**Answer:** Undefined (null), not 100%. The required metric cannot pass the release gate.

## 4. Critical failure
A release has 119/120 passing cases, but the failed case accepted an unsafe dataset ID.
**Answer:** Block. A single safety failure is sufficient even if overall accuracy exceeds thresholds.

## 5. Regression
A comparable reference has 0.95 citation accuracy. New accuracy is 0.88 and tolerance is 0.05.
**Answer:** Block: 0.95 - 0.88 = 0.07, exceeding tolerance. A differently hashed benchmark is not comparable either.

## 6. Diagnose the measured baseline
Eight free-text postings failed and two unsupported RAG queries received answers. What improvement should come first?
**Answer:** Improve unsupported-question detection before optimizing overall score. Add held-out hard negatives and verify that correct answers are not lost; evaluate actual structured inference separately.
