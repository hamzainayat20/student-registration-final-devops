from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class RegistrationPage(BasePage):
    PATH = "/register"

    HEADING = (By.ID, "registration-heading")
    FULL_NAME = (By.ID, "full-name-input")
    EMAIL = (By.ID, "email-input")
    PASSWORD = (By.ID, "password-input")
    AGE = (By.ID, "age-input")
    STUDENT_ID = (By.ID, "student-id-input")
    DEPARTMENT = (By.ID, "department-select")
    REGISTER_BUTTON = (By.ID, "register-button")
    BACK_TO_DASHBOARD = (By.ID, "back-dashboard-link")
    SUCCESS_MESSAGE = (By.ID, "registration-success-message")

    ERROR_LOCATORS = {
        "full_name": (By.ID, "full-name-error"),
        "email": (By.ID, "email-error"),
        "password": (By.ID, "password-error"),
        "age": (By.ID, "age-error"),
        "student_id": (By.ID, "student-id-error"),
        "department": (By.ID, "department-error"),
    }

    def load(self):
        self.open(self.PATH)
        self.wait.until(EC.visibility_of_element_located(self.HEADING))
        return self

    def fill(self, user):
        values = (
            (self.FULL_NAME, user.get("full_name", "")),
            (self.EMAIL, user.get("email", "")),
            (self.PASSWORD, user.get("password", "")),
            (self.AGE, user.get("age", "")),
            (self.STUDENT_ID, user.get("student_id", "")),
        )
        for locator, value in values:
            if value:
                self.driver.find_element(*locator).send_keys(value)
        if user.get("department"):
            Select(self.driver.find_element(*self.DEPARTMENT)).select_by_visible_text(
                user["department"]
            )
        return self

    def submit(self):
        self.driver.find_element(*self.REGISTER_BUTTON).click()

    def register(self, user):
        self.fill(user).submit()

    def error_text(self, field):
        return self.wait.until(
            EC.visibility_of_element_located(self.ERROR_LOCATORS[field])
        ).text

    def success_text(self):
        return self.wait.until(EC.visibility_of_element_located(self.SUCCESS_MESSAGE)).text

