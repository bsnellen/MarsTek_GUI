import json
import unittest
from unittest.mock import patch

from marstek_soc import MarstekAPIError, get_soc


class FakeSocket:
    def __init__(self, response):
        self.response = response
        self.sent = None
        self.destination = None
        self.timeout = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return None

    def settimeout(self, timeout):
        self.timeout = timeout

    def connect(self, destination):
        self.destination = destination

    def send(self, payload):
        self.sent = payload
        return len(payload)

    def recv(self, size):
        return self.response


class MarstekSOCTests(unittest.TestCase):
    def call_with_response(self, response):
        fake_socket = FakeSocket(json.dumps(response).encode("utf-8"))
        with patch("marstek_soc.socket.socket", return_value=fake_socket):
            soc = get_soc("192.0.2.10", port=30000, timeout=1.5)
        return soc, fake_socket

    def test_get_soc_sends_battery_status_request(self):
        soc, fake_socket = self.call_with_response(
            {"id": 1, "src": "VenusC-test", "result": {"id": 0, "soc": 29}}
        )

        self.assertEqual(soc, 29.0)
        self.assertEqual(fake_socket.destination, ("192.0.2.10", 30000))
        self.assertEqual(fake_socket.timeout, 1.5)
        self.assertEqual(
            json.loads(fake_socket.sent.decode("utf-8")),
            {"id": 1, "method": "Bat.GetStatus", "params": {"id": 0}},
        )

    def test_get_soc_accepts_numeric_string(self):
        soc, _ = self.call_with_response(
            {"id": 1, "result": {"id": 0, "soc": "56"}}
        )

        self.assertEqual(soc, 56.0)

    def test_get_soc_raises_api_error(self):
        with self.assertRaisesRegex(MarstekAPIError, "Parse error.*-32700"):
            self.call_with_response(
                {"id": 1, "error": {"code": -32700, "message": "Parse error"}}
            )

    def test_get_soc_rejects_missing_soc(self):
        with self.assertRaisesRegex(MarstekAPIError, "did not include soc"):
            self.call_with_response({"id": 1, "result": {"id": 0}})


if __name__ == "__main__":
    unittest.main()
