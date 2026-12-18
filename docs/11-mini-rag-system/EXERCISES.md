# Exercises with worked solutions

1. **Why overlap chunks?** Adjacent chunks share words so that a quotation spanning a boundary can survive in one chunk. Test several sizes and track how often near-duplicates occupy the top results.
2. **Why keep embedding models isolated?** Identically sized vectors from different encoders may inhabit incompatible spaces. The document's embedding key prevents mixed scoring.
3. **What happens when Ollama changes a quote?** Exact substring validation fails and the response abstains. Try this by changing one word in the mocked selection.
4. **When can threshold tuning hurt recall?** A higher cutoff rejects more candidates, including relevant paraphrases with lower scores. Evaluate supported and unsupported questions separately.
