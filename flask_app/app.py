import math
import sqlite3

from flask import Flask, render_template, request, redirect, url_for
from db import get_db_connection

app = Flask(__name__)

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
            "SELECT name FROM categories"
        ).fetchall()

        brands = conn.execute(
            "SELECT name FROM brands"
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
    gear = find_gear(gear_id)
    if gear:
        return render_template('gear_details.html', gear=gear)
    else:
        return "Gear not found", 404


@app.route('/gear/add', methods=['GET', 'POST'])
def add_gear():
    category_id = request.args.get('category')

    if request.method == 'GET':
        conn = get_db_connection()
        try:
            categories = conn.execute(
                "SELECT id, name FROM categories"
            ).fetchall()

            category = None

            if category_id:
                category = conn.execute(
                    "SELECT id, name FROM categories WHERE id = ?",
                    (category_id,)
                ).fetchone()

                if category:
                    mounts = conn.execute(
                        "SELECT id, name FROM mounts"
                    ).fetchall()

                    brands = conn.execute(
                        "SELECT id, name FROM brands"
                    ).fetchall()
            
        finally:
            conn.close()

        if not category:
            return render_template('add_gear.html', categories=categories, category_id='')

        return render_template('add_gear.html', categories=categories, category_id=category['id'], category_name=category['name'], mounts=mounts, brands=brands)
        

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
                    "SELECT id, name FROM categories"
                ).fetchall()

                brands = conn.execute(
                    "SELECT id, name FROM brands"
                ).fetchall()

                mounts = conn.execute(
                    "SELECT id, name FROM mounts"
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

        conn = get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO equipment (name, cat_id, brand_id, price, description) VALUES (?, ?, ?, ?, ?)",
                (title, category_id, brand_id, price, description)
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
            errors.append(f"Database error")

            categories = conn.execute(
                "SELECT id, name FROM categories ORDER BY name"
            ).fetchall()

            brands = conn.execute(
                "SELECT id, name FROM brands ORDER BY name"
            ).fetchall()

            mounts = conn.execute(
                "SELECT id, name FROM mounts ORDER BY name"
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
    gear = find_gear(gear_id)
    if not gear:
        return "Gear not found", 404

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        brand = request.form.get('brand', '').strip()
        price = request.form.get('price', '').strip()
        description = request.form.get('description', '').strip()

        errors = []

        if not title:
            errors.append("Title is required")

        if not category:
            errors.append("Category is required")

        if not brand:
            errors.append("Brand is required")

        if not price:
            errors.append("Price is required")

        if errors:
            return render_template('edit_gear.html', errors=errors, title=title, category=category, brand=brand, price=price, description=description, gear=gear)

        gear.update({
            'title': title,
            'category': category,
            'brand': brand,
            'price': price,
            'description': description
        })
        save_gears_to_json()

        return redirect(url_for('gear_details', gear_id=gear['id']))

    return render_template('edit_gear.html', gear=gear)


def find_gear(gear_id):
    conn = get_db_connection()

    try:
        gear = conn.execute(
            """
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
            WHERE e.id = ?
            """,
            (gear_id,)
        ).fetchone()

        return gear

    finally:
        conn.close()


if __name__ == '__main__':
    app.run(debug=True)
