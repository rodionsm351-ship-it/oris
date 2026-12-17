import pytest

from app import validate_password, validate_password_confirmation, validate_username


@pytest.mark.parametrize(
    "password, expected_error",
    [
        ("", "Password is required"),
        ("1234567", "Password should be more 8 symbols"),
        ("12345678", None),
        ("Password123", None),
        ("Password 123", "Password shouldn't include space")
    ]
)
def test_validate_password(password, expected_error):
    assert validate_password(password) == expected_error


@pytest.mark.parametrize(
    "password, confirm_password, expected_error",
    [
        ("Password123", "", "Confirm your password"),
        ("Password123", "Different123", "Passwords don't match"),
        ("Password123", "Password123", None)
    ]
)
def test_validate_password_confirmation(
    password,
    confirm_password,
    expected_error
):
    assert validate_password_confirmation(
        password,
        confirm_password
    ) == expected_error


@pytest.mark.parametrize(
    "username, expected_errors",
    [
        ("", "Enter your username"),
        (" ", "Username cannot include spaces"),
        ("1", "Username is too short"),
        ("User1", None)
    ]
)
def test_validate_username(username, expected_errors):
    assert validate_username(username) == expected_errors