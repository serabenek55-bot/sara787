import sqlite3
from flask import Flask, render_template, request, redirect, url_for, g

app = Flask(__name__)
DATABASE = 'books.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                read INTEGER NOT NULL DEFAULT 0
            )
        ''')
        db.commit()

# Initialize the database on startup
init_db()

@app.route('/')
def index():
    db = get_db()
    cur = db.execute('SELECT * FROM books ORDER BY id DESC')
    books = cur.fetchall()
    return render_template('index.html', books=books)

@app.route('/add', methods=['POST'])
def add():
    title = request.form.get('title')
    author = request.form.get('author')
    if title and author:
        db = get_db()
        db.execute('INSERT INTO books (title, author, read) VALUES (?, ?, ?)', (title, author, 0))
        db.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    db = get_db()
    db.execute('DELETE FROM books WHERE id = ?', (id,))
    db.commit()
    return redirect(url_for('index'))

@app.route('/toggle/<int:id>', methods=['POST'])
def toggle(id):
    db = get_db()
    # Get current read status
    cur = db.execute('SELECT read FROM books WHERE id = ?', (id,))
    book = cur.fetchone()
    if book:
        new_status = 1 if book['read'] == 0 else 0
        db.execute('UPDATE books SET read = ? WHERE id = ?', (new_status, id))
        db.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
