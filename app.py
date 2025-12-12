from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response
from db import get_db
import re
import os
import bcrypt

app = Flask(__name__)
app.secret_key = os.urandom(24)

def add_no_cache_headers(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, private, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

app.after_request(add_no_cache_headers)

@app.before_request
def require_login():
    exempt = ('login', 'register', 'check_username', 'check_session')
    endpoint = request.endpoint
    if endpoint is None:
        return
    if endpoint.startswith('static'):
        return
    if any(endpoint == e or endpoint.endswith('.' + e) for e in exempt):
        return
    if 'user_id' not in session:
        return redirect(url_for('login'))

def hash_password(password):
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password, hashed_password):
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM admin")
    if cursor.fetchone()[0] == 0:
        hashed_pw = hash_password('Admin@123')
        cursor.execute(
            "INSERT INTO admin (username, password) VALUES (%s, %s)", 
            ('maraltair07', hashed_pw))
        conn.commit()
         
    conn.close()

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        if not username or not password:
            flash('Please enter both username and password.', 'danger')
            return render_template('login.html', username=username)

        conn = get_db()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT id, password FROM admin WHERE username = %s", (username,))
            admin_user = cursor.fetchone()

            if admin_user:
                user_id, stored_password = admin_user

                if verify_password(password, stored_password):
                    session['user_id'] = user_id
                    session.permanent = False
                    conn.close()
                    return redirect(url_for('dashboard'))
                else:
                    flash('Incorrect password. Please try again.', 'danger')
                    conn.close()
                    return render_template('login.html', username=username, password_error=True)
            else:
                flash('Username not found.', 'danger')
                conn.close()
                return render_template('login.html', username='', username_error=True)

        except Exception as e:
            flash(f'Login error: {str(e)}', 'danger')
            conn.close()
            return render_template('login.html', username=username)

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM admin WHERE username = %s", (username,))
        if cursor.fetchone()[0] > 0:
            flash('Username already exists. Please choose a different one.', 'warning')
            conn.close()
            return render_template('register.html')

        if not re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$', password):
            flash('Password must be at least 8 characters with uppercase, lowercase, number, and special character.', 'warning')
            conn.close()
            return render_template('register.html')

        try:
            hashed_pw = hash_password(password)
            cursor.execute(
                "INSERT INTO admin (username, password) VALUES (%s, %s)",
                (username, hashed_pw)
            )
            conn.commit()
            conn.close()
            return redirect(url_for('login'))

        except Exception as e:
            flash(f'Registration failed. Please try again. Error: {e}', 'danger')
            conn.close()

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    resp = make_response(redirect(url_for('login')))
    cookie_name = app.config.get('SESSION_COOKIE_NAME', 'session')
    resp.set_cookie(cookie_name, '', expires=0, path='/', httponly=True)
    resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, private, max-age=0'
    resp.headers['Pragma'] = 'no-cache'
    resp.headers['Expires'] = '0'
    return resp

@app.route('/check-username')
def check_username():
    username = request.args.get('username', '').strip()
    if not username:
        return jsonify({'available': False, 'message': 'Username is required'})

    conn = get_db()
    cursor = conn.cursor()

    if 'user_id' in session:
        cursor.execute(
            "SELECT COUNT(*) FROM admin WHERE username = %s AND id != %s",
            (username, session['user_id'])
        )
    else:
        cursor.execute("SELECT COUNT(*) FROM admin WHERE username = %s", (username,))

    count = cursor.fetchone()[0]
    conn.close()

    return jsonify({
        'available': count == 0,
        'message': 'Username is available' if count == 0 else 'Username already exists'
    })

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']

    if request.method == 'POST':
        new_username = request.form['new_username'].strip()
        new_password = request.form['new_password']
        confirm_new_password = request.form['confirm_new_password']

        conn = get_db()
        cursor = conn.cursor()

        if new_password != confirm_new_password:
            flash('Passwords do not match.', 'warning')
            conn.close()
            return render_template('settings.html')

        if not re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&_])[A-Za-z\d@$!%*?&_]{8,}$', new_password):
            flash('New password must be at least 8 characters with uppercase, lowercase, number, and special character.', 'warning')
            conn.close()
            return render_template('settings.html')

        cursor.execute(
            "SELECT COUNT(*) FROM admin WHERE username = %s AND id != %s",
            (new_username, user_id)
        )
        if cursor.fetchone()[0] > 0:
            flash('Username already exists. Please choose a different one.', 'warning')
            conn.close()
            return render_template('settings.html')

        try:
            hashed_pw = hash_password(new_password)
            cursor.execute(
                "UPDATE admin SET username = %s, password = %s WHERE id = %s",
                (new_username, hashed_pw, user_id)
            )
            conn.commit()
            conn.close()
            return render_template('settings.html', show_success_modal=True)

        except Exception:
            flash('Update failed. Please try again.', 'danger')
            conn.close()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM admin WHERE id = %s", (user_id,))
    row = cursor.fetchone()
    conn.close()

    return render_template('settings.html', current_username=row[0] if row else '')

@app.route('/check-session')
def check_session():
    return jsonify({'active': 'user_id' in session})

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user")
    count = cursor.fetchone()[0]
    cursor.execute("SELECT fname, mname, lname FROM user ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()

    names = []
    for row in rows:
        fname = row[0] or ''
        mname = row[1] or ''
        lname = row[2] or ''
        full = ' '.join(part for part in [fname, mname, lname] if part).strip()
        if full:
            names.append(full)

    return render_template('dashboard.html', member_count=count, member_names=names)
    
from blueprints.create import create_bp
from blueprints.retrieve import retrieve_bp
from blueprints.update import update_bp
from blueprints.delete import delete_bp

app.register_blueprint(create_bp, url_prefix='/create')
app.register_blueprint(retrieve_bp, url_prefix='/retrieve')
app.register_blueprint(update_bp, url_prefix='/update')
app.register_blueprint(delete_bp, url_prefix='/delete')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)