from flask import Flask, render_template, request, redirect, url_for, session, flash
import database as db
import os

app = Flask(__name__)
app.secret_key = 'secret_key'  # change in real

db.init_db()

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if db.get_user(username):
            flash('Username already exists')
            return redirect(url_for('register'))
        db.add_user(username, password)
        flash('Registration successful')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = db.get_user(username)
        if user and user[2] == password:
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect(url_for('dashboard'))
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    total_rev, total_exp, balance = db.get_report(user_id)
    return render_template('dashboard.html', total_rev=total_rev, total_exp=total_exp, balance=balance)

@app.route('/add_transaction', methods=['GET', 'POST'])
def add_transaction():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        type_ = request.form['type']
        amount = float(request.form['amount'])
        description = request.form['description']
        date = request.form['date']
        if type_ == 'expense' and amount < 0:
            flash('Expense amount cannot be negative')
            return redirect(url_for('add_transaction'))
        db.add_transaction(session['user_id'], type_, amount, description, date)
        flash('Transaction added')
        return redirect(url_for('dashboard'))
    return render_template('add_transaction.html')

@app.route('/transactions')
def transactions():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    trans = db.get_transactions(session['user_id'])
    return render_template('transactions.html', transactions=trans)

@app.route('/report')
def report():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    total_rev, total_exp, balance = db.get_report(session['user_id'])
    return render_template('report.html', total_rev=total_rev, total_exp=total_exp, balance=balance)

if __name__ == '__main__':
    app.run(debug=True)