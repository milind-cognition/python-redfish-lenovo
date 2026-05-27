"""Shared test helpers for python-redfish-lenovo tests."""

from unittest.mock import MagicMock


class MockResponse:
    """Simulates a Redfish REST response."""

    def __init__(self, status, json_data=None, text=""):
        self.status = status
        self.dict = json_data or {}
        self.text = text or str(json_data)


def make_redfish_obj():
    """Return a MagicMock that behaves like a redfish client object."""
    obj = MagicMock()
    obj.get = MagicMock()
    obj.post = MagicMock()
    obj.patch = MagicMock()
    obj.delete = MagicMock()
    obj.login = MagicMock()
    obj.logout = MagicMock()
    return obj


SERVICE_ROOT = {
    "Systems": {"@odata.id": "/redfish/v1/Systems"},
    "Chassis": {"@odata.id": "/redfish/v1/Chassis"},
    "Managers": {"@odata.id": "/redfish/v1/Managers"},
    "UpdateService": {"@odata.id": "/redfish/v1/UpdateService"},
    "AccountService": {"@odata.id": "/redfish/v1/AccountService"},
    "SessionService": {"@odata.id": "/redfish/v1/SessionService"},
    "EventService": {"@odata.id": "/redfish/v1/EventService"},
}

SYSTEMS_COLLECTION = {
    "Members@odata.count": 1,
    "Members": [{"@odata.id": "/redfish/v1/Systems/1"}],
}
