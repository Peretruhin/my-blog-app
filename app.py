from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
from contextlib import contextmanager
import os

app = Flask(__name__)

# Используем SQLite для простоты
DATABASE_PATH = 'blog.db'

@contextmanager
def get_db_connection():
    """Создает подключение к SQLite базе данных"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Инициализация базы данных - создание таблицы если не существует"""
    with get_db_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

# Инициализируем базу данных при запуске приложения
init_db()

@app.route('/')
def index():
    """Главная страница - просмотр всех постов"""
    with get_db_connection() as conn:
        posts = conn.execute(
            'SELECT * FROM posts ORDER BY created_at DESC'
        ).fetchall()
        
        # Конвертируем в список словарей
        posts_list = []
        for post in posts:
            post_dict = dict(post)
            posts_list.append(post_dict)
    
    return render_template('index.html', posts=posts_list)

@app.route('/add', methods=['GET', 'POST'])
def add_post():
    """Добавление нового поста"""
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        
        if title and content:
            with get_db_connection() as conn:
                conn.execute(
                    'INSERT INTO posts (title, content) VALUES (?, ?)',
                    (title, content)
                )
                conn.commit()
            
            return redirect(url_for('index'))
    
    return render_template('add_post.html')

@app.route('/delete/<int:post_id>')
def delete_post(post_id):
    """Удаление поста"""
    with get_db_connection() as conn:
        conn.execute('DELETE FROM posts WHERE id = ?', (post_id,))
        conn.commit()
    
    return redirect(url_for('index'))

# API endpoints
@app.route('/api/posts', methods=['GET'])
def api_get_posts():
    """API для получения всех постов (GET)"""
    with get_db_connection() as conn:
        posts = conn.execute(
            'SELECT * FROM posts ORDER BY created_at DESC'
        ).fetchall()
        
        posts_list = [dict(post) for post in posts]
    
    return jsonify(posts_list)

@app.route('/api/posts', methods=['POST'])
def api_add_post():
    """API для добавления нового поста (POST)"""
    data = request.get_json()
    
    if not data or not data.get('title') or not data.get('content'):
        return jsonify({'error': 'Title and content are required'}), 400
    
    with get_db_connection() as conn:
        cursor = conn.execute(
            'INSERT INTO posts (title, content) VALUES (?, ?)',
            (data['title'], data['content'])
        )
        # Получаем ID новой записи
        new_id = cursor.lastrowid
        # Получаем созданную запись
        new_post = conn.execute(
            'SELECT * FROM posts WHERE id = ?', (new_id,)
        ).fetchone()
        conn.commit()
    
    return jsonify(dict(new_post)), 201

@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def api_delete_post(post_id):
    """API для удаления поста (DELETE)"""
    with get_db_connection() as conn:
        cursor = conn.execute('DELETE FROM posts WHERE id = ?', (post_id,))
        deleted_rows = cursor.rowcount
        conn.commit()
    
    if deleted_rows == 0:
        return jsonify({'error': 'Post not found'}), 404
    
    return jsonify({'message': 'Post deleted successfully'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)