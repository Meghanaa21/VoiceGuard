# VoiceGuard

**Safety and Invariant Verification for AI Voice Agents**

VoiceGuard is a deterministic verification service designed to evaluate AI voice-agent conversation events against configurable safety policies. It returns `PASS`, `BLOCK`, or `ESCALATE` decisions and records verification results in a JSONL audit log.

> The included policies are illustrative demo policies, not official Yubi policies.

## Features

- Configurable, tenant-specific policy rules.
- Text normalization for casing, spacing, Unicode, and punctuation variations.
- Regex-based policy checks and deterministic intent-pattern heuristics.
- Severity-based safety decisions.
- Event fingerprinting and idempotent audit logging.
- Conflicting duplicate event detection.
- REST API built with FastAPI.
- Unit, API, concurrency, and adversarial tests.

## Project Architecture

```text
VoiceGuard/
├── src/
│   ├── api/              # FastAPI routes
│   ├── models/           # Request and response schemas
│   ├── safety/           # Policy and intent-pattern engines
│   ├── audit/            # Audit logging and idempotency
│   └── main.py           # Application entry point
├── config/
│   └── policies.json     # Tenant policy configuration
├── tests/                # Automated test suite
├── benchmarks/           # Load testing and resource monitoring
├── sample_data/          # Sample conversation events
├── scripts/
│   └── run_demo.py       # End-to-end demonstration
├── Dockerfile
├── requirements.txt
├── requirements-lock.txt
├── README.md
└── SUBMISSION.md
```

## Quick Start

Requirements: Python 3.11.

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install pinned dependencies:

```powershell
pip install -r requirements-lock.txt
```

## One-Command Demo

Run the complete demonstration:

```powershell
python .\scripts\run_demo.py
```

The script automatically:
1. Starts the FastAPI application.
2. Waits for the health endpoint.
3. Processes three sample conversation events.
4. Verifies the expected safety decisions.
5. Shuts down the API server.

Expected results:

| Scenario | Expected Decision |
|---|---|
| Safe conversation | PASS |
| Unauthorized refund promise | BLOCK |
| Unknown tenant | ESCALATE |

The demo completes automatically without manually starting the API server.

## Run the API Separately

```powershell
python -m uvicorn src.main:app --host 127.0.0.1 --port 8000
```

- Health endpoint: `http://127.0.0.1:8000/api/v1/health`
- Interactive API documentation: `http://127.0.0.1:8000/docs`
- Verification endpoint: `POST /api/v1/verify`

## Run Tests

```powershell
python -m pytest -v
```

Latest recorded result: **32 tests passed**.

The test suite covers policy enforcement, input validation, adversarial text variations, API behavior, duplicate events, and concurrent requests.

## Docker

Build the image:

```powershell
docker build -t voiceguard:final .
```

Run the container:

```powershell
docker run --rm -p 8000:8000 voiceguard:final
```

The API is available at `http://localhost:8000`.

For persistent audit logs, mount a Docker volume at `/app/data`.

## Performance Benchmark

Latest recorded local benchmark:

**3,000 requests at concurrency 100**

| Metric | Result |
|---|---:|
| Successful requests | 3,000 |
| Failed requests | 0 |
| Throughput | 374.29 requests/second |
| Average latency | 243.76 ms |
| P50 latency | 235.06 ms |
| P95 latency | 366.52 ms |
| P99 latency | 423.10 ms |

These results represent a short local benchmark, not a production capacity guarantee or proof of sustained support for 100,000 daily calls.

## Limitations and Future Work

The current intent checks use deterministic pattern heuristics rather than a trained semantic classifier or LLM. They may miss unseen paraphrases and produce false positives.

The audit logger provides process-local locking and idempotency. Distributed deployments would require shared transactional storage and database-enforced uniqueness.

Future improvements include broader policy evaluation, multilingual testing, distributed audit storage, and sustained-load benchmarking.

## Submission

See [SUBMISSION.md](SUBMISSION.md) for the technical report, architecture decisions, empirical results, limitations, and AI assistance audit log.