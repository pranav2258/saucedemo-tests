import pytest

VALID_USER = "standard_user"
VALID_PASSWORD = "secret_sauce"
LOCKED_USER = "locked_out_user"


@pytest.fixture
def login_page(page, base_url):
    """Navigate to the login page fresh for each test."""
    page.goto(base_url)
    return page


@pytest.fixture
def logged_in_page(login_page):
    """Return a page already logged in as the standard (valid) user."""
    login_page.fill("#user-name", VALID_USER)
    login_page.fill("#password", VALID_PASSWORD)
    login_page.click("#login-button")
    login_page.wait_for_selector(".inventory_list")
    return login_page
