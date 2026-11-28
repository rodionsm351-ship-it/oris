from flask import Flask, render_template, request, redirect, url_for
from db import get_db_connection
import json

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
            "SELECT name FROM categories ORDER BY name"
        ).fetchall()

        brands = conn.execute(
            "SELECT name FROM brands ORDER BY name"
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
                "SELECT id, name FROM categories ORDER BY name"
            ).fetchall()

            category = None

            if category_id:
                category = conn.execute(
                    "SELECT id, name FROM categories WHERE id = ?",
                    (category_id,)
                ).fetchone()

                mounts = conn.execute(
                    "SELECT id, name FROM mounts ORDER BY name"
                ).fetchall()

                brands = conn.execute(
                    "SELECT id, name FROM brands ORDER BY name"
                ).fetchall()
            
        finally:
            conn.close()

        if not category:
            return render_template('add_gear.html', categories=categories, category_id=category_id)

        return render_template('add_gear.html', categories=categories, category_id=category['id'], category_name=category['name'], mounts=mounts, brands=brands)
        

    if request.method == 'POST':
        title = request.form.get('title', '')
        brand = request.form.get('brand', '')
        category = request.form.get('category', '')
        price = request.form.get('price', '')
        description = request.form.get('description', '').strip()

        errors = []

        if not title:
            errors.append("Title is required")

        if not brand:
            errors.append("Brand is required")

        if not price:
            errors.append("Price is required")

        if errors:
            return render_template('add_gear.html', errors=errors, title=title, category=category, brand=brand, price=price, description=description)

        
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
        sql = f"""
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
            WHERE e.id = {gear_id}
"""
        gear = conn.execute(sql)
        return gear

    finally:
        conn.close()


if __name__ == '__main__':
    app.run(debug=True)
