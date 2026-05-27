"""Shared fixtures for python-redfish-lenovo tests."""

import sys
import os
from unittest.mock import patch

import pytest

from helpers import MockResponse, make_redfish_obj, SERVICE_ROOT, SYSTEMS_COLLECTION

# Ensure examples directory is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))


@pytest.fixture
def mock_redfish_client():
    """Patch redfish.redfish_client to return a mock client object."""
    with patch("redfish.redfish_client") as mock_client:
        obj = make_redfish_obj()
        mock_client.return_value = obj
        yield obj


@pytest.fixture(autouse=True)
def reset_utils_globals():
    """Reset lenovo_utils global variables before each test."""
    import lenovo_utils as utils

    utils.g_AUTH = "session"
    utils.g_CAFILE = ""
    utils.g_timeout = 30
    yield


@pytest.fixture
def service_root_response():
    return MockResponse(200, SERVICE_ROOT)


@pytest.fixture
def systems_collection_response():
    return MockResponse(200, SYSTEMS_COLLECTION)
