import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Таблица пользователей
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
''')

# Таблица товаров
cursor.execute('''
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    discount INTEGER DEFAULT 0,
    quantity INTEGER NOT NULL
)
''')

# Добавляем тестовых пользователей (пароль = '123' в открытом виде, для простоты)
cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('admin', '123', 'admin')")
cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('user', '123', 'user')")

# Добавляем тестовые товары
products = [
    ('Ноутбук', 50000, 0, 10),
    ('Смартфон', 30000, 20, 5),
    ('Наушники', 5000, 0, 0),
    ('Клавиатура', 2000, 10, 15),
    ('Мышка', 1000, 5, 3),
]
cursor.executemany("INSERT OR IGNORE INTO products (name, price, discount, quantity) VALUES (?, ?, ?, ?)", products)

conn.commit()
conn.close()
print("База данных создана, тестовые пользователи и товары добавлены.")
