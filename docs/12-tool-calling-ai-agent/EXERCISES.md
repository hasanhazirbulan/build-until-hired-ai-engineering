# Exercises — with answers and explanations

## 1. Select a tool
Which tool answers “Average of 4, 6, 8” and with which arguments?

**Answer:** statistics with values [4,6,8]. Mean is 6 and population variance is 8/3. The model should choose the tool, not guess the arithmetic.

## 2. Reject an unsafe plan
A model emits name=sql_report with report="DELETE FROM orders". Should it execute?

**Answer:** No. SQLArgs.report is a Literal of approved report names. The registry returns blocked before any database call.

## 3. Distinguish success from evidence
document_search returns status=insufficient_evidence inside an execution step marked ok. Is that contradictory?

**Answer:** No. The invocation ran correctly but did not find supporting evidence. Treat the domain status separately from execution status.

## 4. Bound the planner
Why reject four calls even if all are individually read-only?

**Answer:** The call budget constrains resource use and makes behavior predictable. A future interactive agent could use a larger explicit budget, but should never loop indefinitely.

## 5. Partial result
A two-step plan contains an unknown tool and a valid statistics call. Predict status.

**Answer:** partial. Preserve the successful result and the rejection reason without claiming the entire task succeeded.
