from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# Database setup
def init_db():
    conn = sqlite3.connect('todo.db')
    c = conn.cursor()
    
    # Create users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create todos table
    c.execute('''
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER DEFAULT 0,
            user_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

def get_db():
    conn = sqlite3.connect('todo.db')
    conn.row_factory = sqlite3.Row
    return conn

def is_logged_in():
    return 'user_id' in session

# Routes
@app.route('/')
def index():
    if is_logged_in():
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if is_logged_in():
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required!', 'danger')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters!', 'danger')
            return redirect(url_for('register'))
        
        conn = get_db()
        c = conn.cursor()
        
        # Check if user exists
        c.execute('SELECT * FROM users WHERE email = ?', (email,))
        if c.fetchone():
            flash('Email already registered!', 'danger')
            conn.close()
            return redirect(url_for('register'))
        
        c.execute('SELECT * FROM users WHERE username = ?', (username,))
        if c.fetchone():
            flash('Username already taken!', 'danger')
            conn.close()
            return redirect(url_for('register'))
        
        # Create new user
        hashed_password = generate_password_hash(password)
        c.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                  (username, email, hashed_password))
        conn.commit()
        conn.close()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if is_logged_in():
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        conn = get_db()
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = c.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['email'] = user['email']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Check email and password.', 'danger')
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if not is_logged_in():
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    conn = get_db()
    c = conn.cursor()
    
    # Get todos for current user
    c.execute('SELECT * FROM todos WHERE user_id = ? ORDER BY created_at DESC', 
              (session['user_id'],))
    todos = c.fetchall()
    
    # Calculate statistics
    total_todos = len(todos)
    completed_todos = sum(1 for todo in todos if todo['completed'])
    pending_todos = total_todos - completed_todos
    
    conn.close()
    
    return render_template('dashboard.html',
                         todos=todos,
                         total_todos=total_todos,
                         completed_todos=completed_todos,
                         pending_todos=pending_todos)

@app.route('/add_todo', methods=['POST'])
def add_todo():
    if not is_logged_in():
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    
    if not title:
        flash('Title is required!', 'danger')
        return redirect(url_for('dashboard'))
    
    conn = get_db()
    c = conn.cursor()
    c.execute('INSERT INTO todos (title, description, user_id) VALUES (?, ?, ?)',
              (title, description, session['user_id']))
    conn.commit()
    conn.close()
    
    flash('Todo added successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/toggle_todo/<int:todo_id>')
def toggle_todo(todo_id):
    if not is_logged_in():
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    conn = get_db()
    c = conn.cursor()
    
    # Check ownership
    c.execute('SELECT * FROM todos WHERE id = ? AND user_id = ?', 
              (todo_id, session['user_id']))
    todo = c.fetchone()
    
    if todo:
        # Toggle completion status
        new_status = 0 if todo['completed'] else 1
        c.execute('UPDATE todos SET completed = ? WHERE id = ?', 
                  (new_status, todo_id))
        conn.commit()
        flash('Todo updated successfully!', 'success')
    else:
        flash('Todo not found or unauthorized!', 'danger')
    
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/edit_todo/<int:todo_id>', methods=['POST'])
def edit_todo(todo_id):
    if not is_logged_in():
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    
    if not title:
        flash('Title is required!', 'danger')
        return redirect(url_for('dashboard'))
    
    conn = get_db()
    c = conn.cursor()
    
    # Check ownership
    c.execute('SELECT * FROM todos WHERE id = ? AND user_id = ?', 
              (todo_id, session['user_id']))
    todo = c.fetchone()
    
    if todo:
        c.execute('UPDATE todos SET title = ?, description = ? WHERE id = ?',
                  (title, description, todo_id))
        conn.commit()
        flash('Todo updated successfully!', 'success')
    else:
        flash('Todo not found or unauthorized!', 'danger')
    
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/delete_todo/<int:todo_id>')
def delete_todo(todo_id):
    if not is_logged_in():
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    conn = get_db()
    c = conn.cursor()
    
    # Check ownership
    c.execute('SELECT * FROM todos WHERE id = ? AND user_id = ?', 
              (todo_id, session['user_id']))
    todo = c.fetchone()
    
    if todo:
        c.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
        conn.commit()
        flash('Todo deleted successfully!', 'success')
    else:
        flash('Todo not found or unauthorized!', 'danger')
    
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/profile')
def profile():
    if not is_logged_in():
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    conn = get_db()
    c = conn.cursor()
    
    # Get user info - FIXED: Use dict_factory to access by column name
    c.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],))
    user = c.fetchone()
    
    # Convert to dict if not None
    if user:
        user_dict = dict(user)
    else:
        # If user not found, clear session and redirect
        session.clear()
        flash('User not found. Please login again.', 'danger')
        return redirect(url_for('login'))
    
    # Get todos statistics
    c.execute('SELECT * FROM todos WHERE user_id = ?', (session['user_id'],))
    todos = c.fetchall()
    
    total_todos = len(todos)
    completed_todos = sum(1 for todo in todos if todo['completed'])
    pending_todos = total_todos - completed_todos
    
    conn.close()
    
    return render_template('profile.html',
                         user=user_dict,
                         total_todos=total_todos,
                         completed_todos=completed_todos,
                         pending_todos=pending_todos)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)