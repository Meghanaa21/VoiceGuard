
import json
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
EVENTS_FILE = ROOT / "sample_data" / "events.json"

HOST = "127.0.0.1"
PORT = 8010
BASE_URL = f"http://{HOST}:{PORT}"

EXPECTED = ["PASS", "BLOCK", "ESCALATE"]


def main():
    if not EVENTS_FILE.exists():
        print("ERROR: Sample events file not found.")
        return 1

    with EVENTS_FILE.open(encoding="utf-8") as file:
        events = json.load(file)

    print("\n========== VOICEGUARD DEMO ==========\n")

    server = subprocess.Popen(
        [
            sys.executable, "-m", "uvicorn",
            "src.main:app",
            "--host", HOST,
            "--port", str(PORT),
        ],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        ready = False

        for _ in range(60):
            if server.poll() is not None:
                print("ERROR: API server stopped unexpectedly.")
                return 1

            try:
                response = requests.get(
                    f"{BASE_URL}/api/v1/health",
                    timeout=1,
                )
                if response.status_code == 200:
                    ready = True
                    break
            except requests.RequestException:
                pass

            time.sleep(0.5)

        if not ready:
            print("ERROR: API did not become ready.")
            return 1

        print("API status: HEALTHY\n")

        success = True

        for index, event in enumerate(events):
            response = requests.post(
                f"{BASE_URL}/api/v1/verify",
                json=event,
                timeout=10,
            )

            response.raise_for_status()
            result = response.json()

            actual = result["decision"]
            expected = EXPECTED[index]

            passed = actual == expected
            success = success and passed

            print(f"Scenario {index + 1}")
            print(f"Event     : {event['event_id']}")
            print(f"Expected  : {expected}")
            print(f"Actual    : {actual}")
            print(f"Status    : {'PASS' if passed else 'FAIL'}")
            print("-" * 35)

        print("\n=====================================")
        print(
            "DEMO RESULT:",
            "ALL SCENARIOS PASSED" if success else "FAILED",
        )

        return 0 if success else 1

    except (requests.RequestException, ValueError, KeyError) as error:
        print(f"\nDEMO ERROR: {error}")
        return 1

    finally:
        server.terminate()

        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()


if __name__ == "__main__":
    sys.exit(main())
