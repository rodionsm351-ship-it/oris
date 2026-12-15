def test_test_database_is_empty(db_connection):
    users = db_connection.execute(
        "SELECT * FROM users"
    ).fetchall()

    assert len(users) == 1
    assert users[0]['username'] == 'alice'


def test_test_database_has_categories(db_connection):
    categories = db_connection.execute(
        "SELECT name FROM categories"
    ).fetchall()

    assert len(categories) == 4


def test_test_database_has_brands(db_connection):
    brands = db_connection.execute(
        "SELECT name FROM brands"
    ).fetchall()

    assert len(brands) == 3