from flask import Flask, render_template, request, redirect, url_for
import inventory_manager as db

app = Flask(__name__)
app.secret_key = "secure_dev_key_for_inventory_app"

# Ensure tables exist before handling the first request
@app.before_request
def initialize():
    db.init_db()

@app.route('/')
def index():
    # Fetch core datasets
    products = db.get_all_products()
    categories = db.get_all_categories()
    
    # Generate dashboard statistics using custom SQL queries
    with db.connect_db() as conn:
        cursor = conn.cursor()
        
        # Analytics Query 1: Top 3 Selling Products (Aggregated via SUM)
        cursor.execute('''
            SELECT p.name, SUM(s.quantity) as total_sold
            FROM sales s JOIN products p ON s.product_id = p.id
            GROUP BY s.product_id ORDER BY total_sold DESC LIMIT 3
        ''')
        top_sales = cursor.fetchall()
        
        # Analytics Query 2: Low Stock Alert (Threshold < 5 units)
        cursor.execute('SELECT id, name, quantity FROM products WHERE quantity < 5')
        low_stock = cursor.fetchall()

    return render_template('index.html', 
                           products=products, 
                           categories=categories, 
                           top_sales=top_sales, 
                           low_stock=low_stock)

@app.route('/add_product', methods=['POST'])
def add_product():
    name = request.form.get('name')
    category_name = request.form.get('category')
    price = float(request.form.get('price'))
    quantity = int(request.form.get('quantity'))
    
    db.add_product(name, category_name, price, quantity)
    return redirect(url_for('index'))

@app.route('/add_category', methods=['POST'])
def add_category():
    name = request.form.get('name')
    if name:
        db.add_category(name)
    return redirect(url_for('index'))

@app.route('/sell_product', methods=['POST'])
def sell_product():
    product_id = int(request.form.get('product_id'))
    quantity = int(request.form.get('quantity'))
    
    db.make_sale(product_id, quantity)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)