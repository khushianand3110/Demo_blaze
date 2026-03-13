import uuid

import pytest
from playwright.sync_api import Page

from pages.sign import SignPage
from log.log_setup import set_logger
from pages.checkout import CheckPage
from pages.cart import AddPage
from pages.product import ProductPage

logger = set_logger()

username = "user_" + str(uuid.uuid4())[:10]
password = "pass_" + str(uuid.uuid4())[:8]
@pytest.fixture(scope="session")
def login(page: Page):
    """
        Verify that a user can successfully sign up and log in
        to the DemoBlaze application.
    """


    logger.info("Starting signup and login process")

    auth = SignPage(page)

    auth.signup(username, password)
    auth.click_button("Sign up")

    dialog = page.wait_for_event("dialog")
    logger.info(f"Signup dialog message: {dialog.message}")
    dialog.accept()

    auth.login(username, password)
    auth.click_button("Log in")

    page.wait_for_selector("#nameofuser")

    welcome_text = page.locator("#nameofuser").inner_text()

    logger.info(f"Login successful. Message: {welcome_text}")

    assert f"Welcome {username}" in welcome_text
    assert page.locator("#logout2").is_visible()

    return page

@pytest.fixture(scope="session")
def added_products():
    """
       Session-scoped fixture used to store product names
       that are added to the cart during different test cases.

       The stored products will later be used to verify that
       the cart contains the correct number of items.
       """
    return []


def test_products(login, added_products):
    """
    The selected product name is stored for later cart verification.
    """

    logger.info("Selecting phone product")

    product_page = ProductPage(login)

    product_name = product_page.select_phone("S6", "1.5GHz")

    logger.info(f"Phone added to cart: {product_name}")

    added_products.append(product_name)


def test_laptop(login, added_products):
    """
    The selected laptop name is saved for future cart validation.
    """

    logger.info("Selecting laptop product")

    product_page = ProductPage(login)

    product_name = product_page.select_laptop_by_name("Sony vaio i7")

    logger.info(f"Laptop added to cart: {product_name}")

    added_products.append(product_name)


def test_monitor(login, added_products):
    """
    The product name is recorded so it can be validated later
    during cart verification.
    """

    logger.info("Selecting random monitor")

    product_page = ProductPage(login)

    product_name = product_page.select_random_monitor()

    logger.info(f"Monitor added to cart: {product_name}")

    added_products.append(product_name)


def test_verify_cart(login, added_products):
    """
    This ensures that all products were successfully added
    to the cart.
    """

    expected_products = len(added_products)

    logger.info(f"Verifying cart. Expected products: {expected_products}")

    cart_page = AddPage(login)
    cart_page.verify_cart(expected_products)


def test_place_order_and_verify(login):
    """
    Validate the complete checkout workflow in the application.

    Flows:
    - Capture the total amount displayed in the cart
    - Generate dummy user data for the purchase form
    - Initiate the checkout process
    - Fill in purchase details such as name and card number
    - Complete the purchase
    - Verify the confirmation message displayed after purchase
    - Validate confirmation details including:
        * Total amount
        * Username
        * Last four digits of the card
    """

    logger.info("Starting checkout process")

    checkout = CheckPage(login)

    cart_total = checkout.get_cart_total()
    logger.info(f"Cart total captured: {cart_total}")

    data = checkout.generate_dummy_data()
    logger.info(f"Checkout test data: {data}")

    checkout.place_order()
    checkout.fill_purchase_form(data)
    checkout.click_purchase()

    logger.info("Verifying confirmation message")

    assert checkout.get_confirmation_message() == "Thank you for your purchase!"

    details = checkout.get_confirmation_details()
    logger.info(f"Confirmation details: {details}")
    assert f"{cart_total} USD" in details
    assert data["name"] in details
    assert data["card"][-4:] in details

    checkout.close_confirmation()

    logger.info("Checkout test completed successfully")