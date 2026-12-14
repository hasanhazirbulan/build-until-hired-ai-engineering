# Implementation walkthrough

1. Begin with `main.create_app`. Identify where the default path is chosen and why importing the app leaves storage untouched until startup.
2. Follow the multipart request from `routers.upload` into the service. A chunk counter caps accepted CSV bytes at exactly 5,000,000. The generated UUID controls the storage path, while the sanitized basename is display metadata.
3. Follow the stage through the shared Day 01 parser and SQLite insert. Try a ragged input and verify that no metadata row or stored CSV survives.
4. Trace the profile and validation routes. The inspector and validator re-open the stored CSV. Explicit rules delegate to Day 02, while Pydantic describes the HTTP body.
5. Trace search through Day 04's `search_csv` to Day 03's distance functions. Check the feature order returned with the result before comparing scores.
6. Trace deletion through the reversible rename, SQL deletion, and file cleanup. Identify the window where a crash can leave a tombstone.

The API is intended for a trusted local client and one worker per storage directory. It has no authentication, quotas, crash reconciliation, or front-door request-body cap. Starlette can spool multipart data before the service checks the file size. Profiling and validation run in memory and may return large reports. The health endpoint checks liveness only.
