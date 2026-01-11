import mysql.connector
from mysql.connector import Error

try:
    connection = mysql.connector.connect(
        host='localhost',
        user='todo_user',
        password='password123',
        database='todo_app'
    )
    
    if connection.is_connected():
        print("✅ Successfully connected to MySQL database!")
        
        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")
        db_name = cursor.fetchone()
        print(f"📊 Database: {db_name[0]}")
        
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print("📋 Tables in database:")
        for table in tables:
            print(f"   - {table[0]}")
        
        cursor.close()
        connection.close()
        
except Error as e:
    print(f"❌ Error connecting to MySQL: {e}")