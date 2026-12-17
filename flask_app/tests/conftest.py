import sqlite3
from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash

import db
from app import app as flask_app


@pytest.fixture(scope="session")
def password_hash():
    return generate_password_hash("TestPassword123")


@pytest.fixture
def app(tmp_path, monkeypatch, password_hash):
    test_db = tmp_path / "test.sqlite3"

    monkeypatch.setattr(db, "DB_PATH", test_db)

    flask_app.config["TESTING"] = True
    flask_app.secret_key = "test-secret-key"

    schema_path = Path(__file__).parent.parent / "schema.sql"

    conn = sqlite3.connect(test_db)
    conn.execute("PRAGMA foreign_keys = ON")

    with open(schema_path, "r", encoding="utf-8") as file:
        conn.executescript(file.read())

    conn.execute(
        "INSERT INTO users (id, username, password_hash) VALUES (?, ?, ?)",
        (1, "alice", password_hash)
    )

    conn.executemany(
        "INSERT INTO categories (id, name) VALUES (?, ?)",
        [
            (1, "Camera"),
            (2, "Lens"),
            (3, "Accessory"),
            (4, "Other")
        ]
    )

    conn.executemany(
        "INSERT INTO brands (id, name) VALUES (?, ?)",
        [
            (1, "Canon"),
            (2, "Sony"),
            (3, "Other")
        ]
    )

    conn.executemany(
        "INSERT INTO mounts (id, name) VALUES (?, ?)",
        [
            (1, "Canon RF"),
            (2, "Sony E"),
            (3, "Other")
        ]
    )

    conn.commit()
    conn.close()

    yield flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db_connection(app):
    conn = db.get_db_connection()

    yield conn

    conn.close()


@pytest.fixture
def authenticated_client(client):
    response = client.post(
        "/login",
        data={
            "username": "alice",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 302

    return client

@pytest.fixture
def sample_gear(db_connection):
    cursor = db_connection.execute(
        """
        INSERT INTO equipment (name, cat_id, brand_id, price, description, owner_id)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("Canon EOS R6", 1, 1, 3899, "Camera desc", 1)
    )
    gear_id = cursor.lastrowid
    cursor = db_connection.execute(
        """
        INSERT INTO camera_specs (equipment_id, sensor_type, resolution_mp, mount_id)
        VALUES (?, ?, ?, ?)
        """,
        (f"{gear_id}", "Full Frame", 30, 1)
    )
    db_connection.commit()

    return cursor.lastrowid


@pytest.fixture
def other_authenticated_client(client, db_connection):
    password_hash = generate_password_hash("OtherPassword123")

    db_connection.execute(
        """
        INSERT INTO users (username, password_hash)
        VALUES (?, ?)
        """,
        ("bob", password_hash)
    )
    db_connection.commit()

    response = client.post(
        "/login",
        data={
            "username": "bob",
            "password": "OtherPassword123"
        }
    )

    assert response.status_code == 302
    return client