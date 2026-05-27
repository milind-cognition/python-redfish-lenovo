"""Tests for get_event_subscriptions.py."""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))
from helpers import MockResponse


class TestGetEventSubscriptions:

    @patch("redfish.redfish_client")
    def test_success_with_subscriptions(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {
                "EventService": {"@odata.id": "/redfish/v1/EventService"},
            }),
            MockResponse(200, {
                "Subscriptions": {"@odata.id": "/redfish/v1/EventService/Subscriptions"},
            }),
            MockResponse(200, {
                "Members@odata.count": 1,
                "Members": [{"@odata.id": "/redfish/v1/EventService/Subscriptions/1"}],
                "Name": "Subscriptions Collection",
            }),
            MockResponse(200, {
                "Id": "1",
                "Destination": "https://example.com/events",
                "Protocol": "Redfish",
                "EventTypes": ["Alert"],
            }),
        ]
        import get_event_subscriptions
        result = get_event_subscriptions.get_event_subscriptions("10.0.0.1", "admin", "pass")
        assert result["ret"] is True
        assert len(result["entries"]["Members"]) == 1
        assert result["entries"]["Members"][0]["Destination"] == "https://example.com/events"

    @patch("redfish.redfish_client")
    def test_empty_subscriptions(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {
                "EventService": {"@odata.id": "/redfish/v1/EventService"},
            }),
            MockResponse(200, {
                "Subscriptions": {"@odata.id": "/redfish/v1/EventService/Subscriptions"},
            }),
            MockResponse(200, {
                "Members@odata.count": 0,
                "Members": [],
                "Name": "Subscriptions Collection",
            }),
        ]
        import get_event_subscriptions
        result = get_event_subscriptions.get_event_subscriptions("10.0.0.1", "admin", "pass")
        assert result["ret"] is True
        assert result["entries"]["Members"] == []

    @patch("redfish.redfish_client")
    def test_event_service_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.side_effect = [
            MockResponse(200, {
                "EventService": {"@odata.id": "/redfish/v1/EventService"},
            }),
            MockResponse(500, {}),
        ]
        import get_event_subscriptions
        result = get_event_subscriptions.get_event_subscriptions("10.0.0.1", "admin", "pass")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_login_failure(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.login.side_effect = Exception("Auth failed")
        import get_event_subscriptions
        result = get_event_subscriptions.get_event_subscriptions("10.0.0.1", "admin", "bad")
        assert result["ret"] is False

    @patch("redfish.redfish_client")
    def test_base_url_error(self, mock_client):
        obj = MagicMock()
        mock_client.return_value = obj
        obj.get.return_value = MockResponse(500, {})
        import get_event_subscriptions
        result = get_event_subscriptions.get_event_subscriptions("10.0.0.1", "admin", "pass")
        assert result["ret"] is False
