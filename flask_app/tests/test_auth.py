from werkzeug.security import check_password_hash
import pytest

def test_register_success(client, db_connection):
    response = client.post(
        "/register",
        data={
            "username": "bob",
            "password": "Password123",
            "confirm_password": "Password123"
        }
    )

    assert response.status_code == 302

    user = db_connection.execute(
        "SELECT * FROM users WHERE username = ?", ("bob",)
    ).fetchone()

    assert user is not None
    assert user['password_hash'] != "Password123"
    assert check_password_hash(user['password_hash'], "Password123")


def test_register_existed_user(client):
    response = client.post(
        "/register",
        data={
            "username": "alice",
            "password": "Password123",
            "confirm_password": "Password123"
        }
    )

    assert response.status_code == 200
    assert b"Username is already taken" in response.data


def test_register_short_password(client):
    response = client.post(
        "/register",
        data={
            "username": "charlie",
            "password": "short",
            "confirm_password": "short"
        }
    )

    assert response.status_code == 200
    assert b"Password should be more 8 symbols" in response.data


def test_register_passwords_dont_match(client):
    response = client.post(
        "/register",
        data={
            "username": "dave",
            "password": "Password123",
            "confirm_password": "DifferentPassword123"
        }
    )

    print(response.data.decode('utf-8'))
    assert response.status_code == 200
    assert b"Passwords don&#39;t match" in response.data


def test_login_success(client):
    response = client.post(
        "/login",
        data={
            "username": "alice",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 302

def test_login_wrong_password(client):
    response = client.post(
        "/login",
        data={
            "username": "alice",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 200
    assert b"Invalid username or password" in response.data

def test_login_nonexistent_user(client):
    response = client.post(
        "/login",
        data={
            "username": "nonexistent",
            "password": "Password123"
        }
    )

    assert response.status_code == 200
    assert b"Invalid username or password" in response.data

    with client.session_transaction() as session:
        assert 'user_id' not in session

@pytest.mark.parametrize(
        "username, password, expected_errors",
        [
            ("" , "", [b"Username is required", b"Password is required"]),
            ("", "TestPassword123", [b"Username is required"]),
            ("alice", "", [b"Password is required"])
        ]
)
def test_login_empty_fields(client, username, password, expected_errors):
    response = client.post(
        "/login",
        data={
            "username": username,
            "password": password
        }
    )
    assert response.status_code == 200

    for error in expected_errors:
        assert error in response.data

    with client.session_transaction() as session:
        assert 'user_id' not in session

def test_logout(client):
    client.post(
        "/login",
        data={
            "username": "alice",
            "password": "TestPassword123"
        }
    )

    response = client.get("/logout")

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert 'user_id' not in session
        assert 'username' not in session