"""Tests for get_cpu_inventory.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestGetCpuInventory:

    @patch("redfish.redfish_client")
    def test_success_single_cpu(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        cpu_data = {
            "Id": "CPU1",
            "Name": "Processor 1",
            "TotalCores": 16,
            "TotalThreads": 32,
            "Manufacturer": "Intel",
            "Model": "Xeon Platinum 8360Y",
            "MaxSpeedMHz": 2400,
            "Socket": "CPU 1",
            "Status": {"State": "Enabled", "Health": "OK"},
        }
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Processors": {"@odata.id": "/redfish/v1/Systems/1/Processors"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1/Processors/CPU1"}]}),
            MockResponse(200, cpu_data),
        ]
        import get_cpu_inventory
        result = get_cpu_inventory.get_cpu_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        assert len(result["entries"]) == 1
        assert result["entries"][0]["TotalCores"] == 16
        assert result["entries"][0]["Manufacturer"] == "Intel"

    @patch("redfish.redfish_client")
    def test_success_multiple_cpus(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Processors": {"@odata.id": "/redfish/v1/Systems/1/Processors"}}),
            MockResponse(200, {
                "Members@odata.count": 2,
                "Members": [
                    {"@odata.id": "/redfish/v1/Systems/1/Processors/CPU1"},
                    {"@odata.id": "/redfish/v1/Systems/1/Processors/CPU2"},
                ],
            }),
            MockResponse(200, {"Id": "CPU1", "Name": "Processor 1", "TotalCores": 16}),
            MockResponse(200, {"Id": "CPU2", "Name": "Processor 2", "TotalCores": 24}),
        ]
        import get_cpu_inventory
        result = get_cpu_inventory.get_cpu_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        assert len(result["entries"]) == 2

    @patch("redfish.redfish_client")
    def test_processors_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Processors": {"@odata.id": "/redfish/v1/Systems/1/Processors"}}),
            MockResponse(500, {}),
        ]
        import get_cpu_inventory
        result = get_cpu_inventory.get_cpu_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_no_system_found(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 0, "Members": []}),
        ]
        import get_cpu_inventory
        result = get_cpu_inventory.get_cpu_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Connection refused")
        import get_cpu_inventory
        result = get_cpu_inventory.get_cpu_inventory("10.0.0.1", "admin", "wrong", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_system_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(404, {}),
        ]
        import get_cpu_inventory
        result = get_cpu_inventory.get_cpu_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_member_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"Processors": {"@odata.id": "/redfish/v1/Systems/1/Processors"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1/Processors/CPU1"}]}),
            MockResponse(500, {}),
        ]
        import get_cpu_inventory
        result = get_cpu_inventory.get_cpu_inventory("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False
