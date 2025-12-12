from flask import Blueprint, redirect, url_for, session
from db import get_db

delete_bp = Blueprint('delete', __name__)

@delete_bp.route('/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM user WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('retrieve.index'))