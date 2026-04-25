import os
import pytest
import sqlite3
from app import app, get_db

@pytest.fixture
def client():
    # Configure app for testing
    app.config['TESTING'] = True
    # Use an in-memory database for testing
    global DATABASE
    app.config['DATABASE'] = ':memory:'

    with app.test_client() as client:
        with app.app_context():
            # Override database connection logic for the tests
            db = sqlite3.connect(':memory:')
            db.row_factory = sqlite3.Row
            # Create tables
            db.execute('''
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    read INTEGER NOT NULL DEFAULT 0
                )
            ''')
            db.commit()

            # Monkeypatch get_db to return our in-memory db
            import app as my_app
            my_app.get_db = lambda: db

            yield client

def test_empty_db(client):
    """Start with a blank database."""
    rv = client.get('/')
    assert b'No books added yet' in rv.data

def test_add_book(client):
    """Test adding a new book."""
    rv = client.post('/add', data=dict(
        title='The Hobbit',
        author='J.R.R. Tolkien'
    ), follow_redirects=True)

    assert b'The Hobbit' in rv.data
    assert b'J.R.R. Tolkien' in rv.data
    assert b'Unread' in rv.data

def test_delete_book(client):
    """Test deleting a book."""
    # First, add a book
    client.post('/add', data=dict(
        title='1984',
        author='George Orwell'
    ), follow_redirects=True)

    # Verify it was added
    rv = client.get('/')
    assert b'1984' in rv.data

    # Delete the book (it should have ID 1)
    rv = client.post('/delete/1', follow_redirects=True)

    # Verify it was deleted
    assert b'1984' not in rv.data
    assert b'No books added yet' in rv.data

def test_toggle_book_status(client):
    """Test toggling the read status of a book."""
    # Add a book
    client.post('/add', data=dict(
        title='Dune',
        author='Frank Herbert'
    ), follow_redirects=True)

    # Toggle status to Read
    rv = client.post('/toggle/1', follow_redirects=True)
    assert b'Status: Read' in rv.data
    assert b'Mark as Unread' in rv.data

    # Toggle status back to Unread
    rv = client.post('/toggle/1', follow_redirects=True)
    assert b'Status: Unread' in rv.data
    assert b'Mark as Read' in rv.data
