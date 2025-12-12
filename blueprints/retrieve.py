from flask import Blueprint, render_template, session, redirect, url_for
from db import get_db

retrieve_bp = Blueprint('retrieve', __name__)

@retrieve_bp.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM user")
    users = cursor.fetchall()
    conn.close()
    return render_template('retrieve.html', infos=users)