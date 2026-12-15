import math
import sqlite3
import logging

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db_connection
from functools import wraps
from pathlib import Path

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'

gears = []


@app.route('/')
def index():
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    brand = request.args.get('brand', '')
    sort_by = request.args.get('sort_by', '')

    conn = get_db_connection()

    try:
        sql = """
            SELECT
                e.id,
                e.name AS title,
                c.name AS category,
                b.name AS brand,
                e.price,
                e.description
            FROM equipment e
            JOIN categories c ON e.cat_id = c.id
            JOIN brands b ON e.brand_id = b.id
        """

        conditions = []
        params = []

        if search:
            conditions.append(
                "(e.name LIKE ? OR e.description LIKE ?)"
            )
            params.extend([f"%{search}%", f"%{search}%"])

        if category:
            conditions.append("c.name = ? COLLATE NOCASE")
            params.append(category)

        if brand:
            conditions.append("b.name = ? COLLATE NOCASE")
            params.append(brand)

        if conditions:
            sql += " WHERE " + " AND ".join(conditions)

        sort_options = {
            'price_asc': 'e.price ASC',
            'price_desc': 'e.price DESC'
        }

        order_by = sort_options.get(sort_by, 'e.price ASC')
        sql += f" ORDER BY {order_by}"

        gears = conn.execute(sql, params).fetchall()

        categories = conn.execute(
            "SELECT name FROM categories ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
        ).fetchall()

        brands = conn.execute(
            "SELECT name FROM brands ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
        ).fetchall()

    finally:
        conn.close()

    return render_template(
        'index.html',
        gears=gears,
        search=search,
        category=category,
        brand=brand,
        sort_by=sort_by,
        categories=categories,
        brands=brands
    )



@app.route('/gear/<int:gear_id>')
def gear_details(gear_id):
    gear = all_gear_details(gear_id)
    if gear:
        return render_template('gear_details.html', gear=gear, owner_id=gear['owner_id'])
    else:
        return "Gear not found", 404


@app.route('/gear/add', methods=['GET', 'POST'])
def add_gear():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    category_id = request.args.get('category')

    errors = []

    if request.method == 'GET':
        conn = get_db_connection()
        try:
            categories = conn.execute(
                "SELECT id, name FROM categories ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
            ).fetchall()

            category = None

            if category_id:
                category = conn.execute(
                    "SELECT id, name FROM categories WHERE id = ?",
                    (category_id,)
                ).fetchone()

                if category:
                    mounts = conn.execute(
                        "SELECT id, name FROM mounts ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
                    ).fetchall()

                    brands = conn.execute(
                        "SELECT id, name FROM brands ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
                    ).fetchall()
                else:
                    errors = ["Selected category does not exist"]
            
        finally:
            conn.close()

        if not category:
            return render_template('add_gear.html', errors=errors, categories=categories, category_id='')

        return render_template('add_gear.html', errors=errors, categories=categories, category_id=category['id'], category_name=category['name'], mounts=mounts, brands=brands)
        

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        brand_id = request.form.get('brand_id', '').strip()
        category_id = request.form.get('category_id', '').strip()
        price = request.form.get('price', '').strip()
        description = request.form.get('description', '').strip()

        sensor_type = request.form.get('sensor_type', '').strip()
        resolution_mp = request.form.get('resolution_mp', '').strip()
        mount_id = request.form.get('mount_id', '').strip()

        focal_length = request.form.get('focal_length', '').strip()
        max_aperture = request.form.get('max_aperture', '').strip()
        has_stabilization = request.form.get('has_stabilization', '').strip()

        accessory_type = request.form.get('accessory_type', '').strip()
        compatibility = request.form.get('compatibility', '').strip()
        weight_g = request.form.get('weight_g', '').strip()

        errors = []
        category_name = None

        #валидация

        if not title:
            errors.append("Title is required")
        if len(title) > 100:
            errors.append("Title must be 100 characters or fewer")

        if not brand_id:
            errors.append("Brand is required")
        else:
            try:
                brand_id = int(brand_id)
                if brand_id <= 0:
                    errors.append("Invalid brand selected")
            except ValueError:
                errors.append("Invalid brand selected")

        if not price:
            errors.append("Price is required")
        else:
            try:
                price = int(price)
            except ValueError:
                errors.append("Price must be an integer")
            else:
                if price < 0:
                    errors.append("Price cannot be negative")
                if price > 100000000:
                    errors.append("Price cannot exceed 100.000.000")

        if len(description) > 500:
            errors.append("Description must be 500 characters or fewer")

        if not category_id:
            errors.append("Category is required")
        else:
            try:
                category_id = int(category_id)
                if category_id <= 0:
                    errors.append("Invalid category selected")
            except ValueError:
                errors.append("Invalid category selected")

        if isinstance(category_id, int) and category_id > 0:
            conn = get_db_connection()

            try:
                category = conn.execute(
                    "SELECT name FROM categories WHERE id = ?",
                    (category_id,)
                ).fetchone()
            finally:
                conn.close()

            if category is None:
                errors.append("Selected category does not exist")
            else:
                category_name = category['name']


        if category_name == 'Camera':
            if not sensor_type:
                errors.append("Sensor type is required")
            elif len(sensor_type) > 50:
                errors.append("Sensor type must be 50 characters or fewer")

            if not resolution_mp:
                errors.append("Resolution is required")
            else:
                try:
                    resolution_mp = float(resolution_mp)
                except ValueError:
                    errors.append("Resolution must be a number")
                else:
                    if not math.isfinite(resolution_mp) or resolution_mp <= 0:
                        errors.append("Resolution must be greater than 0")

            if not mount_id:
                errors.append("Mount type is required")
            else:
                try:
                    mount_id = int(mount_id)
                    if mount_id <= 0:
                        errors.append("Invalid mount type selected")
                except ValueError:
                    errors.append("Invalid mount type selected")


        elif category_name == 'Lens':
            if not focal_length:
                errors.append("Focal length is required")
            elif len(focal_length) > 20:
                errors.append("Focal length must be 20 characters or fewer")

            if not max_aperture:
                errors.append("Max aperture is required")
            else:
                try:
                    max_aperture = float(max_aperture)
                except ValueError:
                    errors.append("Max aperture must be a number")
                else:
                    if not math.isfinite(max_aperture) or max_aperture <= 0:
                        errors.append("Max aperture must be greater than 0")

            if not has_stabilization:
                errors.append("Choose stabilization")
            elif has_stabilization not in ('yes', 'no'):
                errors.append("Invalid stabilization option selected")

            if not mount_id:
                errors.append("Mount type is required")
            else:
                try:
                    mount_id = int(mount_id)
                    if mount_id <= 0:
                        errors.append("Invalid mount type selected")
                except ValueError:
                    errors.append("Invalid mount type selected")


        elif category_name == 'Accessory':
            if not accessory_type:
                errors.append("Accessory type is required")
            elif len(accessory_type) > 50:
                errors.append("Accessory type must be 50 characters or fewer")

            if len(compatibility) > 100:
                errors.append("Compatibility must be 100 characters or fewer")

            if weight_g:
                try:
                    weight_g = int(weight_g)
                except ValueError:
                    errors.append("Weight must be an integer")
                else:
                    if weight_g <= 0 or weight_g >= 100000:
                        errors.append("Weight must be greater than 0 and less than 100000")

            compatibility = compatibility if compatibility else None
            weight_g = weight_g if weight_g else None

        #проверка в бд

        conn = get_db_connection()

        brand = None
        mount = None

        try:
            if isinstance(brand_id, int) and brand_id > 0:
                brand = conn.execute(
                    "SELECT id FROM brands WHERE id = ?",
                    (brand_id,)
                ).fetchone()

                if brand is None:
                    errors.append("Selected brand does not exist")

            if category_name in ('Camera', 'Lens'):
                if isinstance(mount_id, int) and mount_id > 0:
                    mount = conn.execute(
                        "SELECT id FROM mounts WHERE id = ?",
                        (mount_id,)
                    ).fetchone()

                    if mount is None:
                        errors.append("Selected mount does not exist")

            if errors:
                categories = conn.execute(
                    "SELECT id, name FROM categories ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
                ).fetchall()

                brands = conn.execute(
                    "SELECT id, name FROM brands ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
                ).fetchall()

                mounts = conn.execute(
                    "SELECT id, name FROM mounts ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
                ).fetchall()

        finally:
            conn.close()


        if errors:
            form_category_id = category_id if category_name else ''
            form_brand_id = brand_id if brand else ''
            form_mount_id = mount_id if mount else ''

            return render_template(
                'add_gear.html',
                errors=errors,
                categories=categories,
                brands=brands,
                mounts=mounts,
                title=title,
                category_id=form_category_id,
                category_name=category_name,
                brand_id=form_brand_id,
                price=price,
                description=description,
                sensor_type=sensor_type,
                resolution_mp=resolution_mp,
                mount_id=form_mount_id,
                focal_length=focal_length,
                max_aperture=max_aperture,
                has_stabilization=has_stabilization,
                accessory_type=accessory_type,
                compatibility=compatibility,
                weight_g=weight_g
            )

        # запись в бд

        conn = get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO equipment (name, cat_id, brand_id, price, description, owner_id) VALUES (?, ?, ?, ?, ?, ?)",
                (title, category_id, brand_id, price, description, session['user_id'])
            )
            equipment_id = cursor.lastrowid

            if category_name == 'Camera':
                cursor.execute(
                    "INSERT INTO camera_specs (equipment_id, sensor_type, resolution_mp, mount_id) VALUES (?, ?, ?, ?)",
                    (equipment_id, sensor_type, resolution_mp, mount_id)
                )

            elif category_name == 'Lens':
                cursor.execute(
                    "INSERT INTO lens_specs (equipment_id, focal_length, max_aperture, mount_id, has_stabilization) VALUES (?, ?, ?, ?, ?)",
                    (equipment_id, focal_length, max_aperture, mount_id, 1 if has_stabilization == 'yes' else 0)
                )

            elif category_name == 'Accessory':
                cursor.execute(
                    "INSERT INTO accessory_specs (equipment_id, accessory_type, compatibility, weight_g) VALUES (?, ?, ?, ?)",
                    (equipment_id, accessory_type, compatibility, weight_g)
                )
            conn.commit()

        except sqlite3.Error:
            conn.rollback()
            app.logger.exception("Failed to add new equipment")
            errors.append(f"Database error")

            categories = conn.execute(
                "SELECT id, name FROM categories ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
            ).fetchall()

            brands = conn.execute(
                "SELECT id, name FROM brands ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
            ).fetchall()

            mounts = conn.execute(
                "SELECT id, name FROM mounts ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
            ).fetchall()

            form_category_id = category_id if category_name else ''
            form_brand_id = brand_id if brand else ''
            form_mount_id = mount_id if mount else ''

            return render_template(
                'add_gear.html',
                errors=errors,
                categories=categories,
                brands=brands,
                mounts=mounts,
                title=title,
                category_id=category_id,
                category_name=category_name,
                brand_id=brand_id,
                price=price,
                description=description,
                sensor_type=sensor_type,
                resolution_mp=resolution_mp,
                mount_id=mount_id,
                focal_length=focal_length,
                max_aperture=max_aperture,
                has_stabilization=has_stabilization,
                accessory_type=accessory_type,
                compatibility=compatibility,
                weight_g=weight_g
            )
        finally:
            conn.close()

        return redirect(url_for('index'))



@app.route('/gear/<int:gear_id>/edit', methods=['GET', 'POST'])
def edit_gear(gear_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    gear = find_gear(gear_id)

    if not gear:
        return "Gear not found", 404

    if gear['owner_id'] != session['user_id']:
        return "Forbidden", 403

    equipment_id = gear['id']
    category_name = gear['category']

    if request.method == 'GET':
        conn = get_db_connection()

        try:
            camera, lens, accessory = load_edit_specs(
                conn, equipment_id, category_name
            )

            brands = conn.execute(
                "SELECT id, name FROM brands ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END,name ASC"
            ).fetchall()

            mounts = conn.execute(
                "SELECT id, name FROM mounts ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
            ).fetchall()

        finally:
            conn.close()

        return render_template(
            'edit_gear.html',
            equipment=gear,
            category_name=category_name,
            camera=camera,
            lens=lens,
            accessory=accessory,
            brands=brands,
            mounts=mounts
        )

    if request.method == 'POST':

        title = request.form.get('title', '').strip()
        brand_id = request.form.get('brand_id', '').strip()
        price = request.form.get('price', '').strip()
        description = request.form.get('description', '').strip()

        category_id = request.form.get('category_id', '').strip()

        sensor_type = request.form.get('sensor_type', '').strip()
        resolution_mp = request.form.get('resolution_mp', '').strip()

        focal_length = request.form.get('focal_length', '').strip()
        max_aperture = request.form.get('max_aperture', '').strip()
        has_stabilization = request.form.get('has_stabilization', '').strip()

        accessory_type = request.form.get('accessory_type', '').strip()
        compatibility = request.form.get('compatibility', '').strip()
        weight_g = request.form.get('weight_g', '').strip()

        mount_id = request.form.get('mount_id', '').strip()

        errors = []

        if not title:
            errors.append("Title is required")
        elif len(title) > 100:
            errors.append("Title must be 100 characters or fewer")

        if not brand_id:
            errors.append("Brand is required")
        else:
            try:
                brand_id = int(brand_id)
                if brand_id <= 0:
                    errors.append("Invalid brand selected")
            except ValueError:
                errors.append("Invalid brand selected")

        if not price:
            errors.append("Price is required")
        else:
            try:
                price = int(price)
            except ValueError:
                errors.append("Price must be an integer")
            else:
                if price < 0:
                    errors.append("Price cannot be negative")
                if price > 100000000:
                    errors.append("Price cannot exceed 100.000.000")

        if len(description) > 500:
            errors.append("Description must be 500 characters or fewer")

        # Check cat_id

        if not category_id:
            errors.append("Category is required")
        else:
            try:
                category_id = int(category_id)

                if category_id <= 0 or category_id != gear['cat_id']:
                    errors.append("Invalid category selected")

            except ValueError:
                errors.append("Invalid category selected")

        # Validation

        if category_name == 'Camera':

            if not sensor_type:
                errors.append("Sensor type is required")
            elif len(sensor_type) > 50:
                errors.append("Sensor type must be 50 characters or fewer")

            if not resolution_mp:
                errors.append("Resolution is required")
            else:
                try:
                    resolution_mp = float(resolution_mp)
                except ValueError:
                    errors.append("Resolution must be a number")
                else:
                    if not math.isfinite(resolution_mp) or resolution_mp <= 0:
                        errors.append("Resolution must be greater than 0")

            if not mount_id:
                errors.append("Mount type is required")
            else:
                try:
                    mount_id = int(mount_id)
                    if mount_id <= 0:
                        errors.append("Invalid mount type selected")
                except ValueError:
                    errors.append("Invalid mount type selected")

        elif category_name == 'Lens':

            if not focal_length:
                errors.append("Focal length is required")
            elif len(focal_length) > 20:
                errors.append("Focal length must be 20 characters or fewer")

            if not max_aperture:
                errors.append("Max aperture is required")
            else:
                try:
                    max_aperture = float(max_aperture)
                except ValueError:
                    errors.append("Max aperture must be a number")
                else:
                    if not math.isfinite(max_aperture) or max_aperture <= 0:
                        errors.append("Max aperture must be greater than 0")

            if not has_stabilization:
                errors.append("Choose stabilization")
            elif has_stabilization not in ('yes', 'no'):
                errors.append("Invalid stabilization option selected")

            if not mount_id:
                errors.append("Mount type is required")
            else:
                try:
                    mount_id = int(mount_id)
                    if mount_id <= 0:
                        errors.append("Invalid mount type selected")
                except ValueError:
                    errors.append("Invalid mount type selected")

        elif category_name == 'Accessory':

            if not accessory_type:
                errors.append("Accessory type is required")
            elif len(accessory_type) > 50:
                errors.append("Accessory type must be 50 characters or fewer")

            if len(compatibility) > 100:
                errors.append("Compatibility must be 100 characters or fewer")

            if weight_g:
                try:
                    weight_g = int(weight_g)
                except ValueError:
                    errors.append("Weight must be an integer")
                else:
                    if weight_g <= 0 or weight_g >= 100000:
                        errors.append(
                            "Weight must be greater than 0 and less than 100000"
                        )

            compatibility = compatibility if compatibility else None
            weight_g = weight_g if weight_g else None

        # check in db

        brand = None
        mount = None

        camera = None
        lens = None
        accessory = None

        conn = get_db_connection()

        try:
            if isinstance(brand_id, int) and brand_id > 0:
                brand = conn.execute(
                    "SELECT id FROM brands WHERE id = ?",
                    (brand_id,)
                ).fetchone()

                if brand is None:
                    errors.append("Selected brand does not exist")

            if category_name in ('Camera', 'Lens'):
                if isinstance(mount_id, int) and mount_id > 0:
                    mount = conn.execute(
                        "SELECT id FROM mounts WHERE id = ?",
                        (mount_id,)
                    ).fetchone()

                    if mount is None:
                        errors.append("Selected mount does not exist")

            if errors:
                brands = conn.execute(
                    "SELECT id, name FROM brands ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
                ).fetchall()

                mounts = conn.execute(
                    "SELECT id, name FROM mounts ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
                ).fetchall()

                camera, lens, accessory = load_edit_specs(
                    conn, equipment_id, category_name
                )

        finally:
            conn.close()

        existing_mount_id = None

        if camera is not None:
            existing_mount_id = camera['mount_id']
        elif lens is not None:
            existing_mount_id = lens['mount_id']

        if errors:
            return render_template(
                'edit_gear.html',
                errors=errors,
                equipment=gear,
                category_id=gear['cat_id'],
                category_name=category_name,
                brands=brands,
                mounts=mounts,
                camera=camera,
                lens=lens,
                accessory=accessory
            )

        conn = get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE equipment
                SET name = ?, brand_id = ?, price = ?, description = ?
                WHERE id = ?
                """,
                (title, brand_id, price, description, equipment_id)
            )

            if cursor.rowcount != 1:
                raise sqlite3.IntegrityError(
                    "Equipment record was not found during update"
                )

            if category_name == 'Camera':
                cursor.execute(
                    """
                    UPDATE camera_specs
                    SET sensor_type = ?, resolution_mp = ?, mount_id = ?
                    WHERE equipment_id = ?
                    """,
                    (sensor_type, resolution_mp, mount_id, equipment_id)
                )

                if cursor.rowcount != 1:
                    raise sqlite3.IntegrityError(
                        "Camera specifications were not found"
                    )

            elif category_name == 'Lens':
                cursor.execute(
                    """
                    UPDATE lens_specs
                    SET focal_length = ?, max_aperture = ?, mount_id = ?,
                        has_stabilization = ?
                    WHERE equipment_id = ?
                    """,
                    (
                        focal_length,
                        max_aperture,
                        mount_id,
                        1 if has_stabilization == 'yes' else 0,
                        equipment_id
                    )
                )

                if cursor.rowcount != 1:
                    raise sqlite3.IntegrityError(
                        "Lens specifications were not found"
                    )

            elif category_name == 'Accessory':
                cursor.execute(
                    """
                    UPDATE accessory_specs
                    SET accessory_type = ?, compatibility = ?, weight_g = ?
                    WHERE equipment_id = ?
                    """,
                    (accessory_type, compatibility, weight_g, equipment_id)
                )

                if cursor.rowcount != 1:
                    raise sqlite3.IntegrityError(
                        "Accessory specifications were not found"
                    )

            conn.commit()

        except sqlite3.Error:
            conn.rollback()
            app.logger.exception("Failed to update equipment")

            errors = ["Equipment could not be updated. Please try again."]

            brands = conn.execute(
                "SELECT id, name FROM brands ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
            ).fetchall()

            mounts = conn.execute(
                "SELECT id, name FROM mounts ORDER BY CASE WHEN name = 'Other' THEN 1 ELSE 0 END, name ASC"
            ).fetchall()

            camera, lens, accessory = load_edit_specs(
                conn, equipment_id, category_name
            )

            return render_template(
                'edit_gear.html',
                errors=errors,
                equipment=gear,
                category_id=gear['cat_id'],
                category_name=category_name,
                brands=brands,
                mounts=mounts,
                camera=camera,
                lens=lens,
                accessory=accessory
            )

        finally:
            conn.close()

        return redirect(url_for('gear_details', gear_id=equipment_id, owner_id=gear['owner_id']))


@app.route('/gear/<int:gear_id>/delete', methods=['POST'])
def delete_gear(gear_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    gear = all_gear_details(gear_id)

    if not gear:
        return "Gear not found", 404

    if gear['owner_id'] != session['user_id']:
        return "Forbidden", 403

    conn = get_db_connection()

    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM equipment WHERE id = ? AND owner_id = ?",
            (gear_id, session['user_id'])
        )

        if cursor.rowcount != 1:
            conn.rollback()
            return "Gear not found or access denied", 404

        conn.commit()

    except sqlite3.Error:
        conn.rollback()
        app.logger.exception("Failed to delete equipment")
        return "An error occurred while deleting the equipment. Please try again.", 500

    finally:
        conn.close()

    return redirect(url_for('index'))


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        errors = []

        if not username:
            errors.append('Username is required')

        if not password:
            errors.append('Password is reqired')

        elif len(password) < 8:
                errors.append('Password should be more 8 symbols')

        elif ' ' in password:
            errors.append("Password shouldn't include space")

        if not confirm_password:
            errors.append('Confirm your password')

        elif password != confirm_password:
            errors.append("Passwords don't match")

        if errors:
            return render_template('register.html', errors=errors, username=username)

        password_hash = generate_password_hash(password)

        conn = get_db_connection()
        try:
            existing_user = conn.execute(
                'SELECT id FROM users WHERE username = ?',
                (username,)
            ).fetchone()

            if existing_user:
                errors.append('Username is already taken')
            else:
                conn.execute(
                    'INSERT INTO Users (username, password_hash) VALUES (?, ?)',
                    (username, password_hash)
                )
                conn.commit()

        except sqlite3.IntegrityError:
            conn.rollback()
            errors.append('Username already taken')

        finally:
            conn.close()

        if errors:
            return render_template('register.html', errors=errors, username=username)

        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        errors = []

        if not username:
            errors.append('Username is required')

        if not password:
            errors.append('Password is required')

        if errors:
            return render_template('login.html', errors=errors, username=username)

        conn = get_db_connection()

        try:
            user = conn.execute(
                'SELECT id, username, password_hash FROM users WHERE username = ?',
                (username,)
            ).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user['password_hash'], password):
                session.clear()
                session['user_id'] = user['id']
                session['username'] = user['username']

                return redirect(url_for('index'))
        
        errors.append('Invalid username or password')

        return render_template('login.html', errors=errors, username=username)

    return render_template('login.html')

def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return view(**kwargs)

    return wrapped_view

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


def find_gear(gear_id):
    conn = get_db_connection()

    try:
        gear = conn.execute(
            """
            SELECT
                e.id,
                e.name,
                e.name AS title,
                e.cat_id,
                e.brand_id,
                e.price,
                e.description,
                e.owner_id,
                c.name AS category,
                b.name AS brand
            FROM equipment e
            JOIN categories c ON e.cat_id = c.id
            JOIN brands b ON e.brand_id = b.id
            WHERE e.id = ?
            """,
            (gear_id,)
        ).fetchone()

        return gear

    finally:
        conn.close()

def all_gear_details(gear_id):
    conn = get_db_connection()

    try:
        gear = conn.execute(
            """
            SELECT
                e.id,
                e.name AS title,
                e.cat_id,
                e.brand_id,
                e.price,
                e.description,
                e.owner_id,
                c.name AS category,
                b.name AS brand,

                cs.sensor_type,
                cs.resolution_mp,
                cs.mount_id AS camera_mount_id,
                cm.name AS camera_mount,

                ls.focal_length,
                ls.max_aperture,
                ls.mount_id AS lens_mount_id,
                lm.name AS lens_mount,
                ls.has_stabilization,

                acs.accessory_type,
                acs.compatibility,
                acs.weight_g

            FROM equipment e

            JOIN categories c ON e.cat_id = c.id
            JOIN brands b ON e.brand_id = b.id

            LEFT JOIN camera_specs cs
                ON e.id = cs.equipment_id
            LEFT JOIN mounts cm
                ON cs.mount_id = cm.id

            LEFT JOIN lens_specs ls
                ON e.id = ls.equipment_id
            LEFT JOIN mounts lm
                ON ls.mount_id = lm.id

            LEFT JOIN accessory_specs acs
                ON e.id = acs.equipment_id

            WHERE e.id = ?
            """,
            (gear_id,)
        ).fetchone()

        if gear is None:
            return None

        gear = dict(gear)

        if gear['category'] == 'Camera':
            gear['mount'] = gear['camera_mount']
        elif gear['category'] == 'Lens':
            gear['mount'] = gear['lens_mount']

        return gear

    finally:
        conn.close()


def load_edit_specs(conn, equipment_id, category_name):
    camera = None
    lens = None
    accessory = None

    if category_name == 'Camera':
        camera = conn.execute(
            """
            SELECT sensor_type, resolution_mp, mount_id
            FROM camera_specs
            WHERE equipment_id = ?
            """,
            (equipment_id,)
        ).fetchone()

    elif category_name == 'Lens':
        lens = conn.execute(
            """
            SELECT focal_length, max_aperture, mount_id, has_stabilization
            FROM lens_specs
            WHERE equipment_id = ?
            """,
            (equipment_id,)
        ).fetchone()

    elif category_name == 'Accessory':
        accessory = conn.execute(
            """
            SELECT accessory_type, compatibility, weight_g
            FROM accessory_specs
            WHERE equipment_id = ?
            """,
            (equipment_id,)
        ).fetchone()

    return camera, lens, accessory


def configure_logging(app, log_file=None):
    if log_file is None:
        log_file = Path(app.root_path) / 'logs' / 'app.log'
    else:
        log_file = Path(log_file)

    log_file.parent.mkdir(parents=True, exist_ok=True)

    file_handler = logging.FileHandler(
        log_file,
        encoding='utf-8'
    )

    formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(message)s'
    )

    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)


if __name__ == '__main__':
    configure_logging(app)
    app.run(debug=True)
