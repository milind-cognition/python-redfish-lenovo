"""Tests for get_power_state.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestGetPowerState:

    @patch("redfish.redfish_client")
    def test_success_returns_power_on(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"PowerState": "On"}),
        ]
        import get_power_state
        result = get_power_state.get_power_state("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        assert result["entries"][0]["PowerState"] == "On"
        obj.logout.assert_called()

    @patch("redfish.redfish_client")
    def test_success_returns_power_off(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"PowerState": "Off"}),
        ]
        import get_power_state
        result = get_power_state.get_power_state("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        assert result["entries"][0]["PowerState"] == "Off"

    @patch("redfish.redfish_client")
    def test_no_system_found(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 0, "Members": []}),
        ]
        import get_power_state
        result = get_power_state.get_power_state("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_system_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(500, {}),
        ]
        import get_power_state
        result = get_power_state.get_power_state("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False
        assert "Error code" in result["msg"]

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Connection refused")
        import get_power_state
        result = get_power_state.get_power_state("10.0.0.1", "admin", "wrong", "None")
        assert result["ret"] is False
        assert "username" in result["msg"].lower() or "password" in result["msg"].lower()
