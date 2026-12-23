"""Shared test setup."""

from unittest.mock import patch

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Let Home Assistant load the integration from custom_components."""
    yield


@pytest.fixture(autouse=True)
def sun_is_up():
    """Daytime, whatever time the tests run at. A test about the night patches it itself."""
    with patch("custom_components.homesaldo.runtime.is_up", return_value=True):
        yield
