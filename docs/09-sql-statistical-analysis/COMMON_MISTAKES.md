# Common mistakes

- Count line items as orders. Count distinct order IDs instead.
- Compute historical sales with current catalog prices. Use the price recorded on each order item.
- Sort equal revenue rows without a secondary key. Keep shared rank while defining deterministic display order.
- Interpret null month-over-month change as zero. Show that relative change is undefined when the denominator is zero.
- Treat observational correlation or a synthetic experiment as causal evidence. Interpret it within the design and assumptions.
