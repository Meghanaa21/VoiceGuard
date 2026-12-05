
import time
import csv
import statistics
import requests
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed

API_URL = "http://localhost:8000/api/v1/verify"

TOTAL_REQUESTS = 3000
CONCURRENCY = 100

RESULTS_FILE = Path(__file__).parent / "results.csv"


def send_request(index):
    payload = {
        "tenant_id": "demo",
        "call_id": f"benchmark-call-{index}",
        "event_id": f"benchmark-event-{index}",
        "agent_id": "benchmark-agent",
        "speaker": "agent",
        "text": "Your order will arrive within three business days.",
        "sequence": 1
    }

    start = time.perf_counter()

    try:
        response = requests.post(
            API_URL,
            json=payload,
            timeout=15
        )

        latency = (time.perf_counter() - start) * 1000

        return {
            "status": response.status_code,
            "latency": latency
        }

    except requests.RequestException as error:
        return {
            "status": "ERROR",
            "latency": None,
            "error": str(error)
        }


def percentile(values, p):
    values = sorted(values)
    index = max(0, int((p / 100) * len(values) + 0.999999) - 1)
    return values[min(index, len(values) - 1)]


def save_result(result):
    file_exists = RESULTS_FILE.exists()

    with RESULTS_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(result.keys())
        )

        if not file_exists or RESULTS_FILE.stat().st_size == 0:
            writer.writeheader()

        writer.writerow(result)


def main():
    results = []

    print("\n========== VOICEGUARD BENCHMARK ==========")
    print(f"Requests    : {TOTAL_REQUESTS}")
    print(f"Concurrency : {CONCURRENCY}")
    print("Starting...\n")

    start_time = time.perf_counter()

    with ThreadPoolExecutor(max_workers=CONCURRENCY) as executor:
        futures = [
            executor.submit(send_request, i)
            for i in range(TOTAL_REQUESTS)
        ]

        for future in as_completed(futures):
            results.append(future.result())

    total_time = time.perf_counter() - start_time

    successful = [
        r for r in results if r["status"] == 200
    ]

    failed = len(results) - len(successful)

    latencies = [
        r["latency"] for r in successful
        if r["latency"] is not None
    ]

    throughput = len(successful) / total_time

    print("============== RESULTS ==================")
    print(f"Total requests : {len(results)}")
    print(f"Successful     : {len(successful)}")
    print(f"Failed         : {failed}")
    print(f"Total time     : {total_time:.3f} seconds")
    print(f"Throughput     : {throughput:.2f} req/sec")

    if latencies:
        average = statistics.mean(latencies)
        p50 = percentile(latencies, 50)
        p95 = percentile(latencies, 95)
        p99 = percentile(latencies, 99)

        print(f"Average        : {average:.2f} ms")
        print(f"P50            : {p50:.2f} ms")
        print(f"P95            : {p95:.2f} ms")
        print(f"P99            : {p99:.2f} ms")

        record = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "requests": TOTAL_REQUESTS,
            "concurrency": CONCURRENCY,
            "successful": len(successful),
            "failed": failed,
            "duration_seconds": round(total_time, 4),
            "throughput_rps": round(throughput, 2),
            "average_latency_ms": round(average, 2),
            "p50_latency_ms": round(p50, 2),
            "p95_latency_ms": round(p95, 2),
            "p99_latency_ms": round(p99, 2)
        }

        save_result(record)
        print(f"\nResults saved to: {RESULTS_FILE}")

    else:
        print("No successful requests. Check the API.")

    print("==========================================\n")


if __name__ == "__main__":
    main()
