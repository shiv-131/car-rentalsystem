import mysql.connector

def get_db():
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",   # change to your MySQL password
        database="car_rental"  
    )
    return db

def get_cursor(db):
    return db.cursor(dictionary=True)
