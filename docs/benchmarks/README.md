# Benchmarks

| Script | Run from | Measures |
|---|---|---|
| `reply_latency.py` | `worker/`: `doppler run -- .venv/bin/python ../docs/benchmarks/reply_latency.py` | Embed, rank, LLM and translate latency per reply route (15 runs each). Excludes the DB read and the Twilio send. |
| `airbnb_import.rb` | `backend/`: `doppler run -- bin/rails runner ../docs/benchmarks/airbnb_import.rb` | Gemini extraction + `ImportPayload` validation per mock listing. Writes nothing. |

Neither script needs the database. Gemini's free tier allows 15 requests per minute, so `reply_latency.py` waits 4.5 s between LLM calls (outside the timed section) and takes about 4 minutes.

## Results (Dec 18, 2026 · `gemini-3.1-flash-lite` · local network)

```text
Components
Cohere query embed                     p50=    186 ms  p95=    266 ms  n=30
Rank + build_context (Python)          p50=      2 ms  p95=      3 ms  n=30
Gemini, knowledge path                 p50=    652 ms  p95=   1064 ms  n=15
Gemini, general path                   p50=    862 ms  p95=   1544 ms  n=15

End-to-end per route (excludes DB fetch + Twilio send)
Exact (same language)                  p50=    486 ms  p95=    550 ms  n=15
Exact (French -> translated)           p50=    705 ms  p95=    748 ms  n=15
Knowledge                              p50=    823 ms  p95=   1229 ms  n=15
General                                p50=   1028 ms  p95=   1735 ms  n=15

avg context bullets on knowledge path: 2.6
```

```text
room 1015859480213985901: 4.2s / 4.4s / 3.9s  listing_json=16KB  feature_rows=14–17  category_rows=2
room 882634791092609124:  3.5s / 3.5s / 3.9s  listing_json=12KB  feature_rows=12     category_rows=2
```
