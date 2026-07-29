from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import math
import re
import os

app = Flask(__name__, static_folder='.', template_folder='.')
CORS(app)

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '', # Update with your MySQL password
    'database': 'calculator_db',
    'port': 3306
}

def get_db_connection():
    """Establish and return MySQL database connection."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"MySQL Connection Error: {e}")
        return None

def init_db():
    """Initialize MySQL Database and Table if they don't exist."""
    try:
        # Initial connection without database to create database if missing
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            port=DB_CONFIG['port']
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        conn.close()

        # Connect to specific database and create table
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    expression VARCHAR(255) NOT NULL,
                    result VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            conn.close()
            print("Database initialized successfully.")
    except Error as e:
        print(f"Database Initialization Failed: {e}. Running with fallback in-memory history.")

# In-memory history fallback if MySQL is offline
in_memory_history = []

def safe_eval(expr):
    """Safely evaluate mathematical expressions."""
    # Replace visual symbols with python operators
    sanitized = expr.replace('×', '*').replace('÷', '/').replace('^', '**').replace('π', str(math.pi)).replace('e', str(math.e))
    
    # Allow only valid numbers and standard operators
    if not re.match(r'^[0-9\.\+\-\*\/\(\)\%\*\*\s]+$', sanitized):
        raise ValueError("Invalid characters in expression")
    
    # Evaluate
    result = eval(sanitized, {"__builtins__": None}, {"math": math})
    
    # Format floating point results nicely
    if isinstance(result, float):
        if result.is_integer():
            return int(result)
        return round(result, 8)
    return result

@app.route('/')
def home():
    return send_from_directory('.', 'index.html')

@app.route('/api/calculate', methods=['POST'])
def calculate():
    data = request.get_json()
    if not data or 'expression' not in data:
        return jsonify({'error': 'Expression is required'}), 400

    expression = data['expression']
    try:
        res = safe_eval(expression)
        result_str = str(res)

        # Save to MySQL DB
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO history (expression, result) VALUES (%s, %s)",
                    (expression, result_str)
                )
                conn.commit()
                conn.close()
            except Error as err:
                print(f"Failed to insert into DB: {err}")
                in_memory_history.insert(0, {'expression': expression, 'result': result_str})
        else:
            in_memory_history.insert(0, {'expression': expression, 'result': result_str})

        return jsonify({'expression': expression, 'result': result_str, 'status': 'success'})
    except Exception as e:
        return jsonify({'error': 'Invalid Expression', 'details': str(e)}), 400

@app.route('/api/history', methods=['GET'])
def get_history():
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id, expression, result, DATE_FORMAT(created_at, '%Y-%m-%d %H:%i:%s') as created_at FROM history ORDER BY id DESC LIMIT 50")
            rows = cursor.fetchall()
            conn.close()
            return jsonify({'history': rows})
        except Error as err:
            print(f"Error reading history: {err}")
            return jsonify({'history': in_memory_history})
    return jsonify({'history': in_memory_history})

@app.route('/api/history', methods=['DELETE'])
def clear_history():
    global in_memory_history
    in_memory_history = []
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("TRUNCATE TABLE history")
            conn.commit()
            conn.close()
            return jsonify({'message': 'History cleared successfully'})
        except Error as err:
            return jsonify({'error': str(err)}), 500
    return jsonify({'message': 'In-memory history cleared'})

if __name__ == '__main__':
    init_db()
    print("Calculator Flask Backend starting at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
