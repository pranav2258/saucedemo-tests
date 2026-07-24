"""
End-to-end tests for saucedemo.com covering:
  1. Happy path: login -> add item to cart -> checkout -> confirm order
  2. Negative: login with wrong password
  3. Negative: attempting checkout with an empty cart

Screenshots on failure are handled automatically by pytest-playwright
via the --screenshot=only-on-failure flag set in pytest.ini; they land
in the screenshots/ directory.

Run with:
    pytest -v
"""
import re
import pytest

VALID_USER = "standard_user"
VALID_PASSWORD = "secret_sauce"
WRONG_PASSWORD = "wrong_password_123"

CHECKOUT_INFO = {
    "first_name": "Ada",
    "last_name": "Lovelace",
    "postal_code": "10001",
}


# ---------------------------------------------------------------------------
# HAPPY PATH
# ---------------------------------------------------------------------------
def test_happy_path_login_add_to_cart_checkout(logged_in_page):
    """Full successful flow: login -> add item -> checkout -> order confirmed."""
    page = logged_in_page

    # --- Add an item to the cart ---
    page.click("#add-to-cart-sauce-labs-backpack")
    assert page.locator(".shopping_cart_badge").inner_text() == "1"

    # --- Go to cart and verify item is present ---
    page.click(".shopping_cart_link")
    page.wait_for_selector(".cart_item")
    assert page.locator(".cart_item").count() == 1
    assert "Sauce Labs Backpack" in page.locator(".inventory_item_name").inner_text()

    # --- Proceed to checkout ---
    page.click("#checkout")
    page.wait_for_selector("#first-name")
    page.fill("#first-name", CHECKOUT_INFO["first_name"])
    page.fill("#last-name", CHECKOUT_INFO["last_name"])
    page.fill("#postal-code", CHECKOUT_INFO["postal_code"])
    page.click("#continue")

    # --- Confirm order overview and finish ---
    page.wait_for_selector(".summary_info")
    assert page.locator("#checkout_summary_container").is_visible()
    page.click("#finish")

    # --- Confirm order completion ---
    page.wait_for_selector(".complete-header")
    confirmation = page.locator(".complete-header").inner_text()
    assert "THANK YOU FOR YOUR ORDER" in confirmation.upper()


# ---------------------------------------------------------------------------
# NEGATIVE TEST 1: Wrong password
# ---------------------------------------------------------------------------
def test_login_with_wrong_password_shows_error(login_page):
    """Logging in with a valid username but wrong password should be rejected."""
    page = login_page

    page.fill("#user-name", VALID_USER)
    page.fill("#password", WRONG_PASSWORD)
    page.click("#login-button")

    error = page.locator('[data-test="error"]')
    error.wait_for(state="visible")
    assert "username and password do not match" in error.inner_text().lower()

    # Confirm we were NOT navigated into the app
    assert "inventory" not in page.url


# ---------------------------------------------------------------------------
# NEGATIVE TEST 2: Checkout with an empty cart
# ---------------------------------------------------------------------------
def test_checkout_with_empty_cart(logged_in_page):
    """
    Attempt to check out without adding any items to the cart.

    Expected (ideal) behavior: the app should prevent checkout / show a
    validation message when the cart is empty, since there is nothing to
    purchase.

    NOTE: As of this writing, saucedemo.com does NOT block this flow - it
    allows a user to walk through checkout and "complete" an order with
    zero items. This test documents the actual observed behavior so a
    regression (or a fix) will be caught. If/when the site adds proper
    empty-cart validation, update this assertion to expect the blocking
    behavior instead.
    """
    page = logged_in_page

    # Go straight to the cart without adding anything
    page.click(".shopping_cart_link")
    page.wait_for_selector(".cart_list")
    assert page.locator(".cart_item").count() == 0

    # The checkout button is still present/enabled even with an empty cart
    checkout_button = page.locator("#checkout")
    assert checkout_button.is_visible()
    checkout_button.click()

    # Currently the site lets you proceed to checkout info with 0 items
    page.wait_for_selector("#first-name")
    page.fill("#first-name", CHECKOUT_INFO["first_name"])
    page.fill("#last-name", CHECKOUT_INFO["last_name"])
    page.fill("#postal-code", CHECKOUT_INFO["postal_code"])
    page.click("#continue")

    # Document current (arguably buggy) behavior: order summary shows $0 total
    page.wait_for_selector(".summary_info")
    total_text = page.locator(".summary_total_label").inner_text()
    assert "total: $0.00" in total_text.lower()
