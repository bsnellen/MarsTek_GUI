#!/usr/bin/env python3

import argparse
import json
import socket
import sys


class MarstekAPIError(RuntimeError):
    pass


def get_soc(host: str, port: int = 30000, timeout: float = 5.0) -> float:
    request = {
        "id": 1,
        "method": "Bat.GetStatus",
        "params": {"id": 0},
    }

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(timeout)
        sock.connect((host, port))
        sock.send(json.dumps(request).encode("utf-8"))
        response = json.loads(sock.recv(65535).decode("utf-8"))

    if not isinstance(response, dict):
        raise MarstekAPIError("Marstek API returned a non-object response")
    if response.get("id") != request["id"]:
        raise MarstekAPIError("Marstek API response ID does not match the request")
    if "error" in response:
        error = response["error"]
        if isinstance(error, dict):
            code = error.get("code", "unknown")
            message = error.get("message", "Marstek API error")
            raise MarstekAPIError(f"{message} (code {code})")
        raise MarstekAPIError("Marstek API returned an error")

    result = response.get("result")
    if not isinstance(result, dict) or "soc" not in result:
        raise MarstekAPIError("Bat.GetStatus response did not include soc")

    soc = result["soc"]
    if isinstance(soc, bool):
        raise MarstekAPIError(f"Invalid soc value: {soc!r}")
    try:
        return float(soc)
    except (TypeError, ValueError):
        raise MarstekAPIError(f"Invalid soc value: {soc!r}") from None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Get the state of charge from a Marstek battery."
    )
    parser.add_argument("host", help="IP address or hostname of the battery")
    parser.add_argument("--port", type=int, default=30000, help="Local API UDP port")
    parser.add_argument("--timeout", type=float, default=5.0, help="Response timeout in seconds")
    args = parser.parse_args()

    try:
        soc = get_soc(args.host, port=args.port, timeout=args.timeout)
    except (OSError, ValueError, MarstekAPIError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"{soc:g}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
