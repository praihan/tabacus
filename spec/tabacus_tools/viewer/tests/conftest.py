"""Share an offline Chromium process across the viewer journeys."""

from collections.abc import Iterator
from contextlib import chdir

import pytest
from playwright.sync_api import Browser, Page, sync_playwright


@pytest.fixture(scope="session")
def browser(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Browser]:
    # Chromium writes debug.log in the driver's working directory on Windows.
    with chdir(tmp_path_factory.mktemp("viewer")):
        playwright = sync_playwright().start()
    try:
        with playwright.chromium.launch() as chromium:
            yield chromium
    finally:
        playwright.stop()


@pytest.fixture
def page(browser: Browser) -> Iterator[Page]:
    errors: list[str] = []
    page = browser.new_page(offline=True)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(3000)
    yield page
    page.close()
    assert not errors
