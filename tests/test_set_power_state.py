"""Tests for set_power_state.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestSetPowerState:

    @patch("redfish.redfish_client")
    def test_force_off_success(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {
                "Actions": {
                    "#ComputerSystem.Reset": {
                        "target": "/redfish/v1/Systems/1/Actions/ComputerSystem.Reset"
                    }
                }
            }),
        ]
        obj.post.return_value = MockResponse(200, {})
        import set_power_state
        result = set_power_state.set_power_state("10.0.0.1", "admin", "pass", "None", "ForceOff")
        assert result["ret"] is True
        assert "ForceOff" in result["msg"]
        obj.post.assert_called_once()

    @patch("redfish.redfish_client")
    def test_graceful_restart_202(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {
                "Actions": {
                    "#ComputerSystem.Reset": {
                        "target": "/redfish/v1/Systems/1/Actions/ComputerSystem.Reset"
                    }
                }
            }),
        ]
        obj.post.return_value = MockResponse(202, {})
        import set_power_state
        result = set_power_state.set_power_state("10.0.0.1", "admin", "pass", "None", "GracefulRestart")
        assert result["ret"] is True

    @patch("redfish.redfish_client")
    def test_post_failure_returns_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 1, "Members": [{"@odata.id": "/redfish/v1/Systems/1"}]}),
            MockResponse(200, {
                "Actions": {
                    "#ComputerSystem.Reset": {
                        "target": "/redfish/v1/Systems/1/Actions/ComputerSystem.Reset"
                    }
                }
            }),
        ]
        obj.post.return_value = MockResponse(400, {
            "error": {"@Message.ExtendedInfo": [{"Message": "Invalid ResetType"}]}
        })
        import set_power_state
        result = set_power_state.set_power_state("10.0.0.1", "admin", "pass", "None", "BadType")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_no_system_found(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {"Systems": {"@odata.id": "/redfish/v1/Systems"}}),
            MockResponse(200, {"Members@odata.count": 0, "Members": []}),
        ]
        import set_power_state
        result = set_power_state.set_power_state("10.0.0.1", "admin", "pass", "None", "ForceOff")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        mock_client.side_effect = Exception("Connection refused")
        import set_power_state
        result = set_power_state.set_power_state("10.0.0.1", "admin", "wrong", "None", "ForceOff")
        assert result["ret"] is False


class TestAddParameter:

    def test_add_helpmessage(self):
        import set_power_state
        import lenovo_utils as utils
        parser = utils.create_common_parameter_list()
        set_power_state.add_helpmessage(parser)
        args = parser.parse_args(["-i", "10.0.0.1", "-u", "admin", "-p", "pass", "--resettype", "ForceOff"])
        assert args.resettype == "ForceOff"
