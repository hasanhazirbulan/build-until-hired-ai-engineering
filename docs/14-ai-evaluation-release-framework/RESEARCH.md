# Research — Evaluation frameworks

1. [Python multiprocessing](https://docs.python.org/3/library/multiprocessing.html): Why use an isolated worker? **Answer:** A deadline can end the worker rather than waiting indefinitely for a stuck call. Process startup and cleanup cost time.
2. [GitHub Actions workflows](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows): How does the gate fail a CI run? **Answer:** A nonzero CLI exit makes the evaluation step fail; artifacts preserve evidence.
3. [Streamlit charts](https://docs.streamlit.io/develop/api-reference/charts/st.bar_chart): What is a dashboard's role? **Answer:** Explore measured results; the dashboard must not override release policy.
4. [Ollama structured output](https://docs.ollama.com/capabilities/structured-outputs): Why evaluate model quality separately? **Answer:** A schema constrains shape, not meaning or grounding; actual model behavior can differ from the offline implementation.

Read the benchmark labels, verify three examples manually, then compare the observed failures against expected behavior.
