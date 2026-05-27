"""Tests for get_memory_inventory.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestGetMemoryInventory:

    @patch("redfish.redfish_client")
    def test_success_with_present_dimm(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        memory_data = {
            "Id": "DIMM1",
            "Name": "DIMM Slot 1",
            "CapacityMiB": 32768,
            "MemoryDeviceType": "DDR4",
            "OperatingSpeedMhz": 3200,
            "Status": {"State": "Enabled", "Health": "OK"},
            "MemoryLocation": {"Socket": 1, "Slot": 0},
        }
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Memory": {"@odata.id": "/redfish/v1/Systems/1/Memory"}}),
            MockResponse(200, {"Members": [{"@odata.id": "/redfish/v1/Systems/1/Memory/DIMM1"}]}),
            MockResponse(200, memory_data),
        ]
        import get_memory_inventory
        result = get_memory_inventory.get_memory_inventory("10.0.0.1", "admin", "pass", "None", None)
        assert result["ret"] is True
        assert len(result["entries"]) == 1
        assert result["entries"][0]["CapacityMiB"] == 32768

    @patch("redfish.redfish_client")
    def test_absent_dimm(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Memory": {"@odata.id": "/redfish/v1/Systems/1/Memory"}}),
            MockResponse(200, {"Members": [{"@odata.id": "/redfish/v1/Systems/1/Memory/DIMM1"}]}),
            MockResponse(200, {
                "Id": "DIMM1",
                "Name": "DIMM Slot 1",
                "Status": {"State": "Absent"},
                "MemoryLocation": {"Socket": 1, "Slot": 0},
            }),
        ]
        import get_memory_inventory
        result = get_memory_inventory.get_memory_inventory("10.0.0.1", "admin", "pass", "None", None)
        assert result["ret"] is True
        assert result["entries"][0]["Status"]["State"] == "Absent"

    @patch("redfish.redfish_client")
    def test_specific_member_id(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Memory": {"@odata.id": "/redfish/v1/Systems/1/Memory"}}),
            MockResponse(200, {
                "Members": [
                    {"@odata.id": "/redfish/v1/Systems/1/Memory/DIMM1"},
                    {"@odata.id": "/redfish/v1/Systems/1/Memory/DIMM2"},
                ],
            }),
            MockResponse(200, {
                "Id": "DIMM2",
                "Name": "DIMM Slot 2",
                "CapacityMiB": 16384,
                "Status": {"State": "Enabled", "Health": "OK"},
                "MemoryLocation": {"Socket": 1, "Slot": 1},
            }),
        ]
        import get_memory_inventory
        result = get_memory_inventory.get_memory_inventory("10.0.0.1", "admin", "pass", "None", 2)
        assert result["ret"] is True
        assert len(result["entries"]) == 1
        assert result["entries"][0]["Id"] == "DIMM2"

    @patch("redfish.redfish_client")
    def test_invalid_member_id(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Memory": {"@odata.id": "/redfish/v1/Systems/1/Memory"}}),
            MockResponse(200, {"Members": [{"@odata.id": "/redfish/v1/Systems/1/Memory/DIMM1"}]}),
        ]
        import get_memory_inventory
        result = get_memory_inventory.get_memory_inventory("10.0.0.1", "admin", "pass", "None", 5)
        assert result["ret"] is False
        assert "not valid" in result["msg"]

    @patch("redfish.redfish_client")
    def test_no_system_found(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 0, "Members": []}),
        ]
        import get_memory_inventory
        result = get_memory_inventory.get_memory_inventory("10.0.0.1", "admin", "pass", "None", None)
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Timeout")
        import get_memory_inventory
        result = get_memory_inventory.get_memory_inventory("10.0.0.1", "admin", "bad", "None", None)
        assert result["ret"] is False
