from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    """Shared navigation and explicit-wait helpers for all page objects."""

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self, path):
        self.driver.get(f"{self.base_url}{path}")
        return self

