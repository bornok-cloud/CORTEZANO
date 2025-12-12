from flask import Blueprint, render_template, request, redirect, url_for, session
from db import get_db

update_bp = Blueprint('update', __name__)

def format_name(name):
    """Convert all-caps names to proper case (first letter capitalized, rest lowercase)"""
    if not name:
        return name
    if name.isupper():
        return ' '.join(word.capitalize() for word in name.split())
    return name

@update_bp.route('/<int:id>', methods=['GET', 'POST'])
def update(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    cursor = conn.cursor()
    if request.method == 'POST':
        fname = format_name(request.form['fname'].strip())
        mname = format_name(request.form['mname'].strip()) if request.form['mname'].strip() else ''
        lname = format_name(request.form['lname'].strip())
        bday = request.form['bday']
        age = request.form['age']
        email = request.form['email'].strip()
        contact = request.form['contact'].strip()
        cursor.execute("UPDATE user SET fname=%s, mname=%s, lname=%s, bday=%s, age=%s, email=%s, contact=%s WHERE id=%s", (fname, mname, lname, bday, age, email, contact, id))
        conn.commit()
        conn.close()
        return redirect(url_for('retrieve.index'))
    cursor.execute("SELECT * FROM user WHERE id=%s", (id,))
    user_info = cursor.fetchone()
    conn.close()
    return render_template('update.html', info=user_info)

@update_bp.route('/check_email/<int:id>')
def check_email(id):
    email = request.args.get('email')
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user WHERE email=%s AND id!=%s", (email, id))
    exists = cursor.fetchone()[0] > 0
    conn.close()
    return {'exists': exists}

@update_bp.route('/check_contact/<int:id>')
def check_contact(id):
    contact = request.args.get('contact')
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user WHERE contact=%s AND id!=%s", (contact, id))
    exists = cursor.fetchone()[0] > 0
    conn.close()
    return {'exists': exists}

