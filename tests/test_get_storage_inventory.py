"""Tests for get_storage_inventory.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestGetStorageInventory:

    @patch("redfish.redfish_client")
    def test_success_with_drives(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Storage": {"@odata.id": "/redfish/v1/Systems/1/Storage"}}),
            MockResponse(200, {
                "Members": [{"@odata.id": "/redfish/v1/Systems/1/Storage/RAID1"}],
            }),
            MockResponse(200, {
                "Id": "RAID1",
                "Name": "RAID Controller",
                "Drives": [{"@odata.id": "/redfish/v1/Systems/1/Storage/RAID1/Drives/0"}],
                "Volumes": {"@odata.id": "/redfish/v1/Systems/1/Storage/RAID1/Volumes"},
                "StorageControllers@odata.count": 1,
                "StorageControllers": [
                    {"MemberId": "0", "Model": "RAID 930-8i", "FirmwareVersion": "4.680.00-8548",
                     "Status": {"State": "Enabled", "Health": "OK"}},
                ],
            }),
            MockResponse(200, {
                "Id": "Disk0",
                "Name": "SSD Drive",
                "CapacityBytes": 960000000000,
                "MediaType": "SSD",
                "Status": {"State": "Enabled", "Health": "OK"},
            }),
            MockResponse(200, {
                "Members": [{"@odata.id": "/redfish/v1/Systems/1/Storage/RAID1/Volumes/0"}],
            }),
            MockResponse(200, {
                "Id": "Vol0",
                "Name": "Volume 0",
                "RAIDType": "RAID1",
                "CapacityBytes": 480000000000,
            }),
        ]
        import get_storage_inventory
        result = get_storage_inventory.get_storage_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        assert len(result["entries"]) >= 1
        entry = result["entries"][0]
        assert entry["Id"] == "RAID1"
        assert len(entry["Drives"]) == 1
        assert len(entry["storage_controller"]) == 1

    @patch("redfish.redfish_client")
    def test_no_system_found(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 0, "Members": []}),
        ]
        import get_storage_inventory
        result = get_storage_inventory.get_storage_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Timeout")
        import get_storage_inventory
        result = get_storage_inventory.get_storage_inventory("10.0.0.1", "admin", "bad", "None")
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
        import get_storage_inventory
        result = get_storage_inventory.get_storage_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_storage_member_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Storage": {"@odata.id": "/redfish/v1/Systems/1/Storage"}}),
            MockResponse(200, {
                "Members": [{"@odata.id": "/redfish/v1/Systems/1/Storage/RAID1"}],
            }),
            MockResponse(500, {}),
        ]
        import get_storage_inventory
        result = get_storage_inventory.get_storage_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False
