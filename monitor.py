import argparse
import csv
import json
import platform
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def load_targets(config_path: Path) -> list[dict]:
    if not config_path.exists():
        print(f"[ERROR] Config file not found: {config_path}")
        sys.exit(1)

    try:
        with config_path.open("r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        print(f"[ERROR] Invalid JSON in {config_path}: {exc}")
        sys.exit(1)

    if not isinstance(data, list) or not all(
        isinstance(item, dict) and "name" in item and "host" in item for item in data
    ):
        print("[ERROR] Config must be a JSON list of objects with 'name' and 'host'.")
        sys.exit(1)

    return data


def ping_host(host: str, timeout_ms: int = 1000) -> dict:
    is_windows = platform.system().lower() == "windows"
    if is_windows:
        cmd = ["ping", "-n", "1", "-w", str(timeout_ms), host]
    else:
        timeout_sec = max(1, timeout_ms // 1000)
        cmd = ["ping", "-c", "1", "-W", str(timeout_sec), host]

    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout

    # Di Windows, "Destination host unreachable" bisa tetap mengembalikan exit code 0,
    # sehingga keberadaan TTL dipakai untuk memastikan host benar-benar membalas.
    is_up = result.returncode == 0 and "ttl=" in output.lower()

    latency_ms = None
    if is_up:
        match = re.search(
            r"(?:time|waktu)[=<]\s*(\d+(?:\.\d+)?)\s*ms",
            output,
            re.IGNORECASE,
        )
        if match:
            latency_ms = float(match.group(1))

    return {
        "host": host,
        "status": "UP" if is_up else "DOWN",
        "latency_ms": latency_ms,
    }


def append_to_csv(log_path: Path, timestamp: str, name: str, result: dict) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = log_path.exists() and log_path.stat().st_size > 0

    with log_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "name", "host", "status", "latency_ms"])

        writer.writerow([
            timestamp,
            name,
            result["host"],
            result["status"],
            "" if result["latency_ms"] is None else result["latency_ms"],
        ])


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="NetWatch - Lightweight CLI tool for network uptime and latency monitoring."
    )
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        default=Path("targets.json"),
        help="Path to JSON target configuration file (default: targets.json)",
    )
    parser.add_argument(
        "-l",
        "--log",
        type=Path,
        default=Path("logs/uptime.csv"),
        help="Path to CSV output log file (default: logs/uptime.csv)",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=int,
        default=1000,
        help="Ping timeout in milliseconds (default: 1000)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    targets = load_targets(args.config)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"=== NetWatch Check [{timestamp}] ===\n")

    up_count = 0
    for target in targets:
        res = ping_host(target["host"], timeout_ms=args.timeout)
        if res["status"] == "UP":
            up_count += 1

        append_to_csv(args.log, timestamp, target["name"], res)

        latency_str = f"{res['latency_ms']} ms" if res["latency_ms"] is not None else "-"
        print(
            f"[{res['status']:4}] {target['name']:16} ({res['host']:15}) | Latency: {latency_str}"
        )

    print(f"\nSummary: {up_count}/{len(targets)} hosts UP | Logged to {args.log}")


if __name__ == "__main__":
    main()