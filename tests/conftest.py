import csv
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BASE_URL = os.environ.get("SELENIUM_BASE_URL", "http://localhost:5000").rstrip("/")


def _application_is_ready():
    try:
        with urlopen(f"{BASE_URL}/login", timeout=1) as response:
            return response.status == 200
    except (URLError, TimeoutError):
        return False


def _url_is_ready(url):
    try:
        with urlopen(url, timeout=1) as response:
            return response.status == 200
    except (URLError, TimeoutError):
        return False


@pytest.fixture(scope="session")
def app_server(tmp_path_factory):
    """Use an existing local server, or run the real app with isolated test data."""
    if _application_is_ready():
        yield BASE_URL
        return

    logs_dir = PROJECT_ROOT / "logs"
    logs_dir.mkdir(exist_ok=True)
    database = tmp_path_factory.mktemp("selenium-data") / "students.db"
    backend_environment = os.environ.copy()
    backend_environment.update(
        {
            "STUDENT_DB_PATH": str(database),
            "PORT": "5001",
        }
    )
    frontend_environment = os.environ.copy()
    frontend_environment.update(
        {
            "FLASK_SECRET_KEY": "selenium-test-secret-not-for-production",
            "DEMO_USERNAME": "admin",
            "DEMO_PASSWORD": "Admin123!",
            "BACKEND_URL": "http://127.0.0.1:5001",
            "PORT": "5000",
        }
    )
    backend_log = (logs_dir / "backend-test-server.log").open("w", encoding="utf-8")
    frontend_log = (logs_dir / "frontend-test-server.log").open("w", encoding="utf-8")
    backend_process = subprocess.Popen(
        [sys.executable, "app.py"],
        cwd=PROJECT_ROOT / "backend",
        env=backend_environment,
        stdout=backend_log,
        stderr=subprocess.STDOUT,
    )
    frontend_process = None
    try:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if _url_is_ready("http://127.0.0.1:5001/health"):
                break
            if backend_process.poll() is not None:
                pytest.fail("Backend exited before it became ready; see logs/backend-test-server.log")
            time.sleep(0.25)
        else:
            pytest.fail("Backend did not become ready; see logs/backend-test-server.log")

        frontend_process = subprocess.Popen(
            [sys.executable, "app.py"],
            cwd=PROJECT_ROOT / "frontend",
            env=frontend_environment,
            stdout=frontend_log,
            stderr=subprocess.STDOUT,
        )
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if _application_is_ready():
                break
            if frontend_process.poll() is not None:
                pytest.fail("Frontend exited before it became ready; see logs/frontend-test-server.log")
            time.sleep(0.25)
        else:
            pytest.fail("Frontend did not become ready; see logs/frontend-test-server.log")
        yield BASE_URL
    finally:
        for process in (frontend_process, backend_process):
            if process is None:
                continue
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        backend_log.close()
        frontend_log.close()


@pytest.fixture(scope="session")
def users():
    with (PROJECT_ROOT / "test_data" / "users.csv").open(
        newline="", encoding="utf-8-sig"
    ) as data_file:
        return {row["case"]: row for row in csv.DictReader(data_file)}


@pytest.fixture
def driver(app_server, request):
    browser_name = os.environ.get("SELENIUM_BROWSER", "edge").lower()
    options = ChromeOptions() if browser_name == "chrome" else EdgeOptions()
    if os.environ.get("SELENIUM_HEADLESS", "1").lower() not in {"0", "false", "no"}:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--remote-debugging-pipe")
    browser = (
        webdriver.Chrome(options=options)
        if browser_name == "chrome"
        else webdriver.Edge(options=options)
    )
    browser.set_page_load_timeout(15)
    yield browser

    report = getattr(request.node, "rep_call", None)
    try:
        if report and report.failed:
            screenshots_dir = PROJECT_ROOT / "screenshots"
            screenshots_dir.mkdir(exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            safe_name = request.node.nodeid.replace("::", "_").replace("/", "_").replace("\\", "_")
            browser.save_screenshot(str(screenshots_dir / f"{safe_name}-{timestamp}.png"))
    except WebDriverException:
        # Preserve the original test failure if the browser session already closed.
        pass
    finally:
        try:
            browser.quit()
        except WebDriverException:
            pass


@pytest.fixture
def logged_in_driver(driver, app_server, users):
    from pages.login_page import LoginPage

    demo = users["valid_login"]
    login_page = LoginPage(driver, app_server).load()
    login_page.login(demo["username"], demo["password"])
    login_page.wait_for_dashboard()
    return driver


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)

