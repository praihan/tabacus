"""Share an offline Chromium process across the viewer journeys."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import Browser, Page, sync_playwright


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as playwright, playwright.chromium.launch() as chromium:
        yield chromium


@pytest.fixture
def page(browser: Browser) -> Iterator[Page]:
    errors: list[str] = []
    page = browser.new_page(offline=True)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(3000)
    yield page
    page.close()
    assert not errors
