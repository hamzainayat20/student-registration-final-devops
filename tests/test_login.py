from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.login_page import LoginPage


def test_successful_login(driver, app_server, users):
    demo = users["valid_login"]
    page = LoginPage(driver, app_server).load()
    page.login(demo["username"], demo["password"])
    assert page.wait_for_dashboard() == "Welcome, admin."


def test_incorrect_login(driver, app_server, users):
    invalid = users["incorrect_login"]
    page = LoginPage(driver, app_server).load()
    page.login(invalid["username"], invalid["password"])
    assert page.error_text(page.CREDENTIALS_ERROR) == "Incorrect username or password."


def test_empty_login_fields(driver, app_server):
    page = LoginPage(driver, app_server).load()
    page.login("", "")
    assert page.error_text(page.USERNAME_ERROR) == "Username is required."
    assert page.error_text(page.PASSWORD_ERROR) == "Password is required."


def test_registration_navigation(logged_in_driver, app_server):
    driver = logged_in_driver
    wait = WebDriverWait(driver, 10)
    driver.find_element(By.ID, "register-page-link").click()
    wait.until(EC.url_to_be(f"{app_server}/register"))
    driver.find_element(By.ID, "back-dashboard-link").click()
    wait.until(EC.url_to_be(f"{app_server}/dashboard"))
    assert driver.find_element(By.ID, "dashboard-heading").text == "Dashboard"


def test_logout(logged_in_driver, app_server):
    driver = logged_in_driver
    driver.find_element(By.ID, "logout-button").click()
    WebDriverWait(driver, 10).until(EC.url_to_be(f"{app_server}/login"))
    assert driver.find_element(By.ID, "flash-message-1").text == "You have been logged out."
    driver.get(f"{app_server}/dashboard")
    WebDriverWait(driver, 10).until(EC.url_to_be(f"{app_server}/login"))
    assert driver.find_element(By.ID, "flash-message-1").text == "Please log in to continue."

