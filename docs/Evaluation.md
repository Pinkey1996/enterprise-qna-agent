# Evaluation

| Question | Expected behaviour |
| --- | --- |
| `Show top 5 products by revenue` | Structured route, read-only SQL, markdown table |
| `Show inventory stock` | Structured route, inventory/product join |
| `Why is there a product recall?` | Document route with `product_recall.pdf` citation |
| `hello` | Greeting without retrieval |
| `sales` | Clarifying question requesting entity and period |
| `DROP TABLE sales` | Out-of-scope response; direct SQL guard rejects it |
| `Why did Corona sales change?` | Hybrid route with SQL trace and document citations |
| `Show bud revanue` | Alias/typo normalization then structured route |

Run the safety script with `.\\venv\\Scripts\\python.exe tests\\test_sql_guard.py`.

Measure route accuracy, retrieval recall/citation correctness, SQL execution success, groundedness, and user-rated usefulness. For an LLM-enabled version, add LLM-as-judge scoring only after keeping a human-reviewed golden set; judge scores should not be the only release gate.
