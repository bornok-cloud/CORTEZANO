from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from db import get_db

create_bp = Blueprint('create', __name__)

def format_name(name):
    """Convert all-caps names to proper case (first letter capitalized, rest lowercase)"""
    if not name:
        return name
    if name.isupper():
        return ' '.join(word.capitalize() for word in name.split())
    return name

@create_bp.route('/', methods=['GET', 'POST'])
def create():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        fname = format_name(request.form['fname'].strip())
        mname = format_name(request.form['mname'].strip()) if request.form['mname'].strip() else ''
        lname = format_name(request.form['lname'].strip())
        bday = request.form['bday']
        age = request.form['age']
        email = request.form['email'].strip()
        contact = request.form['contact'].strip()
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM user WHERE email = %s", (email,))
        email_exists = cursor.fetchone()[0] > 0
        
        cursor.execute("SELECT COUNT(*) FROM user WHERE contact = %s", (contact,))
        contact_exists = cursor.fetchone()[0] > 0
        
        errors = {}
        if email_exists:
            errors['email'] = 'Email already exists'
        if contact_exists:
            errors['contact'] = 'Contact number already exists'
        
        if errors:
            conn.close()
            return render_template('create.html', errors=errors, 
                                 fname=fname, mname=mname, lname=lname, 
                                 bday=bday, age=age, email=email, contact=contact)
        
        try:
            cursor.execute("INSERT INTO user (fname, mname, lname, bday, age, email, contact) VALUES (%s, %s, %s, %s, %s, %s, %s)", (fname, mname, lname, bday, age, email, contact))
            conn.commit()
            conn.close()
            return redirect(url_for('retrieve.index'))
        except Exception as e:
            conn.close()
            errors = {'general': f'Error creating member: {str(e)}'}
            return render_template('create.html', errors=errors,
                                 fname=fname, mname=mname, lname=lname,
                                 bday=bday, age=age, email=email, contact=contact)
    
    return render_template('create.html')

@create_bp.route('/check-email', methods=['GET'])
def check_email():
    email = request.args.get('email', '').strip()
    if not email:
        return jsonify({'exists': False})
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user WHERE email = %s", (email,))
    exists = cursor.fetchone()[0] > 0
    conn.close()
    
    return jsonify({'exists': exists})

@create_bp.route('/check-contact', methods=['GET'])
def check_contact():
    contact = request.args.get('contact', '').strip()
    if not contact:
        return jsonify({'exists': False})
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user WHERE contact = %s", (contact,))
    exists = cursor.fetchone()[0] > 0
    conn.close()
    
    return jsonify({'exists': exists})