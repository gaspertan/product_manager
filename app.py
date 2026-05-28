import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'secretkey123'  # Для сессий

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Главная страница — список товаров
@app.route('/')
def index():
    conn = get_db()
    products = conn.execute('SELECT * FROM products').fetchall()
    conn.close()
    # Определяем, вошёл ли пользователь и его роль
    user_role = session.get('role', None)
    return render_template('index.html', products=products, user_role=user_role)

# Регистрация (простая, для демо)
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = 'user'  # по умолчанию обычный пользователь
        conn = get_db()
        try:
            conn.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
                         (username, password, role))
            conn.commit()
        except sqlite3.IntegrityError:
            return "Пользователь уже существует"
        finally:
            conn.close()
        return redirect(url_for('login'))
    return render_template('register.html')

# Вход
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?',
                            (username, password)).fetchone()
        conn.close()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('index'))
        else:
            return "Неверные логин или пароль"
    return render_template('login.html')

# Выход
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# Добавление товара (только для админа)
@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if session.get('role') != 'admin':
        return "Доступ запрещён", 403
    if request.method == 'POST':
        name = request.form['name']
        price = float(request.form['price'])
        discount = int(request.form['discount'])
        quantity = int(request.form['quantity'])
        conn = get_db()
        conn.execute('INSERT INTO products (name, price, discount, quantity) VALUES (?, ?, ?, ?)',
                     (name, price, discount, quantity))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add_product.html')

# Редактирование товара (только админ)
@app.route('/edit_product/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    if session.get('role') != 'admin':
        return "Доступ запрещён", 403
    conn = get_db()
    product = conn.execute('SELECT * FROM products WHERE id = ?', (id,)).fetchone()
    if request.method == 'POST':
        name = request.form['name']
        price = float(request.form['price'])
        discount = int(request.form['discount'])
        quantity = int(request.form['quantity'])
        conn.execute('UPDATE products SET name=?, price=?, discount=?, quantity=? WHERE id=?',
                     (name, price, discount, quantity, id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    conn.close()
    return render_template('edit_product.html', product=product)

# Удаление товара (только админ)
@app.route('/delete_product/<int:id>')
def delete_product(id):
    if session.get('role') != 'admin':
        return "Доступ запрещён", 403
    conn = get_db()
    conn.execute('DELETE FROM products WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
