from flask import Flask, render_template, request, jsonify, redirect, session
from models.db import get_connection
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secret123"

@app.route('/')
def home():
    return redirect('/login')

# ---------- AUTH ----------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.form

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email=%s", (data['email'],))
        user = cursor.fetchone()

        if user and check_password_hash(user['password'], data['password']):
            session['user_id'] = user['id']
            return redirect('/dashboard')

        return "Invalid login"

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.form

        password = generate_password_hash(data['password'])

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s,%s,%s)",
            (data['name'], data['email'], password)
        )
        conn.commit()

        return redirect('/login')

    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ---------- DASHBOARD ----------

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    return render_template('dashboard.html')


# ---------- CRUD ----------

@app.route('/get')
def get_data():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM transactions WHERE user_id=%s", (session['user_id'],))
    return jsonify(cursor.fetchall())


@app.route('/add', methods=['POST'])
def add():
    data = request.json

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO transactions (user_id, text, amount) VALUES (%s,%s,%s)",
        (session['user_id'], data['text'], data['amount'])
    )
    conn.commit()

    return jsonify({"msg": "added"})


@app.route('/delete/<int:id>', methods=['DELETE'])
def delete(id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM transactions WHERE id=%s", (id,))
    conn.commit()

    return jsonify({"msg": "deleted"})


@app.route('/update/<int:id>', methods=['PUT'])
def update(id):
    data = request.json

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE transactions SET text=%s, amount=%s WHERE id=%s",
        (data['text'], data['amount'], id)
    )
    conn.commit()

    return jsonify({"msg": "updated"})


if __name__ == '__main__':
    app.run(debug=True)