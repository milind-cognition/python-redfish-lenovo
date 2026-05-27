"""Tests for get_system_inventory.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestGetSystemInventory:

    @patch("redfish.redfish_client")
    def test_success_with_full_system_info(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        system_data = {
            "Status": {"State": "Enabled", "Health": "OK"},
            "HostName": "server01",
            "PowerState": "On",
            "Model": "ThinkSystem SR650",
            "Manufacturer": "Lenovo",
            "SystemType": "Physical",
            "SerialNumber": "ABC123",
            "UUID": "12345678-1234-1234-1234-123456789012",
            "BiosVersion": "IVE155A-2.90",
            "ProcessorSummary": {"Count": 2, "Model": "Intel Xeon"},
            "MemorySummary": {"TotalSystemMemoryGiB": 256},
            "EthernetInterfaces": {"@odata.id": "/redfish/v1/Systems/1/EthernetInterfaces"},
        }
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, system_data),
            MockResponse(200, {
                "Members@odata.count": 1,
                "Members": [{"@odata.id": "/redfish/v1/Systems/1/EthernetInterfaces/1"}],
            }),
            MockResponse(200, {"PermanentMACAddress": "AA:BB:CC:DD:EE:FF"}),
        ]
        import get_system_inventory
        result = get_system_inventory.get_system_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        entry = result["entries"][0]
        assert entry["Model"] == "ThinkSystem SR650"
        assert entry["PowerState"] == "On"
        assert entry["EtherNetInterfaces"][0]["PermanentMACAddress"] == "AA:BB:CC:DD:EE:FF"

    @patch("redfish.redfish_client")
    def test_success_with_oem_data(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        system_data = {
            "PowerState": "On",
            "Model": "ThinkSystem SR650",
            "Oem": {
                "Lenovo": {
                    "SystemStatus": "Normal",
                    "NumberOfReboots": 42,
                    "TotalPowerOnHours": 8760,
                }
            },
            "EthernetInterfaces": {"@odata.id": "/redfish/v1/Systems/1/EthernetInterfaces"},
        }
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, system_data),
            MockResponse(200, {"Members@odata.count": 0, "Members": []}),
        ]
        import get_system_inventory
        result = get_system_inventory.get_system_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        assert result["entries"][0]["Oem"]["Lenovo"]["NumberOfReboots"] == 42

    @patch("redfish.redfish_client")
    def test_no_system_found(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 0, "Members": []}),
        ]
        import get_system_inventory
        result = get_system_inventory.get_system_inventory("10.0.0.1", "admin", "pass", "None")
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
        import get_system_inventory
        result = get_system_inventory.get_system_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Connection refused")
        import get_system_inventory
        result = get_system_inventory.get_system_inventory("10.0.0.1", "admin", "bad", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_nic_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {
                "PowerState": "On",
                "EthernetInterfaces": {"@odata.id": "/redfish/v1/Systems/1/EthernetInterfaces"},
            }),
            MockResponse(500, {}),
        ]
        import get_system_inventory
        result = get_system_inventory.get_system_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False
