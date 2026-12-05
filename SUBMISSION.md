# Submission Header: Problem 4 – AI Voice Agent Safety & Invariant Verification

Candidate Name: Vanjangi Meghana

Institution & Roll Identifier: VIT-AP University | 23BCE7143

GitHub Repository Link: https://github.com/Meghanaa21/VoiceGuard

Target Commit Hash: 4fad47f28e5a1eff64b8b6f6e666fbc4b82dbfe8

# VoiceGuard — Yubi Engineering Campus Challenge



## 1. Problem Definition



Autonomous voice agents can produce unsafe or unauthorized statements during customer interactions. VoiceGuard addresses the need to inspect conversation events, detect policy violations, and return auditable safety decisions.



## 2. Approach and Use Case



VoiceGuard accepts structured conversation events from existing voice agents. It evaluates agent messages against tenant-specific policies and deterministic intent-pattern heuristics, then returns `PASS`, `BLOCK`, or `ESCALATE`.



The included refund and credential policies are illustrative examples, not official Yubi policies.



## 3. User Interface



VoiceGuard exposes REST endpoints through FastAPI. Swagger UI at `/docs` provides an interactive interface for submitting events and inspecting verification results. A separate graphical dashboard is not included.



## 4. Architecture and Technical Approach



The system uses modular Python components:



- FastAPI handles event verification requests.

- Pydantic schemas validate incoming events.

- A policy engine applies configured regex rules and deterministic intent-pattern checks.

- A severity-based decision layer selects the final action.

- An audit logger stores results in JSONL format.



SHA-256 fingerprints identify event content. Repeated events with identical content return the original result; reuse of an event identity with different content returns HTTP 409.



## 5. Invariants, Concurrency and Edge Conditions



The implementation validates required fields, speaker values, and text length. It handles unknown tenants through escalation, normalizes text to improve resistance to casing and punctuation variations, and gives blocking decisions precedence over escalation.



A thread lock protects the in-process audit registry. Tests cover concurrent duplicate submissions and duplicate detection after logger restart. This is a single-process guarantee; distributed deployments require transactional storage and database-enforced uniqueness.



## 6. Empirical Benchmarks



The test suite recorded **32 passing tests** across policy, API, idempotency, concurrency, and adversarial cases.



The latest local load test processed 3,000 requests at concurrency 100:



- Successful requests: 3,000

- Failed requests: 0

- Throughput: 374.29 requests/second

- Average latency: 243.76 ms

- P50 / P95 / P99 latency: 235.06 / 366.52 / 423.10 ms



Four sampled high-load CPU observations averaged 109.47% container CPU; sampled memory averaged 38.05 MiB. These are limited local measurements, not sustained-load or production-capacity guarantees.

**Benchmark Environment:** Windows 11 Home Single Language (Version 25H2, Build 26200.9711), Intel Core i5-1155G7 @ 2.50 GHz, 16 GB RAM (3200 MT/s), Intel Iris Xe Graphics, Python 3.11.9. The benchmark client targets the VoiceGuard API at localhost:8000, which was exposed by a Docker container.

**Baseline Assumptions:** A short-duration load test of 3,000 HTTP requests using 100 concurrent worker threads. Results represent this local setup and are not production-capacity or sustained-load guarantees.

## 7. Trade-offs and Scalability



Deterministic rules provide explainability, repeatability, and low operational complexity. However, pattern-based intent checks can miss unseen paraphrases and produce false positives. The current logger is process-local, so horizontal scaling requires shared transactional storage. The benchmark is a short local burst and does not establish capacity for 100,000 daily calls.



## 8. AI Assistance Audit Log



## 8. AI Assistance Audit Log

**Tools Used:** ChatGPT (OpenAI) for implementation guidance, debugging, adversarial test design, API and architecture review, Docker integration, and submission documentation.

AI assistance was used to review policy enforcement logic, identify edge cases involving text normalization and policy violations, strengthen idempotency and concurrency testing, and improve reproducibility through Docker-based execution.

One flawed AI-assisted suggestion involved the Docker resource-monitoring script. The initial unit parser handled byte, KB, MB, and GB formats but did not correctly account for Docker's SI and IEC representations, such as kB, MiB, and GiB. This could produce incorrect resource measurements. The mismatch was identified during validation, and the parser was corrected to support the relevant unit formats.

AI-generated recommendations and changes were reviewed against the existing implementation. Regression tests, the sample-data demonstration, Docker execution, and quality checks were used to validate the final changes. The final implementation and reported benchmark results were verified locally.
