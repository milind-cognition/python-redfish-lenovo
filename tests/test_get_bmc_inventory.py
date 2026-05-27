"""Tests for get_bmc_inventory.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestGetBmcInventory:

    @patch("redfish.redfish_client")
    def test_success_with_network_protocol(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        manager_data = {
            "FirmwareVersion": "2.90",
            "Model": "XCC",
            "DateTime": "2024-01-01T12:00:00Z",
            "DateTimeLocalOffset": "+00:00",
            "NetworkProtocol": {"@odata.id": "/redfish/v1/Managers/1/NetworkProtocol"},
        }
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Links": {"ManagedBy": [{"@odata.id": "/redfish/v1/Managers/1"}]}}),
            MockResponse(200, manager_data),
            MockResponse(200, {
                "FQDN": "server.example.com",
                "HostName": "server01",
                "HTTPS": {"Port": 443, "ProtocolEnabled": True},
            }),
        ]
        import get_bmc_inventory
        result = get_bmc_inventory.get_bmc_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        entry = result["entries"][0]
        assert entry["FirmwareVersion"] == "2.90"
        assert entry["Model"] == "XCC"
        assert entry["FQDN"] == "server.example.com"

    @patch("redfish.redfish_client")
    def test_no_system_found(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 0, "Members": []}),
        ]
        import get_bmc_inventory
        result = get_bmc_inventory.get_bmc_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_manager_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Links": {"ManagedBy": [{"@odata.id": "/redfish/v1/Managers/1"}]}}),
            MockResponse(500, {}),
        ]
        import get_bmc_inventory
        result = get_bmc_inventory.get_bmc_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Timeout")
        import get_bmc_inventory
        result = get_bmc_inventory.get_bmc_inventory("10.0.0.1", "admin", "bad", "None")
        assert result["ret"] is False
