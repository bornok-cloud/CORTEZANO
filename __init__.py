from flask import Flask
from app.blueprints.create import create_bp
from app.blueprints.retrieve import retrieve_bp
from app.blueprints.update import update_bp
from app.blueprints.delete import delete_bp

def create_app():
    app = Flask(__name__)
    app.secret_key = 'your_secret_key_here'

    app.register_blueprint(create_bp, url_prefix='/create')
    app.register_blueprint(retrieve_bp, url_prefix='/retrieve')
    app.register_blueprint(update_bp, url_prefix='/update')
    app.register_blueprint(delete_bp, url_prefix='/delete')

    return app

app = create_app()