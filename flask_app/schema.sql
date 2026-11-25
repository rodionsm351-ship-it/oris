CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS brands (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS mounts (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS equipment (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    cat_id INTEGER NOT NULL,
    brand_id INTEGER NOT NULL,
    price INTEGER NOT NULL CHECK (price >= 0),
    description TEXT NOT NULL DEFAULT '',
    owner_id INTEGER,

    FOREIGN KEY (cat_id)
        REFERENCES categories(id)
        ON DELETE RESTRICT,

    FOREIGN KEY (brand_id)
        REFERENCES brands(id)
        ON DELETE RESTRICT,

    FOREIGN KEY (owner_id)
        REFERENCES users(id)
        ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS camera_specs (
    equipment_id INTEGER PRIMARY KEY,

    sensor_type TEXT NOT NULL,
    resolution_mp REAL NOT NULL CHECK (resolution_mp > 0),
    mount_id INTEGER NOT NULL,

    FOREIGN KEY (equipment_id)
        REFERENCES equipment(id)
        ON DELETE CASCADE,
    
    FOREIGN KEY (mount_id)
        REFERENCES mounts(id)
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS lens_specs (
    equipment_id INTEGER PRIMARY KEY,

    focal_length TEXT NOT NULL,
    max_aperture REAL NOT NULL CHECK (max_aperture > 0),
    mount_id INTEGER NOT NULL,
    has_stabilization INTEGER NOT NULL
        CHECK (has_stabilization IN (0, 1)),

    FOREIGN KEY (equipment_id)
        REFERENCES equipment(id)
        ON DELETE CASCADE,
    
    FOREIGN KEY (mount_id)
        REFERENCES mounts(id)
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS accessory_specs (
    equipment_id INTEGER PRIMARY KEY,

    accessory_type TEXT NOT NULL,
    compatibility TEXT,
    weight_g INTEGER CHECK (weight_g IS NULL OR weight_g > 0),

    FOREIGN KEY (equipment_id)
        REFERENCES equipment(id)
        ON DELETE CASCADE
);


