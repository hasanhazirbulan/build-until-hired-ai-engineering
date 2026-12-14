# Interview preparation

| Question | Points to cover |
| --- | --- |
| Why split routers and services? | Routers own transport contracts. The service coordinates reusable analysis and consistency across storage adapters. |
| Why bind SQL values? | Placeholders pass values separately from the SQL syntax. The allowlisted query shape remains static. |
| Why return 200 for invalid data? | The contract evaluation ran successfully and produced a domain report. A malformed contract receives 422. |
| Can SQLite roll back a file rename? | Its transaction covers database changes. Rename compensation and crash reconciliation require application code. |
| How would you scale exact search? | Profile parse and scoring separately, cache validated vectors, and measure recall before introducing an approximate index. |
| Why use a temporary database in HTTP tests? | It gives realistic transactions and persistence while keeping tests isolated and repeatable. |

Practice a two-minute walkthrough of upload, profile, and delete. Explain one failure before file publication and one failure after publication.
