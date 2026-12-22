import platform
import re
import subprocess
from datetime import datetime

TARGETS = [
    {"name": "Google DNS", "host": "8.8.8.8"},
    {"name": "Cloudflare DNS", "host": "1.1.1.1"},
    {"name": "Localhost", "host": "127.0.0.1"},
    {"name": "RFC 5737 Test", "host": "192.0.2.1"},
]


def ping_host(host: str, timeout_ms: int = 1000) -> dict:
    is_windows = platform.system().lower() == "windows"
    if is_windows:
        cmd = ["ping", "-n", "1", "-w", str(timeout_ms), host]
    else:
        timeout_sec = max(1, timeout_ms // 1000)
        cmd = ["ping", "-c", "1", "-W", str(timeout_sec), host]

    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout

    # Di Windows, ping "Destination host unreachable" tetap bisa mengembalikan exit code 0,
    # jadi kita verifikasi keberadaan TTL untuk memastikan paket benar-benar dibalas.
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


def main():
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"=== NetWatch Check [{timestamp}] ===\n")

    for target in TARGETS:
        res = ping_host(target["host"])
        latency_str = f"{res['latency_ms']} ms" if res["latency_ms"] is not None else "-"
        print(
            f"[{res['status']:4}] {target['name']:16} ({res['host']:15}) | Latency: {latency_str}"
        )


if __name__ == "__main__":
    main()