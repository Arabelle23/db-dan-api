from flask import Flask, render_template, session, request, redirect, url_for, jsonify
from flask_mysqldb import MySQL

app = Flask(__name__)

app.secret_key = '!@#$%'

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'flaskmysql'

mysql = MySQL(app)

# ---------------------------
# 🧩 ROUTE WEB (HTML)
# ---------------------------

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST' and 'inpEmail' in request.form and 'inpPass' in request.form:
        email = request.form['inpEmail']
        passwd = request.form['inpPass']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, passwd))
        result = cur.fetchone()
        cur.close()
        if result:
            session['is_logged_in'] = True
            session['username'] = result[1]
            return redirect(url_for('home'))
        else:
            return render_template('login.html', msg='Email atau password salah!')
    return render_template('login.html')


@app.route('/home')
def home():
    if 'is_logged_in' in session:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users")
        data = cur.fetchall()
        cur.close()
        return render_template('home.html', users=data)
    else:
        return redirect(url_for('login'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ---------------------------
# 🧾 ROUTE REGISTER (HTML)
# ---------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['inpUser']
        email = request.form['inpEmail']
        password = request.form['inpPass']

        # Validasi form kosong
        if not username or not email or not password:
            return render_template('register.html', msg='Semua field wajib diisi!')

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", [email])
        existing_user = cur.fetchone()

        if existing_user:
            cur.close()
            return render_template('register.html', msg='Email sudah terdaftar!')

        cur.execute("INSERT INTO users (username, password, email) VALUES (%s, %s, %s)",
                    (username, password, email))
        mysql.connection.commit()
        cur.close()

        return render_template('login.html', msg='Registrasi berhasil! Silakan login.')
    
    return render_template('register.html')


@app.route('/api/users', methods=['GET'])
def api_users():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, username, email FROM users")
    data = cur.fetchall()
    cur.close()

    users = []
    for row in data:
        users.append({
            'id': row[0],
            'username': row[1],
            'email': row[2]
        })
    return jsonify(users)


@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    email = data.get('email')
    passwd = data.get('password')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, passwd))
    result = cur.fetchone()
    cur.close()

    if result:
        return jsonify({
            'status': 'success',
            'message': 'Login berhasil!',
            'username': result[1],
            'email': result[3]
        })
    else:
        return jsonify({
            'status': 'error',
            'message': 'Email atau password salah!'
        }), 401


@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({'status': 'error', 'message': 'Semua field wajib diisi!'}), 400

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email = %s", [email])
    existing_user = cur.fetchone()

    if existing_user:
        cur.close()
        return jsonify({'status': 'error', 'message': 'Email sudah terdaftar!'}), 400

    cur.execute("INSERT INTO users (username, password, email) VALUES (%s, %s, %s)",
                (username, password, email))
    mysql.connection.commit()
    cur.close()

    return jsonify({'status': 'success', 'message': 'Registrasi berhasil!'}), 201


if __name__ == '__main__':
    app.run(debug=True)
