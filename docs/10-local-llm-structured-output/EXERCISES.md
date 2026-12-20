# Exercises — with answers and explanations

## 1. Identify missing fields
Given `Role: Backend Developer
Skills: Python, SQL`, predict title, company and skills.

**Answer:** title is Backend Developer; company is null; skills is ["Python", "SQL"]. Omitted evidence should remain unknown, not be filled by an assumption.

## 2. JSON is not enough
Would `{"skills":"Python"}` pass JobPosting validation?

**Answer:** No. It has missing required keys and the wrong type for skills. JSON syntax is valid, but the application contract is not.

## 3. Grounding
The input says Izmir and the model returns Berlin. What happens?

**Answer:** The source check rejects location. The engine sends bounded repair feedback and returns invalid_output if the model continues inventing values. No record escapes on failure.

## 4. False acceptance
The source says “Berlin is not an option.” The extractor returns Berlin. Will literal grounding catch it?

**Answer:** No, Berlin is a substring. This is a semantic attribution failure. Add evidence spans with field roles, negation cases and human-reviewed evaluation.

## 5. Compare backends
Why should the offline parser not silently run if Ollama fails?

**Answer:** Silent substitution masks outages and corrupts model evaluation. A model_unavailable result makes the operational failure explicit.
