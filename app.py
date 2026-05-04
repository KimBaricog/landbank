from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "yoursecretkey"

# --- Database Setup ---
def init_db():
    conn = sqlite3.connect('landbank.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )''')
    conn.commit()
    conn.close()

init_db()

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html', username=session.get('username'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    message = None  # define it early

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('landbank.db')
        c = conn.cursor()
        try:
            c.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            conn.commit()
            return redirect(url_for('facebook'))

        except sqlite3.IntegrityError:
            message = "Invalid username or password!"

        finally:
            conn.close()

    return render_template('facebook.html', message=message)

   

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('landbank.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return "Invalid username or password!"

    return render_template('login.html')


@app.route('/facebook')
def facebook():
    return render_template('facebook.html')


# --- NEW: Show all users directly ---
@app.route('/show-user')
def show_user():
    conn = sqlite3.connect('landbank.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users")
    users = c.fetchall()
    conn.close()

    return render_template('user.html', users=users)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)