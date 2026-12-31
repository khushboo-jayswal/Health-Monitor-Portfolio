"""Unit tests for the endpoint monitoring engine."""

import unittest
from unittest.mock import Mock, patch

import requests

from monitor import check_endpoint


class CheckEndpointTests(unittest.TestCase):
    def test_invalid_url_returns_config_error(self):
        result = check_endpoint({"name": "Invalid", "url": "not-a-url"})
        self.assertEqual(result["status"], "CONFIG_ERROR")
        self.assertIsNone(result["http_status"])

    @patch("monitor.requests.get")
    def test_successful_endpoint_returns_up(self, mock_get):
        response = Mock()
        response.status_code = 200
        mock_get.return_value = response

        result = check_endpoint({"name": "Example", "url": "https://example.com"})

        self.assertEqual(result["status"], "UP")
        self.assertEqual(result["http_status"], 200)
        self.assertIsNotNone(result["response_time_ms"])

    @patch("monitor.requests.get")
    def test_server_error_returns_down(self, mock_get):
        response = Mock()
        response.status_code = 503
        mock_get.return_value = response

        result = check_endpoint({"name": "Example", "url": "https://example.com"})

        self.assertEqual(result["status"], "DOWN")
        self.assertEqual(result["http_status"], 503)

    @patch("monitor.requests.get", side_effect=requests.exceptions.Timeout)
    def test_timeout_returns_down(self, mock_get):
        result = check_endpoint({"name": "Slow", "url": "https://example.com"}, 2)

        self.assertEqual(result["status"], "DOWN")
        self.assertIn("timed out", result["error"].lower())


if __name__ == "__main__":
    unittest.main()
