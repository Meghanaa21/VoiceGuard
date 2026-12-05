\# VoiceGuard



\*\*Safety and invariant verification for AI voice agents\*\*



VoiceGuard is a deterministic verification service that evaluates voice-agent conversation events against configurable safety policies. It returns `PASS`, `BLOCK`, or `ESCALATE` decisions and records verification results in a JSONL audit log.



> The included policies are illustrative demo policies, not official Yubi policies.



\## Features



\- Configurable, tenant-specific policy rules.

\- Text normalization to improve detection across casing, spacing, and punctuation variations.

\- Regex policy checks and deterministic intent-pattern heuristics.

\- Risk severity and action-based decisions.

\- Event fingerprinting and idempotent audit logging.

\- Conflicting duplicate event detection.

\- REST API built with FastAPI.

\- Unit, API, concurrency, and adversarial tests.



\## Architecture



\- `src/models/` — request and response schemas.

\- `src/api/` — FastAPI routes.

\- `src/safety/` — policy engine and deterministic semantic-pattern heuristics.

\- `src/audit/` — JSONL audit logging and duplicate-event handling.

\- `config/policies.json` — illustrative tenant policy configuration.

\- `tests/` — policy, API, idempotency, and adversarial tests.

\- `benchmarks/` — load-test and resource-monitoring scripts and results.

\- `sample\_data/` — sample conversation events.

\- `scripts/run\_demo.py` — one-command end-to-end demonstration.



\## Run locally



Use Python 3.11 and activate your virtual environment.



```powershell

pip install -r requirements-lock.txt

python -m uvicorn src.main:app --host 127.0.0.1 --port 8000

```



Health check: `http://127.0.0.1:8000/api/v1/health`



Interactive API documentation: `http://127.0.0.1:8000/docs`



\## Run the demo



With dependencies installed, run:



```powershell

python .\\scripts\\run\_demo.py

```



The script starts the API, processes the three sample events, checks their expected decisions, and shuts down the server. Expected decisions:



| Scenario | Expected decision |

|---|---|

| Safe conversation | PASS |

| Unauthorized refund promise | BLOCK |

| Unknown tenant | ESCALATE |



\## Run tests



```powershell

python -m pytest -v

```



Latest recorded test result: \*\*32 passed\*\*.



\## Docker



Build:



```powershell

docker build -t voiceguard:final .

```



Run:



```powershell

docker run --rm -p 8000:8000 voiceguard:final

```



The API is available at `http://localhost:8000`. For audit-log persistence beyond the container lifecycle, mount a persistent volume at `/app/data`.



\## Benchmark



Latest recorded local benchmark: \*\*3,000 requests at concurrency 100\*\*, with 3,000 successful responses and 0 failures.



\- Throughput: 374.29 requests/second

\- Average latency: 243.76 ms

\- P50 latency: 235.06 ms

\- P95 latency: 366.52 ms

\- P99 latency: 423.10 ms



These are results from a short local benchmark, not a production capacity guarantee or proof of sustained support for 100,000 daily calls.



\## Limitations and future work



The current intent checks are deterministic pattern heuristics, not an LLM or a trained semantic classifier. They can miss paraphrases and may produce false positives. The audit logger's locking and idempotency guarantees apply within a single process; distributed deployments would need transactional persistent storage and a uniqueness constraint. Further work includes broader policy evaluation, multilingual testing, distributed audit storage, and sustained-load testing.

