import sqlite3
import pandas as pd

def init_db():
    conn = sqlite3.connect('finance.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS transactions
                 (id INTEGER PRIMARY KEY, user_id INTEGER, type TEXT, amount REAL, description TEXT, date TEXT,
                  FOREIGN KEY(user_id) REFERENCES users(id))''')
    conn.commit()
    conn.close()

def add_user(username, password):
    conn = sqlite3.connect('finance.db')
    c = conn.cursor()
    c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    conn.close()

def get_user(username):
    conn = sqlite3.connect('finance.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = c.fetchone()
    conn.close()
    return user

def add_transaction(user_id, type_, amount, description, date):
    conn = sqlite3.connect('finance.db')
    c = conn.cursor()
    c.execute("INSERT INTO transactions (user_id, type, amount, description, date) VALUES (?, ?, ?, ?, ?)",
              (user_id, type_, amount, description, date))
    conn.commit()
    conn.close()

def get_transactions(user_id):
    conn = sqlite3.connect('finance.db')
    c = conn.cursor()
    c.execute("SELECT * FROM transactions WHERE user_id = ? ORDER BY date DESC", (user_id,))
    trans = c.fetchall()
    conn.close()
    return trans

def get_report(user_id):
    trans = get_transactions(user_id)
    if not trans:
        return 0, 0, 0
    df = pd.DataFrame(trans, columns=['id', 'user_id', 'type', 'amount', 'description', 'date'])
    total_revenue = df[df['type'] == 'revenue']['amount'].sum()
    total_expense = df[df['type'] == 'expense']['amount'].sum()
    balance = total_revenue - total_expense
    return total_revenue, total_expense, balance