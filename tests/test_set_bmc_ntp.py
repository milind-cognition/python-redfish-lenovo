"""Tests for set_bmc_ntp.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestSetBmcNtp:

    @patch("redfish.redfish_client")
    def test_set_ntp_success(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Managers": {"@odata.id": "/redfish/v1/Managers"}}),
            MockResponse(200, {"Members": [{"@odata.id": "/redfish/v1/Managers/1"}]}),
            MockResponse(200, {"NetworkProtocol": {"@odata.id": "/redfish/v1/Managers/1/NetworkProtocol"}}),
            MockResponse(200, {"@odata.etag": "W/\"abc\"", "NTP": {}}),
        ]
        obj.patch.return_value = MockResponse(200, {})
        import set_bmc_ntp
        result = set_bmc_ntp.set_bmc_ntp("10.0.0.1", "admin", "pass", ["pool.ntp.org"], "1")
        assert result["ret"] is True
        obj.patch.assert_called_once()

    @patch("redfish.redfish_client")
    def test_too_many_ntp_servers(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Managers": {"@odata.id": "/redfish/v1/Managers"}}),
            MockResponse(200, {"Members": [{"@odata.id": "/redfish/v1/Managers/1"}]}),
            MockResponse(200, {"NetworkProtocol": {"@odata.id": "/redfish/v1/Managers/1/NetworkProtocol"}}),
        ]
        import set_bmc_ntp
        servers = ["ntp1.example.com", "ntp2.example.com", "ntp3.example.com",
                    "ntp4.example.com", "ntp5.example.com"]
        result = set_bmc_ntp.set_bmc_ntp("10.0.0.1", "admin", "pass", servers, "1")
        assert result["ret"] is False
        assert "up to 4" in result["msg"]

    @patch("redfish.redfish_client")
    def test_patch_failure(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Managers": {"@odata.id": "/redfish/v1/Managers"}}),
            MockResponse(200, {"Members": [{"@odata.id": "/redfish/v1/Managers/1"}]}),
            MockResponse(200, {"NetworkProtocol": {"@odata.id": "/redfish/v1/Managers/1/NetworkProtocol"}}),
            MockResponse(200, {"NTP": {}}),
        ]
        obj.patch.return_value = MockResponse(400, {
            "error": {"@Message.ExtendedInfo": [{"Message": "Invalid NTP server"}]}
        })
        import set_bmc_ntp
        result = set_bmc_ntp.set_bmc_ntp("10.0.0.1", "admin", "pass", ["bad.server"], "1")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.login.side_effect = Exception("Connection refused")
        import set_bmc_ntp
        result = set_bmc_ntp.set_bmc_ntp("10.0.0.1", "admin", "bad", ["pool.ntp.org"], "1")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_base_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.return_value = MockResponse(500, {})
        import set_bmc_ntp
        result = set_bmc_ntp.set_bmc_ntp("10.0.0.1", "admin", "pass", ["pool.ntp.org"], "1")
        assert result["ret"] is False
