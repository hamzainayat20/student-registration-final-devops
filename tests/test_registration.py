from uuid import uuid4

import pytest
from selenium.webdriver.common.by import By

from pages.registration_page import RegistrationPage


def _unique_user(source):
    user = dict(source)
    suffix = uuid4().hex[:10]
    if "@" in user["email"]:
        local_part, domain = user["email"].rsplit("@", 1)
        user["email"] = f"{local_part}-{suffix}@{domain}"
    user["student_id"] = f"STU-{suffix}"
    return user


def test_successful_registration(logged_in_driver, app_server, users):
    user = _unique_user(users["valid_registration"])
    page = RegistrationPage(logged_in_driver, app_server).load()
    page.register(user)
    assert page.success_text() == "Student registered successfully."

    logged_in_driver.find_element(By.ID, "back-dashboard-link").click()
    table_text = logged_in_driver.find_element(By.ID, "students-table").text
    assert user["full_name"] in table_text
    assert user["email"] in table_text
    assert user["student_id"] in table_text


def test_empty_registration_fields(logged_in_driver, app_server):
    page = RegistrationPage(logged_in_driver, app_server).load()
    page.submit()
    expected = {
        "full_name": "Full name is required.",
        "email": "Email is required.",
        "password": "Password is required.",
        "age": "Age is required.",
        "student_id": "Student ID is required.",
        "department": "Please select a department.",
    }
    assert {field: page.error_text(field) for field in expected} == expected


@pytest.mark.parametrize(
    ("case", "field", "message"),
    [
        ("invalid_email", "email", "Enter a valid email address."),
        ("short_password", "password", "Password must contain at least 8 characters."),
        ("invalid_age", "age", "Age must be a whole number between 16 and 100."),
        ("missing_department", "department", "Please select a department."),
    ],
)
def test_registration_validation(logged_in_driver, app_server, users, case, field, message):
    user = _unique_user(users[case])
    page = RegistrationPage(logged_in_driver, app_server).load()
    page.register(user)
    assert page.error_text(field) == message
