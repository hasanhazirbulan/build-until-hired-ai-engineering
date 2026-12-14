# Research

1. Trace validation from multipart parsing to UploadFile to the service's byte counter. Explain where a reverse proxy request limit would protect resources earlier. [FastAPI request files](https://fastapi.tiangolo.com/tutorial/request-files/)
2. Inspect `/openapi.json` and identify the multipart form field, JSON responses, and implicit 422 entries. Compare how a generated client would send profile arguments versus validation rules. [OpenAPI specification](https://spec.openapis.org/oas/latest.html)
3. Propose a snapshot or cursor strategy for pagination while other clients upload datasets. Explain why stable ordering alone cannot keep offset pages stable across requests. [SQLite SELECT](https://www.sqlite.org/lang_select.html)
4. Compare transaction rollback to application-level file compensation. Sketch recovery rules for a staged upload and an interrupted delete. [SQLite transactions](https://www.sqlite.org/lang_transaction.html)
