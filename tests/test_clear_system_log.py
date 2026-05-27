"""Tests for clear_system_log.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestClearSystemLog:

    @patch("redfish.redfish_client")
    def test_clear_system_log_success(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {
                "Systems": {"@odata.id": "/redfish/v1/Systems"},
                "Managers": {"@odata.id": "/redfish/v1/Managers"},
                "Chassis": {"@odata.id": "/redfish/v1/Chassis"},
            }),
            MockResponse(200, {
                "Members@odata.count": 1,
                "Members": [{"@odata.id": "/redfish/v1/Systems/1"}],
            }),
            MockResponse(200, {
                "LogServices": {"@odata.id": "/redfish/v1/Systems/1/LogServices"},
            }, text="has content"),
            MockResponse(200, {
                "Members": [{"@odata.id": "/redfish/v1/Systems/1/LogServices/Log1"}],
            }),
            MockResponse(200, {
                "Actions": {
                    "#LogService.ClearLog": {
                        "target": "/redfish/v1/Systems/1/LogServices/Log1/Actions/LogService.ClearLog"
                    }
                },
            }),
        ]
        obj.post.return_value = MockResponse(200, {})
        import clear_system_log
        result = clear_system_log.clear_system_log("10.0.0.1", "admin", "pass", "None", "system")
        assert result["ret"] is True

    @patch("redfish.redfish_client")
    def test_clear_manager_log_success(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {
                "Systems": {"@odata.id": "/redfish/v1/Systems"},
                "Managers": {"@odata.id": "/redfish/v1/Managers"},
                "Chassis": {"@odata.id": "/redfish/v1/Chassis"},
            }),
            MockResponse(200, {
                "Members@odata.count": 1,
                "Members": [{"@odata.id": "/redfish/v1/Managers/1"}],
            }),
            MockResponse(200, {
                "LogServices": {"@odata.id": "/redfish/v1/Managers/1/LogServices"},
            }, text="has content"),
            MockResponse(200, {
                "Members": [{"@odata.id": "/redfish/v1/Managers/1/LogServices/Log1"}],
            }),
            MockResponse(200, {
                "Actions": {
                    "#LogService.ClearLog": {
                        "target": "/redfish/v1/Managers/1/LogServices/Log1/Actions/LogService.ClearLog"
                    }
                },
            }),
        ]
        obj.post.return_value = MockResponse(200, {})
        import clear_system_log
        result = clear_system_log.clear_system_log("10.0.0.1", "admin", "pass", "None", "manager")
        assert result["ret"] is True

    @patch("redfish.redfish_client")
    def test_base_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.return_value = MockResponse(500, {})
        import clear_system_log
        result = clear_system_log.clear_system_log("10.0.0.1", "admin", "pass", "None", "system")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Connection refused")
        import clear_system_log
        result = clear_system_log.clear_system_log("10.0.0.1", "admin", "bad", "None", "system")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_no_log_services(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {
                "Systems": {"@odata.id": "/redfish/v1/Systems"},
                "Managers": {"@odata.id": "/redfish/v1/Managers"},
                "Chassis": {"@odata.id": "/redfish/v1/Chassis"},
            }),
            MockResponse(200, {
                "Members@odata.count": 1,
                "Members": [{"@odata.id": "/redfish/v1/Systems/1"}],
            }),
            MockResponse(200, {"PowerState": "On"}, text="has content"),
        ]
        import clear_system_log
        result = clear_system_log.clear_system_log("10.0.0.1", "admin", "pass", "None", "system")
        assert result["ret"] is False
