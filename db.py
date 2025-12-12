import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'cortezano_finals'
}

def get_db():
    return mysql.connector.connect(**db_config)