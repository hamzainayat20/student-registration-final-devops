from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login"

    USERNAME = (By.ID, "username-input")
    PASSWORD = (By.ID, "password-input")
    LOGIN_BUTTON = (By.ID, "login-button")
    USERNAME_ERROR = (By.ID, "username-error")
    PASSWORD_ERROR = (By.ID, "password-error")
    CREDENTIALS_ERROR = (By.ID, "credentials-error")
    FLASH_MESSAGE = (By.ID, "flash-message-1")

    def load(self):
        self.open(self.PATH)
        self.wait.until(EC.visibility_of_element_located(self.LOGIN_BUTTON))
        return self

    def login(self, username, password):
        self.wait.until(EC.visibility_of_element_located(self.USERNAME)).send_keys(username)
        self.driver.find_element(*self.PASSWORD).send_keys(password)
        self.driver.find_element(*self.LOGIN_BUTTON).click()

    def error_text(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator)).text

    def wait_for_dashboard(self):
        self.wait.until(EC.url_to_be(f"{self.base_url}/dashboard"))
        return self.driver.find_element(By.ID, "welcome-message").text

