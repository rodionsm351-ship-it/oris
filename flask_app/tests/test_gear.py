def test_add_camera_success(authenticated_client, db_connection):
    response = authenticated_client.get("/gear/add?category=1")
    assert response.status_code == 200

    response = authenticated_client.post(
        "/gear/add?category=1",
        data={
            "title": "Canon",
            "price": 3899,
            "brand_id": 1,
            "category_id": 1,
            "description": "Camera desc",
            "sensor_type": "Full Frame",
            "resolution_mp": 30,
            "mount_id": 1,
            "has_stabilization": "0"
        }
    )

    assert response.status_code == 302

    camera = db_connection.execute(
        "SELECT * FROM equipment WHERE name = ?",
        ("Canon",)
    ).fetchone()

    assert camera is not None
    assert camera["cat_id"] == 1
    assert camera["brand_id"] == 1
    assert camera["price"] == 3899
    assert camera["description"] == "Camera desc"
    assert camera["owner_id"] == 1

    specs = db_connection.execute(
        "SELECT * FROM camera_specs WHERE equipment_id = ?",
        (camera["id"],)
    ).fetchone()

    assert specs is not None
    assert specs["sensor_type"] == "Full Frame"
    assert specs["resolution_mp"] == 30
    assert specs["mount_id"] == 1

def test_add_lens_success(authenticated_client, db_connection):
    response = authenticated_client.get("/gear/add?category=2")
    assert response.status_code == 200

    response = authenticated_client.post(
        "/gear/add?category=2",
        data={
            "title": "Canon Lens",
            "price": 899,
            "brand_id": 1,
            "category_id": 2,
            "description": "Lens desc",
            "mount_id": 1,
            "focal_length": "50",
            "max_aperture": 1.8,
            "has_stabilization": "no"
        }
    )

    assert response.status_code == 302

    lens = db_connection.execute(
        "SELECT * FROM equipment WHERE name = ?",
        ("Canon Lens",)
    ).fetchone()

    assert lens is not None
    assert lens["cat_id"] == 2
    assert lens["brand_id"] == 1
    assert lens["price"] == 899
    assert lens["description"] == "Lens desc"
    assert lens["owner_id"] == 1

    specs = db_connection.execute(
        "SELECT * FROM lens_specs WHERE equipment_id = ?",
        (lens["id"],)
    ).fetchone()

    assert specs is not None
    assert specs["mount_id"] == 1
    assert specs["focal_length"] == "50"
    assert specs["max_aperture"] == 1.8
    assert specs["has_stabilization"] == 0

def test_add_accessory_success(authenticated_client, db_connection):
    response = authenticated_client.get("/gear/add?category=3")
    assert response.status_code == 200

    response = authenticated_client.post(
        "/gear/add?category=3",
        data={
            "title": "Camera Bag",
            "price": 199,
            "brand_id": 1,
            "category_id": 3,
            "description": "Accessory desc",
            "compatibility": "Universal",
            "accessory_type": "Bag",
            "weight_g": 1500
        }
    )

    assert response.status_code == 302

    accessory = db_connection.execute(
        "SELECT * FROM equipment WHERE name = ?",
        ("Camera Bag",)
    ).fetchone()

    assert accessory is not None
    assert accessory["cat_id"] == 3
    assert accessory["brand_id"] == 1
    assert accessory["price"] == 199
    assert accessory["description"] == "Accessory desc"
    assert accessory["owner_id"] == 1

    specs = db_connection.execute(
        "SELECT * FROM accessory_specs WHERE equipment_id = ?",
        (accessory["id"],)
    ).fetchone()

    assert specs is not None
    assert specs["compatibility"] == "Universal"
    assert specs["accessory_type"] == "Bag"
    assert specs["weight_g"] == 1500

def test_add_other_success(authenticated_client, db_connection):
    response = authenticated_client.get("/gear/add?category=4")
    assert response.status_code == 200

    response = authenticated_client.post(
        "/gear/add?category=4",
        data={
            "title": "Tripod",
            "price": 299,
            "brand_id": 1,
            "category_id": 4,
            "description": "Other desc"
        }
    )

    assert response.status_code == 302

    other = db_connection.execute(
        "SELECT * FROM equipment WHERE name = ?",
        ("Tripod",)
    ).fetchone()

    assert other is not None
    assert other["cat_id"] == 4
    assert other["brand_id"] == 1
    assert other["price"] == 299
    assert other["description"] == "Other desc"
    assert other["owner_id"] == 1

def test_add_gear_unauthorized(client):
    response  = client.get("/gear/add")
    assert response.status_code == 302
    assert response.location == "/login"

def test_add_gear_invalid_category(authenticated_client):
    response = authenticated_client.get("/gear/add?category=999")
    assert response.status_code == 200
    assert b"Selected category does not exist" in response.data

def test_add_gear_invalid_category_post(authenticated_client):
    response = authenticated_client.post(
        "/gear/add?category=999",
        data={
            "title": "Invalid Gear",
            "price": 100,
            "brand_id": 1,
            "category_id": 999,
            "description": "Invalid desc"
        }
    )

    assert response.status_code == 200
    assert b"Selected category does not exist" in response.data

def test_add_gear_missing_fields(authenticated_client):
    response = authenticated_client.post(
        "/gear/add?category=1",
        data={
            "title": "",
            "price": "",
            "brand_id": "",
            "category_id": 1,
            "description": ""
        }
    )

    assert response.status_code == 200
    assert b"Title is required" in response.data
    assert b"Price is required" in response.data
    assert b"Brand is required" in response.data


def test_add_gear_missing_category(authenticated_client):
    response = authenticated_client.post(
        "/gear/add?category=1",
        data={
            "title": "",
            "price": "",
            "brand_id": "",
            "category_id": "",
            "description": ""
        }
    )

    assert response.status_code == 200
    assert b"Category is required" in response.data


def test_get_gear_success(authenticated_client, sample_gear):
    response = authenticated_client.get(f"/gear/{sample_gear}")

    assert response.status_code == 200

def test_edit_gear_success(authenticated_client, db_connection, sample_gear):
    response = authenticated_client.post(
        f"/gear/{sample_gear}/edit",
        data={
            "title": "Canon",
            "price": 3899,
            "brand_id": 1,
            "category_id": 1,
            "description": "Camera desc",
            "sensor_type": "Full Frame",
            "resolution_mp": 30,
            "mount_id": 1,
            "has_stabilization": "0"
        }
    )

    assert response.status_code == 302

    camera = db_connection.execute(
        "SELECT * FROM equipment WHERE name = ?",
        ("Canon",)
    ).fetchone()
    
    assert camera is not None
    assert camera["cat_id"] == 1
    assert camera["brand_id"] == 1
    assert camera["price"] == 3899
    assert camera["description"] == "Camera desc"
    assert camera["owner_id"] == 1

    specs = db_connection.execute(
        "SELECT * FROM camera_specs WHERE equipment_id = ?",
        (camera["id"],)
    ).fetchone()

    assert specs is not None
    assert specs["sensor_type"] == "Full Frame"
    assert specs["resolution_mp"] == 30
    assert specs["mount_id"] == 1

def test_edit_gear_blank(authenticated_client, sample_gear):
    response = authenticated_client.post(
        f"/gear/{sample_gear}/edit",
        data={
            "title": "",
            "price": "",
            "brand_id": "",
            "category_id": "",
            "description": "a" * 501,
            "sensor_type": "",
            "resolution_mp": "",
            "mount_id": "",
            "has_stabilization": ""
        }
    )

    assert response.status_code == 200
    assert b"Title is required" in response.data
    assert b"Brand is required" in response.data
    assert b"Price is required" in response.data
    assert b"Description must be 500 characters or fewer" in response.data
    assert b"Category is required" in response.data
    assert b"Sensor type is required" in response.data
    assert b"Resolution is required" in response.data
    assert b"Mount type is required" in response.data

def test_edit_gear_wrong_category(authenticated_client, sample_gear):
    response = authenticated_client.post(
            f"/gear/{sample_gear}/edit",
            data={
                "title": "Canon",
                "price": 3899,
                "brand_id": 1,
                "category_id": 99,
                "description": "Camera desc",
                "sensor_type": "Full Frame",
                "resolution_mp": -30,
                "mount_id": 1,
                "has_stabilization": "0"
            }
        )

    assert response.status_code == 200
    assert b"Invalid category selected" in response.data
    assert b"Resolution must be greater than 0" in response.data


def test_edit_gear_negative_category(authenticated_client, sample_gear):
    response = authenticated_client.post(
            f"/gear/{sample_gear}/edit",
            data={
                "title": "Canon",
                "price": 3899,
                "brand_id": 10,
                "category_id": -1,
                "description": "Camera desc",
                "sensor_type": "1" * 51,
                "resolution_mp": "text",
                "mount_id": 100,
            }
        )

    assert response.status_code == 200
    assert b"Invalid category selected" in response.data
    assert b"Resolution must be a number" in response.data
    assert b"Sensor type must be 50 characters or fewer" in response.data
    assert b"Selected brand does not exist" in response.data
    assert b"Selected mount does not exist" in response.data

def test_edit_gear_other_client(other_authenticated_client, sample_gear):
    response = other_authenticated_client.post(
        f"/gear/{sample_gear}/edit",
        data={
            "title": "Canon",
            "price": 3899,
            "brand_id": 10,
            "category_id": -1,
            "description": "Camera desc",
            "sensor_type": "1" * 51,
            "resolution_mp": "text",
            "mount_id": 100,
        }
    )

    assert response.status_code == 403

def test_delete_gear_success(authenticated_client, sample_gear):
    response = authenticated_client.post(
        f"/gear/{sample_gear}/delete"
    )

    assert response.status_code == 302

def test_delete_gear_unauthenticated(client, sample_gear):
    response = client.post(
        f"/gear/{sample_gear}/delete"
    )

    assert response.status_code == 302

def test_delete_gear_unown(other_authenticated_client, sample_gear, db_connection):
    response = other_authenticated_client.post(
        f"/gear/{sample_gear}/delete"
    )

    assert response.status_code == 403

    gear = db_connection.execute(
        "SELECT * FROM equipment WHERE id = ?",
        (sample_gear, )
    ).fetchone()

    assert gear is not None