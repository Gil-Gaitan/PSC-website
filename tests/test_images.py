"""Screenshots stay small, hold their space while loading, and are cached for a day."""

from pathlib import Path

import pytest

from app import app
from content.apps_data import APPS
from content.projects_data import PROJECTS

SCREENSHOTS = [entry for entry in APPS + PROJECTS if entry.get("screenshot")]
MAX_BYTES = 200_000


@pytest.fixture
def client():
    return app.test_client()


@pytest.mark.parametrize("entry", SCREENSHOTS, ids=lambda entry: entry["name"])
def test_screenshot_is_small_and_has_a_size(entry):
    path = Path(app.static_folder) / entry["screenshot"].removeprefix("/static/")
    assert path.stat().st_size <= MAX_BYTES
    assert len(entry["screenshot_size"]) == 2


def test_images_are_cached_for_a_day(client):
    response = client.get(SCREENSHOTS[0]["screenshot"])
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "public, max-age=86400"


@pytest.mark.parametrize("path", ["/static/css/styles.css", "/static/images/missing.png"])
def test_other_responses_are_not(client, path):
    assert "max-age=86400" not in client.get(path).headers.get("Cache-Control", "")
