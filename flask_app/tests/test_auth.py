from werkzeug.security import check_password_hash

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