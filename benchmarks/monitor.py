
import csv
import subprocess
import time
import re
from pathlib import Path
from datetime import datetime, timezone

CONTAINER_NAME = "voiceguard"
SAMPLE_INTERVAL = 0.5

OUTPUT_FILE = Path(__file__).parent / "resource_results.csv"

FIELDS = [
    "timestamp_utc",
    "cpu_percent",
    "memory_usage_mib",
    "memory_limit_mib",
    "memory_percent",
    "network_input",
    "network_output",
    "block_input",
    "block_output",
    "pids"
]



def parse_bytes(value):
    """Convert Docker memory units into MiB."""

    value = value.strip()

    match = re.fullmatch(
        r"([\d.]+)\s*([KMGT]?i?B)",
        value,
        re.IGNORECASE
    )

    if not match:
        raise ValueError(f"Unsupported Docker size: {value}")

    number = float(match.group(1))
    unit = match.group(2).lower()

    multipliers = {
        "b": 1,
        "kb": 1000,
        "mb": 1000 ** 2,
        "gb": 1000 ** 3,
        "tb": 1000 ** 4,
        "kib": 1024,
        "mib": 1024 ** 2,
        "gib": 1024 ** 3,
        "tib": 1024 ** 4,
    }

    return number * multipliers[unit] / (1024 ** 2)



def get_container_stats():
    command = [
        "docker",
        "stats",
        CONTAINER_NAME,
        "--no-stream",
        "--format",
        "{{.CPUPerc}},{{.MemUsage}},{{.MemPerc}},"
        "{{.NetIO}},{{.BlockIO}},{{.PIDs}}"
    ]

    output = subprocess.check_output(
        command,
        text=True,
        timeout=5
    ).strip()

    parts = output.split(",")

    cpu = float(parts[0].replace("%", ""))

    memory_used, memory_limit = [
        parse_bytes(x) for x in parts[1].split("/")
    ]

    memory_percent = float(parts[2].replace("%", ""))

    net_in, net_out = [
        parse_bytes(x) for x in parts[3].split("/")
    ]

    block_in, block_out = [
        parse_bytes(x) for x in parts[4].split("/")
    ]

    pids = int(parts[5])

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "cpu_percent": cpu,
        "memory_usage_mib": round(memory_used, 2),
        "memory_limit_mib": round(memory_limit, 2),
        "memory_percent": memory_percent,
        "network_input": round(net_in, 2),
        "network_output": round(net_out, 2),
        "block_input": round(block_in, 2),
        "block_output": round(block_out, 2),
        "pids": pids
    }


def main():
    print("VoiceGuard resource monitoring started.")
    print("Press Ctrl+C to stop.\n")

    file_exists = OUTPUT_FILE.exists() and OUTPUT_FILE.stat().st_size > 0

    with OUTPUT_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)

        if not file_exists:
            writer.writeheader()

        try:
            while True:
                stats = get_container_stats()
                writer.writerow(stats)
                file.flush()

                print(
                    f"CPU: {stats['cpu_percent']:.2f}% | "
                    f"Memory: {stats['memory_usage_mib']:.2f} MiB | "
                    f"PIDs: {stats['pids']}"
                )

                time.sleep(SAMPLE_INTERVAL)

        except KeyboardInterrupt:
            print("\nMonitoring stopped.")
            print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
