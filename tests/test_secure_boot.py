"""Tests for get_secure_boot_status.py and enable_secure_boot.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestGetSecureBootStatus:

    @patch("redfish.redfish_client")
    def test_success_secure_boot_enabled(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"SecureBoot": {"@odata.id": "/redfish/v1/Systems/1/SecureBoot"}}),
            MockResponse(200, {
                "SecureBootEnable": True,
                "SecureBootMode": "UserMode",
            }),
        ]
        import get_secure_boot_status
        result = get_secure_boot_status.get_secure_boot_status("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        assert result["entries"][0]["SecureBootEnable"] is True
        assert result["entries"][0]["SecureBootMode"] == "UserMode"

    @patch("redfish.redfish_client")
    def test_success_secure_boot_disabled(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"SecureBoot": {"@odata.id": "/redfish/v1/Systems/1/SecureBoot"}}),
            MockResponse(200, {
                "SecureBootEnable": False,
                "SecureBootMode": "SetupMode",
            }),
        ]
        import get_secure_boot_status
        result = get_secure_boot_status.get_secure_boot_status("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        assert result["entries"][0]["SecureBootEnable"] is False

    @patch("redfish.redfish_client")
    def test_not_supported(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"PowerState": "On"}),
        ]
        import get_secure_boot_status
        result = get_secure_boot_status.get_secure_boot_status("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False
        assert "Not support" in result["msg"]

    @patch("redfish.redfish_client")
    def test_secure_boot_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"SecureBoot": {"@odata.id": "/redfish/v1/Systems/1/SecureBoot"}}),
            MockResponse(500, {}),
        ]
        import get_secure_boot_status
        result = get_secure_boot_status.get_secure_boot_status("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Connection refused")
        import get_secure_boot_status
        result = get_secure_boot_status.get_secure_boot_status("10.0.0.1", "admin", "bad", "None")
        assert result["ret"] is False


class TestEnableSecureBoot:

    @patch("redfish.redfish_client")
    def test_enable_success(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {
                "SecureBoot": {"@odata.id": "/redfish/v1/Systems/1/SecureBoot"},
            }),
            MockResponse(200, {
                "@odata.etag": "W/\"12345\"",
                "SecureBootEnable": False,
            }),
        ]
        obj.patch.return_value = MockResponse(200, {})
        import enable_secure_boot
        result = enable_secure_boot.enable_secure_boot("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is True
        obj.patch.assert_called()

    @patch("redfish.redfish_client")
    def test_enable_failure(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {
                "SecureBoot": {"@odata.id": "/redfish/v1/Systems/1/SecureBoot"},
            }),
            MockResponse(200, {"SecureBootEnable": False}),
        ]
        obj.patch.return_value = MockResponse(400, {
            "error": {"@Message.ExtendedInfo": [{"Message": "Permission denied"}]}
        })
        import enable_secure_boot
        result = enable_secure_boot.enable_secure_boot("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_no_secure_boot_support(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {"PowerState": "On"}),
        ]
        import enable_secure_boot
        result = enable_secure_boot.enable_secure_boot("10.0.0.1", "admin", "pass", "None")
        assert result["ret"] is False
        assert "Not support" in result["msg"]

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Connection refused")
        import enable_secure_boot
        result = enable_secure_boot.enable_secure_boot("10.0.0.1", "admin", "bad", "None")
        assert result["ret"] is False
